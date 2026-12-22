from datasync.utils import JSONReader, Neo4jWriter


# 构建一个表数据的同步器
class DataSynchronizer:
    def __init__(self):
        self.json_reader = JSONReader()
        self.neo4j_writer = Neo4jWriter()

    # 1. 分类信息
    def sync_base_level(self):
        # self.json_reader.get_data()
        level = ["Beginner", "Intermediate", "Advanced"]
        batch_data = [{"id": i + 1, "name": l} for i, l in enumerate(level)]

        # 读取数据, 得到一组属性<id, name>列表，向neo4j写入节点
        self.neo4j_writer.write_nodes(label="Level", batch_data=batch_data)
    
    # 2. 课程信息
    def sync_base_course(self):
        data = self.json_reader.get_data()
        
        batch_data = []
        i = 1
        for key, value in data.items():
            course_name = value.get("course_name", "")
            level = value.get("level", "")

            path_str = value.get("LearningPath", "").strip()
            path_length = len(path_str.split(',')) if path_str else 0

            batch_data.append({"id": i, "name": course_name, "level": level, "path_length": path_length})
            i += 1

        # 读取数据, 得到一组属性<id, name>列表，向neo4j写入节点
        self.neo4j_writer.write_nodes1(label="Course", batch_data=batch_data)

    # 3. 知识信息
    def sync_base_knowledge(self):
        data = self.json_reader.get_entity_data()
        
        batch_data = []
        for key, value in data.items():
            id = value.get("entity_id", "")
            knowledge_name = value.get("entity_name", "")
            
            predecessors = value.get("predecessors", [])
            if predecessors:
                predecessors = [pred["id"] for pred in predecessors]

            successors = value.get("successors", [])
            if successors:
                successors = [succ["id"] for succ in successors]
            
            batch_data.append({"id": id, "name": knowledge_name, "predecessors": predecessors, "successors": successors})

        # 读取数据, 得到一组属性<id, name>列表，向neo4j写入节点
        self.neo4j_writer.write_nodes2(label="Knowledge", batch_data=batch_data)

    # 4. 学习路径信息
    def sync_base_learningpath(self):
        data = self.json_reader.get_data()
        
        batch_data = []
        i = 1
        for key, value in data.items():
            course_name = value.get("course_name", "")
            level = value.get("level", "")

            learn_path = [path.strip() for path in value.get("LearningPath", "").split(',') if path.strip()]

            batch_data.append({"id": i, "name": course_name, "level": level, "learn_path": learn_path})
            i += 1

        # 读取数据, 得到一组属性<id, name>列表，向neo4j写入节点
        self.neo4j_writer.write_nodes3(label="LearningPath", batch_data=batch_data)

    
    # 5. 同步Level之间的关系
    def sync_level_level(self):
        relationships = [
            {
                "start_id": 1, 
                "end_id": 2
            },
            {
                "start_id": 2, 
                "end_id": 3
            }
        ]
        self.neo4j_writer.write_relationships(start_node_label="Level",
                                              end_node_label="Level",
                                              relationships=relationships,
                                              relationship_type='Next_Level')

    # 5. 同步Level与Course间的关系
    def sync_level_course(self):
        data = self.json_reader.get_data()

        relationships = []

        for key, value in data.items():
            course_name = value.get("course_name", "")
            level = value.get("level", "")

            relationships.append({"start_name": course_name, "end_name": level})
            
        self.neo4j_writer.write_relationships1(start_node_label="Course",
                                              end_node_label="Level",
                                              relationships=relationships,
                                              relationship_type='Belong')

    # 6. 同步Course与knowledge间的关系
    def sync_course_knowledge(self):
        data = self.json_reader.get_data()
        index = self.json_reader.get_entity_data()

        relationships = []

        for key, value in data.items():
            course_name = value.get("course_name", "")
            LearningPath = value.get("LearningPath", "")
            knowledge_list = [path.strip() for path in LearningPath.split(',') if path.strip()]
            for knowledge in knowledge_list:
                relationships.append({"start_name": course_name, "end_name": knowledge})

        self.neo4j_writer.write_relationships1(start_node_label="Course",
                                              end_node_label="Knowledge",
                                              relationships=relationships,
                                              relationship_type='Have')

    # 7. 同步Course与LearningPath之间的关系
    def sync_course_learningpath(self):
        data = self.json_reader.get_data()

        relationships = []

        for key, value in data.items():
            course_name = value.get("course_name", "")
            level = value.get("level", "")
            learn_path = [path.strip() for path in value.get("LearningPath", "").split(',') if path.strip()]
            relationships.append({"start_name": course_name, "level": level, "end_path": learn_path})
        
        self.neo4j_writer.write_relationships2(start_node_label="Course",
                                              end_node_label="LearningPath",
                                              relationships=relationships,
                                              relationship_type='Path')

    # 8. 同步Knowledge间的前驱关系
    def sync_knowledge_predecessors(self):
        data = self.json_reader.get_entity_data()

        relationships = []

        for key, value in data.items():
            entity_name = value.get("entity_name", "")
            predecessors = value.get("predecessors", [])
            if predecessors:
                for pred in predecessors:
                    pred_name = pred.get("name", "")
                    relationships.append({"start_name": entity_name, "end_name": pred_name})

        self.neo4j_writer.write_relationships1(start_node_label="Knowledge",
                                              end_node_label="Knowledge",
                                              relationships=relationships,
                                              relationship_type='Requires')

    # 9. 同步Knowledge间的后继关系
    def sync_knowledge_successors(self):
        data = self.json_reader.get_entity_data()

        relationships = []

        for key, value in data.items():
            entity_name = value.get("entity_name", "")
            successors = value.get("successors", [])
            if successors:
                for succ in successors:
                    succ_name = succ.get("name", "")
                    relationships.append({"start_name": entity_name, "end_name": succ_name})

        self.neo4j_writer.write_relationships1(start_node_label="Knowledge",
                                              end_node_label="Knowledge",
                                              relationships=relationships,
                                              relationship_type='Leads_to')

"""
    def sync_category1_category2(self):
        relationships = []
        self.neo4j_writer.write_relationships(start_node_label="Category2",
                                              end_node_label="Category1",
                                              relationships=relationships,
                                              relationship_type='Belong')

{"ASP.NET_Advanced": {"course_name": "ASP.NET","level": "Advanced","LearningPath": "Design Patterns, Concurrency, Optimization Techniques, Security Best Practices, Scalability"},...}
"""


if __name__ == '__main__':
    synchronizer = DataSynchronizer()
    
    # synchronizer.sync_base_level()

    # synchronizer.sync_base_course()

    # synchronizer.sync_base_knowledge()

    # synchronizer.sync_base_learningpath()

    # synchronizer.sync_level_level()

    # synchronizer.sync_level_course()

    # synchronizer.sync_course_knowledge()

    # synchronizer.sync_course_learningpath()

    # synchronizer.sync_knowledge_predecessors()

    synchronizer.sync_knowledge_successors()

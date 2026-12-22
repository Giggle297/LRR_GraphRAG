import json
from neo4j import GraphDatabase
from configuration.config import *
from langchain_huggingface import HuggingFaceEmbeddings


# JSON数据读取工具类
class JSONReader:
    def __init__(self) -> None:
        self.full_data_path = DATA_DIR / "data.json"
        self.entity_data_path = DATA_DIR / "entity_neighbors1.json"
    
    def read_json(self, file_path):
        with open(file_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        return data
    
    def get_data(self):
        return self.read_json(self.full_data_path)

    def get_entity_data(self):
        return self.read_json(self.entity_data_path)


# Neo4j写入工具类
class Neo4jWriter:
    def __init__(self):
        self.neo4j_driver = GraphDatabase.driver(uri=NEO4J_CONFIG['uri'],
                                                 auth=(NEO4J_CONFIG['user'], NEO4J_CONFIG['password']))
        self.embedding = HuggingFaceEmbeddings(model_name = str(EMBEDDING_MODEL_PATH),
                                               model_kwargs = {"device": "cuda"}) # 需要下载带cuda版本的torch
        self.embedding_dim = len(self.embedding.embed_query("Hello"))


    def write_nodes(self, label, batch_data, batch_size=20):
        for i in range(0, len(batch_data), batch_size):
            batch = batch_data[i:i + batch_size]
            properties = {
                "batch": batch
            }
            cypher = f"""
            UNWIND $batch AS row
            MERGE (n:{label} {{id: row.id, name: row.name}})
            """
            print(cypher)
            # 使用execute_query方法执行查询
            self.neo4j_driver.execute_query(cypher, parameters_=properties) # type: ignore

    def write_nodes1(self, label, batch_data, batch_size=20):
        for i in range(0, len(batch_data), batch_size):
            batch = batch_data[i:i + batch_size]
            properties = {
                "batch": batch
            }
            cypher = f"""
            UNWIND $batch AS row
            MERGE (n:{label} {{id: row.id, name: row.name, level: row.level, path_length: row.path_length}})
            """
            print(cypher)
            # 使用execute_query方法执行查询
            self.neo4j_driver.execute_query(cypher, parameters_=properties) # type: ignore

    def write_nodes2(self, label, batch_data, batch_size=20):
        for i in range(0, len(batch_data), batch_size):
            batch = batch_data[i:i + batch_size]
            properties = {
                "batch": batch
            }
            cypher = f"""
            UNWIND $batch AS row
            MERGE (n:{label} {{id: row.id, name: row.name, predecessors: row.predecessors, successors: row.successors}})
            """
            print(cypher)
            # 使用execute_query方法执行查询
            self.neo4j_driver.execute_query(cypher, parameters_=properties) # type: ignore

    def write_nodes3(self, label, batch_data, batch_size=20):
        for i in range(0, len(batch_data), batch_size):
            batch = batch_data[i:i + batch_size]
            properties = {
                "batch": batch
            }
            cypher = f"""
            UNWIND $batch AS row
            MERGE (n:{label} {{id: row.id, name: row.name, level: row.level, learn_path: row.learn_path}})
            """
            print(cypher)
            # 使用execute_query方法执行查询
            self.neo4j_driver.execute_query(cypher, parameters_=properties) # type: ignore

    def write_relationships(self, start_node_label, end_node_label, relationships, relationship_type, batch_size=20):
        for i in range(0, len(relationships), batch_size):
            batch = relationships[i:i + batch_size]
            properties = {
                "batch": batch
            }
            cypher = f"""
            UNWIND $batch AS row
            MATCH (start:{start_node_label} {{id: row.start_id}}),
                   (end:{end_node_label} {{id: row.end_id}})
            MERGE (start)-[:{relationship_type}]->(end)
            """
            self.neo4j_driver.execute_query(cypher, parameters_=properties) # type: ignore

    def write_relationships1(self, start_node_label, end_node_label, relationships, relationship_type, batch_size=20):
        for i in range(0, len(relationships), batch_size):
            batch = relationships[i:i + batch_size]
            properties = {
                "batch": batch
            }
            cypher = f"""
            UNWIND $batch AS row
            MATCH (start:{start_node_label} {{name: row.start_name}}),
                   (end:{end_node_label} {{name: row.end_name}})
            MERGE (start)-[:{relationship_type}]->(end)
            """
            self.neo4j_driver.execute_query(cypher, parameters_=properties) # type: ignore

    def write_relationships2(self, start_node_label, end_node_label, relationships, relationship_type, batch_size=20):
        for i in range(0, len(relationships), batch_size):
            batch = relationships[i:i + batch_size]
            properties = {
                "batch": batch
            }
            # {"start_name": course_name, "level": level, "end_path": learn_path}
            cypher = f"""
            UNWIND $batch AS row
            MATCH (start:{start_node_label} {{name: row.start_name, level: row.level}}),
                   (end:{end_node_label} {{name: row.start_name, learn_path: row.end_path, level: row.level}})
            MERGE (start)-[:{relationship_type}]->(end)
            """
            self.neo4j_driver.execute_query(cypher, parameters_=properties) # type: ignore

    
    # 创建向量索引
    def write_vector_index(self, label, label_property, embedding_property, batch_size=20):
        query_data_cypher = f"""
        MATCH (n:{label})
        WHERE n.{label_property} is not null
        return n.id as id, n.{label_property} as text
        """
        result = self.neo4j_driver.execute_query(query_data_cypher)
        records = result.records
        print(f"查询到节点数：{len(records)}")

        for i in range(0, len(records), batch_size):
            nodes = records[i:i+batch_size]
            to_embed_text = [node["text"] for node in nodes]
            embedded_vectors = self.embedding.embed_documents(to_embed_text)
            for node,embed in zip(nodes,embedded_vectors):
                update_query = f"""
                MATCH (n:{label})
                where n.id = $id
                set n.{embedding_property} = $embedding
                """
                self.neo4j_driver.execute_query(update_query,parameters_={"id":node["id"],"embedding":embed})

        create_index_cypher = f"""
        CREATE VECTOR INDEX {label+"_"+label_property+"vector_index"}
        IF NOT EXISTS
        FOR (n:{label})
        on n.{embedding_property}
        OPTIONS {{
            indexConfig:{{
                `vector.dimensions`:{self.embedding_dim},
                `vector.similarity_function`:'cosine'
            }}
        }}
        """
        self.neo4j_driver.execute_query(create_index_cypher)

    def write_full_text_index(self,label,label_property,index_name):
        cypher = f"""
        CREATE FULLTEXT INDEX $name 
        IF NOT EXISTS 
        FOR (n:{label}) 
        ON EACH [n.{label_property}]
        OPTIONS {{
        indexConfig: {{
            `fulltext.analyzer`:'cjk'
        }}
        }}
        
        """
        print("当前执行的cypher为：\n",cypher)
        self.neo4j_driver.execute_query(cypher,name=index_name)


def drop_all_indexes(graph):
    indexes = graph.query("show indexes where type in ['VECTOR','FULLTEXT']")
    indexes = [index['name'] for index in indexes]
    for index in indexes:
        graph.query(f"drop index {index}")





if __name__ == "__main__":

    writer = Neo4jWriter()

    writer.write_full_text_index(label="Level",label_property="name", index_name="level_full_text_index")
    writer.write_full_text_index(label="Course",label_property="name", index_name="course_full_text_index")
    writer.write_full_text_index(label="Knowledge",label_property="name", index_name="knowledge_full_text_index")
    writer.write_full_text_index(label="LearningPath",label_property="name", index_name="learningpath_full_text_index")

    # writer.write_vector_index(label="Level",label_property="name",embedding_property="name_embed")
    # writer.write_vector_index(label="Course",label_property="name",embedding_property="name_embed")
    # writer.write_vector_index(label="Knowledge",label_property="name",embedding_property="name_embed")
    # writer.write_vector_index(label="LearningPath",label_property="name",embedding_property="name_embed")




"""
{'course_name': 'ASP.NET', 'level': 'Advanced', 'LearningPath': 'Design Patterns, Concurrency, Optimization Techniques, Security Best Practices, Scalability'}
{'entity_id': 1, 'entity_name': 'AI Basics', 'predecessors': [], 'successors': [{'id': 131, 'name': 'Problem Solving'}]}

"""
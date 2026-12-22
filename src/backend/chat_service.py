from langchain_core.messages import ToolMessage
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_neo4j import Neo4jVector, Neo4jGraph
from neo4j_graphrag.types import SearchType

from agent import get_agent

from configuration import config
import logging

logger = logging.getLogger(__file__)


class ChatService:

    def __init__(self):

        self.embeddings = HuggingFaceEmbeddings(model_name = str(config.EMBEDDING_MODEL_PATH),model_kwargs = {"device": "cuda"}) # 需要下载带cuda版本的torch
        self.neo4j_store = Neo4jGraph(
            url=config.NEO4J_CONFIG["uri"],
            username=config.NEO4J_CONFIG["user"],
            password=config.NEO4J_CONFIG["password"],
            database="neo4j"
        )
        self.agent = get_agent(self.neo4j_store.get_schema)
        # 针对于每一个实体，维护一个Neo4jVector的实例，后面利用该实例来完成搜索

        # 仅用于演示，后面不使用neo4j所提供的索引进行检索
        self.vector_stores = {
            "Level": Neo4jVector.from_existing_index(
                url=config.NEO4J_CONFIG["uri"],
                username=config.NEO4J_CONFIG['user'],
                password=config.NEO4J_CONFIG['password'],
                embedding=self.embeddings,
                index_name="Level_namevector_index",
                keyword_index_name="level_full_text_index",
                search_type=SearchType.HYBRID
            ),
            "Course": Neo4jVector.from_existing_index(
                url=config.NEO4J_CONFIG["uri"],
                username=config.NEO4J_CONFIG['user'],
                password=config.NEO4J_CONFIG['password'],
                embedding=self.embeddings,
                index_name="Course_namevector_index",
                keyword_index_name="course_full_text_index",
                search_type=SearchType.HYBRID
            ),
            "Knowledge": Neo4jVector.from_existing_index(
                url=config.NEO4J_CONFIG["uri"],
                username=config.NEO4J_CONFIG['user'],
                password=config.NEO4J_CONFIG['password'],
                embedding=self.embeddings,
                index_name="Knowledge_namevector_index",
                keyword_index_name="knowledge_full_text_index",
                search_type=SearchType.HYBRID
            ),
            "LearningPath": Neo4jVector.from_existing_index(
                url=config.NEO4J_CONFIG["uri"],
                username=config.NEO4J_CONFIG['user'],
                password=config.NEO4J_CONFIG['password'],
                embedding=self.embeddings,
                index_name="LearningPath_namevector_index",
                keyword_index_name="learningpath_full_text_index",
                search_type=SearchType.HYBRID
            ),
        }

    def chat(self, user_query, session_id="1"):
        """
        聊天入口，根据配置决定是否流式输出
        :param user_query:
        :param session_id:
        :return:
        """
        agent_config = {"configurable":{"thread_id":session_id}}
        # 流式输出
        if config.AGENT_STREAM_OUTPUT:
            for content_tuple in  self.agent.stream({"messages":[("user",user_query)]},config=agent_config,stream_mode="messages"):
                if isinstance(content_tuple[0],ToolMessage) or content_tuple[0].content == "":
                    continue
                yield content_tuple[0].content
        # 非流式输出
        else:
            result = self.agent.invoke({"messages":[("user",user_query)]},config=agent_config)
            yield result["messages"][-1].content





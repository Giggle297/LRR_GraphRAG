from pathlib import Path

# 1. 目录路径
ROOT_DIR = Path(__file__).parent.parent.parent

DATA_DIR = ROOT_DIR / "data" / "processed"


NEO4J_CONFIG = {
    'uri': 'neo4j://localhost:7687',
    'user': 'neo4j',
    'password': ''
}

DASHSCOPE_API_KEY = ''

# 嵌入模型
EMBEDDING_MODEL_PATH = ROOT_DIR / "embedding_model" / "bge-base-en-v1.5"

VECTOR_STORE_DIR = ROOT_DIR / "vector_store"

# Web静态文件目录
WEB_STATIC_DIR = ROOT_DIR / "src" / "backend" / "templates"

# 其他配置
AGENT_WITH_MEMORY = True
AGENT_STREAM_OUTPUT = True

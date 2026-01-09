"""配置管理模块"""
import os
from pathlib import Path
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

class Config:
    """配置类"""
    
    # 项目路径
    BASE_DIR = Path(__file__).parent.parent
    MOCK_DATA_DIR = BASE_DIR / "mock_data"
    
    # 本地 LLM 配置（假设使用 OpenAI 兼容接口）
    LOCAL_LLM_BASE_URL = os.getenv("LOCAL_LLM_URL", "http://localhost:8000/v1")
    LOCAL_LLM_API_KEY = os.getenv("LOCAL_LLM_API_KEY", "dummy")
    LOCAL_LLM_MODEL = os.getenv("LOCAL_LLM_MODEL", "/root/.cache/modelscope/hub/models/Qwen/Qwen3-30B-A3B-Instruct-2507-FP8")
    
    # 嵌入模型配置（本地）
    EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "/root/.cache/modelscope/hub/models/BAAI/bge-large-zh-v1___5")
    
    # 数据库路径
    CHROMA_PERSIST_DIR = str(BASE_DIR / "chroma_db")
    SQLITE_DB_PATH = str(BASE_DIR / "tutor_checkpoints.db")
    
    # Phoenix 追踪
    PHOENIX_ENDPOINT = os.getenv("PHOENIX_ENDPOINT", "http://localhost:6006/v1/traces")
    
    # 应用配置
    GRADIO_PORT = int(os.getenv("GRADIO_PORT", "7860"))


def init_llm():
    """初始化本地 LLM"""
    from langchain_openai import ChatOpenAI
    
    return ChatOpenAI(
        base_url=Config.LOCAL_LLM_BASE_URL,
        api_key=Config.LOCAL_LLM_API_KEY,
        model=Config.LOCAL_LLM_MODEL,
        temperature=0.7     # TODO 温度设置为0.7是否合理，需要根据实际情况调整
    )


def init_embeddings():
    """初始化嵌入模型（本地）"""
    from langchain_community.embeddings import HuggingFaceEmbeddings
    
    return HuggingFaceEmbeddings(
        model_name=Config.EMBEDDING_MODEL,
        model_kwargs={'device': 'cpu'},  # 改为 'cuda' 如果有 GPU
        encode_kwargs={'normalize_embeddings': True}
    )


def init_vectorstore(embeddings):
    """初始化 Chroma 向量库"""
    from langchain_chroma import Chroma
    
    return Chroma(
        persist_directory=Config.CHROMA_PERSIST_DIR,
        embedding_function=embeddings
    )



"""初始化数据脚本：加载 Mock 数据到向量库"""
import json
import sys
from pathlib import Path

# 添加项目路径
sys.path.insert(0, str(Path(__file__).parent.parent))

from langchain_core.documents import Document
from src.config import Config, init_embeddings, init_vectorstore


def load_mock_data():
    """加载 Mock 数据并初始化向量库"""
    data_dir = Config.MOCK_DATA_DIR
    
    print("📚 开始加载 Mock 数据...")
    
    # 读取知识库
    with open(data_dir / "knowledge_base.json", encoding="utf-8") as f:
        knowledge_base = json.load(f)
    print(f"  ✓ 读取 {len(knowledge_base)} 条知识点")
    
    # 读取题库
    with open(data_dir / "questions.json", encoding="utf-8") as f:
        questions = json.load(f)
    print(f"  ✓ 读取 {len(questions)} 道题目")
    
    # 构建文档
    documents = []
    
    # 1. 知识点讲解素材
    for kb in knowledge_base:
        doc = Document(
            page_content=f"知识点：{kb['knowledge_point']}\n\n{kb['explanation']}\n\n例子：{kb['example']}",
            metadata={
                "id": kb["id"],
                "knowledge_point": kb["knowledge_point"],
                "type": "knowledge_base"
            }
        )
        documents.append(doc)
    
    # 2. 题目（用于检索相似题）
    for q in questions:
        doc = Document(
            page_content=f"【{q['subject']} - {q['grade']}】{q['question']}\n知识点：{', '.join(q['knowledge_points'])}",
            metadata={
                "id": q["id"],
                "subject": q["subject"],
                "grade": q["grade"],
                "difficulty": q["difficulty"],
                "type": "question"
            }
        )
        documents.append(doc)
    
    print(f"\n🔄 初始化向量库（这可能需要几分钟下载嵌入模型）...")
    
    # 初始化向量库
    from langchain_chroma import Chroma
    embeddings = init_embeddings()
    
    # 清空旧数据（如果存在）
    if Path(Config.CHROMA_PERSIST_DIR).exists():
        import shutil
        shutil.rmtree(Config.CHROMA_PERSIST_DIR)
        print("  ✓ 清空旧向量库")
    
    vectorstore = Chroma.from_documents(
        documents=documents,
        embedding=embeddings,
        persist_directory=Config.CHROMA_PERSIST_DIR
    )
    
    print(f"✅ 成功导入 {len(documents)} 条数据到向量库")
    print(f"   存储路径：{Config.CHROMA_PERSIST_DIR}")
    
    # 测试检索
    print("\n🧪 测试检索功能...")
    test_query = "小明有苹果，吃了一些，还剩几个？"
    results = vectorstore.similarity_search(test_query, k=2)
    print(f"  查询：{test_query}")
    print(f"  结果：检索到 {len(results)} 条相关内容")
    for i, doc in enumerate(results, 1):
        print(f"    {i}. {doc.metadata.get('type')} - {doc.page_content[:50]}...")
    
    return vectorstore


if __name__ == "__main__":
    load_mock_data()



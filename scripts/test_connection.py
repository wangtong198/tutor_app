"""测试本地 LLM 连接"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.config import Config, init_llm

def test_llm_connection():
    """测试 LLM 是否可用"""
    print("🔧 测试本地 LLM 连接...")
    print(f"   URL: {Config.LOCAL_LLM_BASE_URL}")
    print(f"   Model: {Config.LOCAL_LLM_MODEL}")
    
    try:
        llm = init_llm()
        
        # 简单测试
        result = llm.invoke("你好，请用一句话介绍你自己。")
        
        print("\n✅ LLM 连接成功！")
        print(f"   响应：{result.content[:100]}...")
        
    except Exception as e:
        print(f"\n❌ LLM 连接失败：{str(e)}")
        print("\n请检查：")
        print("  1. 本地 LLM 服务是否已启动")
        print("  2. .env 文件中的 LOCAL_LLM_URL 是否正确")
        print("  3. 模型名称是否正确")
        sys.exit(1)

if __name__ == "__main__":
    test_llm_connection()



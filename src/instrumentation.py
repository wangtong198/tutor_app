"""Arize Phoenix 可观测性集成"""
import phoenix as px
from openinference.instrumentation.langchain import LangChainInstrumentor
from .config import Config


def setup_phoenix_tracing():
    """配置 Phoenix 追踪"""
    
    try:
        import requests
        import os
        
        # 检查是否已有 Phoenix 服务在运行
        try:
            # 尝试访问 traces 端点，看是否有响应
            response = requests.get(Config.PHOENIX_ENDPOINT.replace("/v1/traces", ""), timeout=1)
            is_running = response.status_code == 200
        except:
            is_running = False

        if not is_running:
            print("ℹ️  未检测到运行中的 Phoenix 服务，正在启动本地实例...")
            # 启动本地 Phoenix 实例
            px.launch_app()
        
        # 使用 Phoenix 4.x+ 推荐的注册方式（设置全局 TracerProvider）
        from phoenix.otel import register
        register(
            project_name="tutor-app",
            endpoint=Config.PHOENIX_ENDPOINT,
        )
        
        # 自动追踪 LangChain 调用
        LangChainInstrumentor().instrument()
        
        print(f"✓ Phoenix 追踪已就绪")
        print(f"  访问 http://localhost:6006 查看追踪数据")
        
    except Exception as e:
        print(f"⚠️  Phoenix 初始化失败：{e}")
        print("  继续运行，但不会记录追踪数据")



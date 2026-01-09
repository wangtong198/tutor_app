"""Gradio Web 应用主入口"""
import gradio as gr
import uuid
import sys
import sqlite3
from pathlib import Path

# 添加项目路径
sys.path.insert(0, str(Path(__file__).parent))

from src.graph import create_tutor_graph
from src.config import init_llm, init_embeddings, init_vectorstore, Config
from src.instrumentation import setup_phoenix_tracing
from src.state_factory import create_initial_tutor_state
from langgraph.checkpoint.sqlite import SqliteSaver

def run_app():
    # 初始化组件
    print("🚀 启动小学生学习辅导 AI 系统...")
    print("=" * 60)

    # 1. 启动追踪
    setup_phoenix_tracing()

    # 2. 初始化模型
    print("\n📦 加载模型和向量库...")
    llm = init_llm()
    print("  ✓ LLM 已连接")

    embeddings = init_embeddings()
    print("  ✓ 嵌入模型已加载")

    vectorstore = init_vectorstore(embeddings)
    print("  ✓ 向量库已连接")

    # 3. 初始化持久化存储 (直接使用 SqliteSaver)
    print("\n💾 初始化持久化存储...")
    # 使用 sqlite3 直接连接，避免 context manager 的版本差异问题
    conn = sqlite3.connect(Config.SQLITE_DB_PATH, check_same_thread=False)
    checkpointer = SqliteSaver(conn)
    
    print("\n🔧 构建 LangGraph 工作流...")
    graph = create_tutor_graph(llm, vectorstore, checkpointer)
    print("  ✓ Graph 编译完成")

    def tutor_chat(question: str, student_id: str, session_state: dict):
        """处理学生提问"""

        print(f"~~~~ question: {question}")
        print(f"~~~~ student_id: {student_id}")
        print(f"~~~~ session_state: {session_state}")
        
        if not question.strip():
            return "❌ 请输入题目或问题", "", session_state
        
        if not student_id:
            student_id = f"student_{uuid.uuid4().hex[:8]}"
        
        # 配置 thread_id（用于持久化）
        thread_id = session_state.get("thread_id")
        if not thread_id:
            thread_id = str(uuid.uuid4())
            session_state["thread_id"] = thread_id
            session_state["student_id"] = student_id
        
        config = {"configurable": {"thread_id": thread_id}}
        
        # 调用 Graph
        try:
            # 创建初始化的 State
            initial_state = create_initial_tutor_state(
                question=question,
                student_id=student_id,
                conversation_depth=session_state.get("conversation_depth", 1),
                previous_complexity=session_state.get("previous_complexity", "")
            )
            # 确保新增字段被初始化
            initial_state["secondary_intents"] = initial_state.get("secondary_intents", [])
            initial_state["is_mixed"] = initial_state.get("is_mixed", False)
            initial_state["handling_strategy"] = initial_state.get("handling_strategy", "direct_learning")
            
            result = graph.invoke(initial_state, config=config)
            
            explanation = result.get("explanation", "生成失败")
            logs = "\n".join(result.get("messages", []))
            
            # 如果有错误但仍然生成了内容
            if result.get("error"):
                logs += f"\n\n⚠️  {result['error']}"
            
            # 检查输入是否合法
            if not result.get("is_valid", False):
                logs = f"⚠️  输入不合法：{result.get('violation_reason', '未知原因')}\n\n{logs}"
                return logs, logs, session_state
            
            # 检查是否需要澄清
            if result.get("needs_clarification", False):
                logs = f"⚠️  无法确定您的意图或问题复杂度，请提供更多信息\n\n{logs}"
                return logs, logs, session_state
            
            # 更新会话状态（用于追问判断）
            session_state["conversation_depth"] = session_state.get("conversation_depth", 0) + 1
            session_state["previous_complexity"] = result.get("complexity", "")
            
            return explanation, logs, session_state
        
        except Exception as e:
            error_msg = f"❌ 出错了：{str(e)}"
            return error_msg, error_msg, session_state

    def reset_session(session_state: dict):
        """重置会话"""
        return "", "", "", "", {}

    # Gradio 界面
    with gr.Blocks(
        title="小学生学习辅导 AI",
        theme=gr.themes.Soft()
    ) as demo:
        gr.Markdown("""
        # 🎓 小学生学习辅导 AI 助手
        
        输入你的题目或问题，我会帮你理解和思考（但不会直接告诉你答案哦！）
        
        💡 **使用提示：**
        - 支持数学、语文、英语等科目
        - 会话会自动保存，刷新页面后可继续
        - 可以在 [Phoenix](http://localhost:6006) 查看详细追踪信息
        """)
        
        session_state = gr.State({})
        
        with gr.Row():
            with gr.Column(scale=2):
                student_id_input = gr.Textbox(
                    label="👤 学生 ID（选填）",
                    placeholder="留空自动生成",
                    max_lines=1
                )
                question_input = gr.Textbox(
                    label="📝 题目或问题",
                    placeholder="例如：小明有 5 个苹果，吃了 2 个，还剩几个？",
                    lines=6
                )
                
                with gr.Row():
                    submit_btn = gr.Button("🚀 开始辅导", variant="primary", scale=2)
                    reset_btn = gr.Button("🔄 重置会话", scale=1)
            
            with gr.Column(scale=3):
                explanation_output = gr.Textbox(
                    label="📖 AI 讲解",
                    lines=18,
                    interactive=False
                )
                logs_output = gr.Textbox(
                    label="🔍 处理日志",
                    lines=6,
                    interactive=False
                )
                
        # 事件绑定
        submit_btn.click(
            fn=tutor_chat,
            inputs=[question_input, student_id_input, session_state],
            outputs=[explanation_output, logs_output, session_state]
        )
        
        reset_btn.click(
            fn=reset_session,
            inputs=[session_state],
            outputs=[student_id_input, question_input, explanation_output, logs_output, session_state]
        )
        
        gr.Markdown("""
        ---
        **技术栈：** LangGraph + LangChain + Chroma + Arize Phoenix | **本地部署** | **开源免费**
        """)

    print("\n" + "=" * 60)
    print("✅ 系统就绪，正在启动界面...\n")
    
    demo.launch(
        server_name="0.0.0.0",
        server_port=Config.GRADIO_PORT,
        share=False
    )

if __name__ == "__main__":
    run_app()

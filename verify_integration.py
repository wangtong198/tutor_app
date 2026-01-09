"""验证分析子图集成 - 检查所有导入和基本结构"""
import sys
from pathlib import Path

# 添加项目路径
sys.path.insert(0, str(Path(__file__).parent))


def check_imports():
    """检查所有导入是否成功"""
    print("\n" + "="*60)
    print("🔍 检查导入...")
    print("="*60)
    
    try:
        from src.subgraphs import create_analysis_subgraph, AnalysisState
        print("✓ src.subgraphs 导入成功")
    except ImportError as e:
        print(f"✗ 导入失败: {e}")
        return False
    
    try:
        from src.state_factory import create_initial_tutor_state
        print("✓ src.state_factory 导入成功")
    except ImportError as e:
        print(f"✗ 导入失败: {e}")
        return False
    
    try:
        from src.graph import create_tutor_graph
        print("✓ src.graph 导入成功")
    except ImportError as e:
        print(f"✗ 导入失败: {e}")
        return False
    
    try:
        from src.state import TutorState
        print("✓ src.state 导入成功")
    except ImportError as e:
        print(f"✗ 导入失败: {e}")
        return False
    
    return True


def check_state_fields():
    """检查 TutorState 是否包含所有必需字段"""
    print("\n" + "="*60)
    print("📋 检查 State 字段...")
    print("="*60)
    
    from src.state import TutorState
    from typing import get_type_hints
    
    expected_fields = {
        # 输入
        "question": str,
        "student_id": str,
        "conversation_depth": int,
        
        # 来自分析子图
        "is_valid": bool,
        "violation_reason": str,
        "intent": str,
        "intent_confidence": float,
        "complexity": str,
        "complexity_confidence": float,
        "needs_todo_list": bool,
        "estimated_steps": int,
        "needs_clarification": bool,
        "previous_complexity": str,
    }
    
    hints = get_type_hints(TutorState)
    
    for field, field_type in expected_fields.items():
        if field in hints:
            print(f"✓ 字段 '{field}' 存在")
        else:
            print(f"✗ 字段 '{field}' 缺失")
            return False
    
    return True


def check_state_factory():
    """检查 State 工厂函数"""
    print("\n" + "="*60)
    print("🏭 检查 State 工厂...")
    print("="*60)
    
    from src.state_factory import create_initial_tutor_state
    
    try:
        state = create_initial_tutor_state(
            question="test",
            student_id="student_001",
            conversation_depth=1,
            previous_complexity=""
        )
        
        print(f"✓ State 工厂创建成功")
        print(f"  - question: {state['question']}")
        print(f"  - is_valid: {state['is_valid']}")
        print(f"  - intent: {state['intent']}")
        print(f"  - complexity: {state['complexity']}")
        
        return True
    except Exception as e:
        print(f"✗ State 工厂错误: {e}")
        return False


def check_analysis_subgraph_structure():
    """检查分析子图结构"""
    print("\n" + "="*60)
    print("📐 检查分析子图结构...")
    print("="*60)
    
    try:
        from src.subgraphs import create_analysis_subgraph
        from src.config import init_llm
        
        # 不需要实际创建 LLM，只是检查能否导入
        print("✓ 分析子图导入成功")
        print("  - create_analysis_subgraph 函数可用")
        print("  - AnalysisState 定义可用")
        
        return True
    except Exception as e:
        print(f"✗ 分析子图结构错误: {e}")
        return False


def check_graph_structure():
    """检查主图结构"""
    print("\n" + "="*60)
    print("🔀 检查主图结构...")
    print("="*60)
    
    try:
        from src.graph import create_tutor_graph
        print("✓ 主图导入成功")
        print("  - create_tutor_graph 函数可用")
        return True
    except Exception as e:
        print(f"✗ 主图结构错误: {e}")
        return False


def run_all_checks():
    """运行所有检查"""
    print("\n" + "="*60)
    print("✅ 分析子图集成验证")
    print("="*60)
    
    checks = [
        ("导入检查", check_imports),
        ("State 字段检查", check_state_fields),
        ("State 工厂检查", check_state_factory),
        ("分析子图结构检查", check_analysis_subgraph_structure),
        ("主图结构检查", check_graph_structure),
    ]
    
    results = []
    for check_name, check_func in checks:
        try:
            result = check_func()
            results.append((check_name, result))
        except Exception as e:
            print(f"\n❌ {check_name} 异常: {e}")
            import traceback
            traceback.print_exc()
            results.append((check_name, False))
    
    # 总结
    print("\n" + "="*60)
    print("📊 验证总结")
    print("="*60)
    
    for check_name, result in results:
        status = "✅ 通过" if result else "❌ 失败"
        print(f"{status}: {check_name}")
    
    all_passed = all(result for _, result in results)
    
    print("\n" + "="*60)
    if all_passed:
        print("🎉 所有验证通过！系统已就绪。")
        print("\n后续步骤：")
        print("1. 运行单元测试: python test_analysis_subgraph.py")
        print("2. 启动应用: python app.py")
        print("3. 在 Gradio UI 进行集成测试")
        print("4. 监控 Phoenix: http://localhost:6006")
    else:
        print("❌ 验证失败，请修复上述错误。")
        sys.exit(1)
    print("="*60)


if __name__ == "__main__":
    run_all_checks()


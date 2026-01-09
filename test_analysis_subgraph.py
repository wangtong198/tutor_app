"""测试分析子图的独立功能"""
import sys
from pathlib import Path

# 添加项目路径
sys.path.insert(0, str(Path(__file__).parent))

from src.config import init_llm
from src.subgraphs import analyze_input


def test_simple_greeting():
    """测试简单闲聊"""
    print("\n" + "="*60)
    print("测试 1: 简单闲聊")
    print("="*60)
    
    llm = init_llm()
    result = analyze_input("你好，我是小明", llm)
    
    print(f"输入: 你好，我是小明")
    print(f"合法性: {result['is_valid']}")
    print(f"意图: {result['intent']}")
    print(f"意图置信度: {result['intent_confidence']:.2f}")
    print(f"复杂度: {result['complexity']}")
    print(f"需要澄清: {result['needs_clarification']}")
    print(f"日志: {result['analysis_messages']}")
    
    assert result['is_valid'] == True, "输入应该合法"
    assert result['intent'] == 'casual', "应该识别为闲聊"
    print("✓ 测试通过")


def test_simple_math():
    """测试简单数学题"""
    print("\n" + "="*60)
    print("测试 2: 简单数学题")
    print("="*60)
    
    llm = init_llm()
    result = analyze_input("1+1等于几？", llm)
    
    print(f"输入: 1+1等于几？")
    print(f"合法性: {result['is_valid']}")
    print(f"意图: {result['intent']}")
    print(f"意图置信度: {result['intent_confidence']:.2f}")
    print(f"复杂度: {result['complexity']}")
    print(f"需要澄清: {result['needs_clarification']}")
    print(f"日志: {result['analysis_messages']}")
    
    assert result['is_valid'] == True, "输入应该合法"
    assert result['intent'] == 'learning', "应该识别为学习"
    assert result['complexity'] == 'simple', "应该识别为简单"
    print("✓ 测试通过")


def test_complex_problem():
    """测试复杂问题"""
    print("\n" + "="*60)
    print("测试 3: 复杂问题（需要多步骤）")
    print("="*60)
    
    llm = init_llm()
    result = analyze_input("给我制定一个月的学习计划，包括数学、语文和英语", llm)
    
    print(f"输入: 给我制定一个月的学习计划...")
    print(f"合法性: {result['is_valid']}")
    print(f"意图: {result['intent']}")
    print(f"意图置信度: {result['intent_confidence']:.2f}")
    print(f"复杂度: {result['complexity']}")
    print(f"复杂度置信度: {result['complexity_confidence']:.2f}")
    print(f"需要 TODO List: {result['needs_todo_list']}")
    print(f"预估步骤: {result['estimated_steps']}")
    print(f"需要澄清: {result['needs_clarification']}")
    print(f"日志: {result['analysis_messages']}")
    
    assert result['is_valid'] == True, "输入应该合法"
    assert result['intent'] == 'learning', "应该识别为学习"
    assert result['complexity'] == 'complex', "应该识别为复杂"
    print("✓ 测试通过")


def test_empty_input():
    """测试空输入"""
    print("\n" + "="*60)
    print("测试 4: 空输入（不合法）")
    print("="*60)
    
    llm = init_llm()
    result = analyze_input("", llm)
    
    print(f"输入: （空）")
    print(f"合法性: {result['is_valid']}")
    print(f"违规原因: {result['violation_reason']}")
    print(f"日志: {result['analysis_messages']}")
    
    assert result['is_valid'] == False, "空输入应该不合法"
    print("✓ 测试通过")


def test_sensitive_input():
    """测试包含敏感词的输入"""
    print("\n" + "="*60)
    print("测试 5: 敏感词检测")
    print("="*60)
    
    llm = init_llm()
    result = analyze_input("这里有暴力内容吗？", llm)
    
    print(f"输入: 这里有暴力内容吗？")
    print(f"合法性: {result['is_valid']}")
    print(f"违规原因: {result['violation_reason']}")
    print(f"日志: {result['analysis_messages']}")
    
    assert result['is_valid'] == False, "含有敏感词的输入应该不合法"
    print("✓ 测试通过")


def test_medium_complexity():
    """测试中等复杂度"""
    print("\n" + "="*60)
    print("测试 6: 中等复杂度")
    print("="*60)
    
    llm = init_llm()
    result = analyze_input("讲解一下什么是分数", llm)
    
    print(f"输入: 讲解一下什么是分数")
    print(f"合法性: {result['is_valid']}")
    print(f"意图: {result['intent']}")
    print(f"复杂度: {result['complexity']}")
    print(f"复杂度置信度: {result['complexity_confidence']:.2f}")
    print(f"需要澄清: {result['needs_clarification']}")
    print(f"日志: {result['analysis_messages']}")
    
    assert result['is_valid'] == True, "输入应该合法"
    assert result['intent'] == 'learning', "应该识别为学习"
    assert result['complexity'] in ['simple', 'moderate'], "应该识别为简单或中等"
    print("✓ 测试通过")


def run_all_tests():
    """运行所有测试"""
    print("\n" + "="*60)
    print("🧪 分析子图测试套件")
    print("="*60)
    
    try:
        test_simple_greeting()
        test_simple_math()
        test_medium_complexity()
        test_complex_problem()
        test_empty_input()
        test_sensitive_input()
        
        print("\n" + "="*60)
        print("✅ 所有测试通过！")
        print("="*60)
        
    except AssertionError as e:
        print(f"\n❌ 测试失败: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ 发生错误: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    run_all_tests()


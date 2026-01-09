# 工作流决策树与意图检测

## 📊 新增的意图检测流程

你建议添加了**意图检测（Intent Detection）** 节点，这样能够在执行任何复杂操作前先判断用户的需求，从而避免不必要的数据库查询和计算。

---

## 🔄 改进后的工作流程

### 原始流程（低效）
```
START → classify(分类) → retrieve(检索) → generate(生成) → validate(验证) → END
         ↑
         问题：即使用户闲聊（如"你好"），也会执行分类、检索等耗时操作
```

### 新流程（优化）
```
START → detect_intent(意图检测)
         ↓
    [是否学习相关?]
      ↙           ↘
   YES             NO
    ↓               ↓
classify      generate(直接回复)
    ↓               ↓
retrieve         END
    ↓
generate
    ↓
validate
    ↓
   END
```

---

## 📋 意图分类（三分类）

### 1️⃣ `learning` - 学习相关
**特征：** 用户提出与学习、做题、知识点相关的问题

**示例：**
- "小明有 5 个苹果..."（数学题）
- "请解释'五彩缤纷'的意思"（语文题）
- "帮我讲解一下分数乘法"（知识点答疑）
- "这道题怎么做？"（求解题）

**流程：** `detect_intent → classify → retrieve → generate → validate`

**特点：**
- ✅ 执行完整的 RAG 流程
- ✅ 从知识库检索相关教学素材
- ✅ 生成后进行质量检查（确保不直接给答案）
- ⏱️ 耗时较长（需要向量检索 + LLM 调用 + 验证）

---

### 2️⃣ `casual` - 闲聊
**特征：** 用户只是打招呼或闲聊，与学习无关

**示例：**
- "你好！"
- "今天天气很好呀"
- "你是谁？"
- "再见！"
- "你能做什么？"

**流程：** `detect_intent → generate → END`

**特点：**
- ✅ 跳过分类、检索等步骤
- ✅ 直接调用 LLM 生成友好的回复
- ✅ 无需质量检查（没有约束要求）
- ⚡ 响应速度快

---

### 3️⃣ `other` - 其他不确定的内容

**特征：** 无法明确判断是学习还是闲聊的模糊内容

**示例：**
- "什么是人工智能？"（既可能是知识科普，也可能只是闲聊）
- "算式怎么算？"（表述不清）

**流程：** `detect_intent → generate → END`

**特点：**
- ✅ 保险起见，不进行向量检索
- ✅ 交由 LLM 直接处理
- ✅ LLM 可以自主判断是否需要更多细节信息

---

## 🎯 设计优势

| 方面 | 原始流程 | 新流程 |
|------|--------|--------|
| **用户说'你好'** | ❌ 分类 + 检索 + 生成 | ✅ 直接生成回复 |
| **向量库查询** | 🔴 每次都查询 | 🟢 仅学习相关时查询 |
| **Token 消耗** | 📈 高（不必要的上下文） | 📉 低（只在需要时） |
| **响应速度** | 🐢 慢（5-10s） | 🐇 快（1-2s） |
| **用户体验** | 一般 | 优秀 |

---

## 🔧 代码实现要点

### 1. 意图检测节点（detect_intent）

在 `src/nodes.py` 中添加：
```python
def detect_intent(self, state: TutorState) -> dict:
    """使用 LLM 判断用户意图"""
    # 通过 LLM with_structured_output 确保返回固定的 Intent 分类
    response = self.llm.with_structured_output(Intent).invoke(messages)
    return {"intent": response.intent}
```

### 2. 路由逻辑（route_by_intent）

在 `src/graph.py` 中：
```python
def route_by_intent(state: TutorState) -> str:
    intent = state.get("intent", "other")
    if intent == "learning":
        return "classify"  # 学习 → 进入 RAG 流程
    else:
        return "generate"  # 闲聊 → 直接生成
```

### 3. 条件验证（check_validation）

修改验证逻辑，只对学习内容进行质量检查：
```python
def check_validation(state: TutorState) -> str:
    if state.get("intent") != "learning":
        return END  # 闲聊内容不需要验证
    # 学习内容才进行质量检查
    if state.get("error"):
        return "generate"  # 质量不过关则重新生成
    return END
```

---

## 📈 可能的后续优化

### 1. 多语言支持
如果系统要支持多种语言，可以在意图检测同时识别语言。

### 2. 情绪检测
结合意图检测，可以识别用户的情绪状态（开心/沮丧/困惑），从而调整回复风格。

### 3. 难度评估
对于学习相关的内容，可以在意图检测后进行难度评估，决定是否需要更详细的讲解。

### 4. 上下文感知
记录用户的完整对话历史，在检测意图时参考之前的问题，识别"追问"。

例如：
```
用户：小明有 5 个苹果  [意图: learning]
用户：他吃了几个？     [意图: learning + 追问（需要结合上文）]
```

---

## ✅ 验证方式

启动应用后，可以在 Phoenix 追踪界面查看：

1. **闲聊请求的流程**
   ```
   Span: detect_intent
   └─ intent: "casual"
      └─ Span: generate
         └─ message: "你好！我是小学辅导助手..."
   ```
   
   ⚠️ 注意：没有 `classify` 和 `retrieve` 节点

2. **学习请求的流程**
   ```
   Span: detect_intent
   └─ intent: "learning"
      └─ Span: classify
         └─ Span: retrieve
            └─ Span: generate
               └─ Span: validate
   ```
   
   ✅ 完整的 RAG 流程

---

## 总结

通过添加意图检测，我们实现了：
- 📊 **智能路由**：根据用户意图选择最合适的处理流程
- ⚡ **性能优化**：避免不必要的向量库查询
- 💰 **成本降低**：减少 LLM 调用和 Token 消耗
- 👥 **体验提升**：闲聊和提问都能得到快速响应


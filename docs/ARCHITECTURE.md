# 架构设计文档

## 📐 整体架构

本项目采用**分层解耦**设计，完整实现了之前讨论的企业级 AI Agent 架构模式。

```
┌──────────────────────────────────────────────────────────────┐
│                   Layer 1: Interface                          │
│                   Gradio Web UI (app.py)                      │
│                   • 题目输入                                   │
│                   • 讲解展示                                   │
│                   • 会话管理                                   │
└──────────────────────────────────────────────────────────────┘
                            ↓
┌──────────────────────────────────────────────────────────────┐
│                Layer 2: Guardrails (内置)                     │
│                    • 输入关键词过滤                            │
│                    • 输出质量检查 (validate_output)            │
│                    • 防止直接给答案                            │
└──────────────────────────────────────────────────────────────┘
                            ↓
┌──────────────────────────────────────────────────────────────┐
│          Layer 3: LangGraph Orchestration (src/graph.py)      │
│                                                               │
│   START → classify → retrieve → generate → validate → END    │
│                                    ↓                          │
│                               [if error]                      │
│                                    ↓                          │
│                                re-generate                    │
│                                                               │
│   • SqliteSaver Checkpointer (Durable Execution)             │
│   • Thread-based session management                          │
└──────────────────────────────────────────────────────────────┘
                            ↓
┌──────────────────────────────────────────────────────────────┐
│       Layer 4: Cognitive Core (src/nodes.py)                  │
│                                                               │
│   📍 classify_question                                        │
│      └─ 简单规划：判断题目类型（数学/语文/英语）               │
│                                                               │
│   📍 retrieve_knowledge                                       │
│      └─ 记忆检索：从向量库查找相关教学素材                     │
│                                                               │
│   📍 generate_explanation                                     │
│      └─ 推理生成：基于检索结果 + Few-shot Prompt               │
│                                                               │
│   📍 validate_output                                          │
│      └─ 质量控制：确保符合教学规范                             │
└──────────────────────────────────────────────────────────────┘
                            ↓
┌──────────────────────────────────────────────────────────────┐
│    Layer 5: LangChain Components (src/config.py, tools.py)   │
│                                                               │
│   🔧 本地 LLM (ChatOpenAI 兼容接口)                           │
│      • Ollama / vLLM / 自定义                                 │
│                                                               │
│   🔧 嵌入模型 (HuggingFaceEmbeddings)                         │
│      • bge-small-zh-v1.5 (本地推理)                           │
│                                                               │
│   🔧 向量检索 (Chroma VectorStore)                            │
│      • 题库 + 知识点素材                                      │
│                                                               │
│   🔧 工具集 (可选)                                            │
│      • record_answer_history                                 │
│      • get_student_weak_points                               │
│      • simple_calculator                                     │
└──────────────────────────────────────────────────────────────┘
                            ↓
┌──────────────────────────────────────────────────────────────┐
│           Layer 6: Infrastructure & Observability             │
│                                                               │
│   💾 SQLite (tutor_checkpoints.db)                           │
│      • LangGraph Checkpoints                                 │
│      • 答题历史记录                                           │
│                                                               │
│   💾 Chroma DB (chroma_db/)                                  │
│      • 向量索引                                               │
│                                                               │
│   📊 Arize Phoenix (http://localhost:6006)                   │
│      • LLM 调用追踪                                           │
│      • 性能监控                                               │
└──────────────────────────────────────────────────────────────┘
```

---

## 🔄 与原始架构的对应关系

### 原始设计（理论架构）

```
Frontend / UI
    ↓
API Gateway / Auth Layer + Logging / Observability
    ↓
LangGraph Runtime Engine
    ↓
DeepAgents Harness
    ↓
LangChain Components
    ↓
Database / Index / Data Sources
```

### 本项目实现（实际架构）

| 原始层级 | 本项目实现 | 说明 |
|---------|-----------|------|
| **Frontend / UI** | Gradio (app.py) | 简单易用的 Web 界面 |
| **API Gateway / Auth** | 简化（Gradio 内置） | MVP 阶段暂不需要复杂认证 |
| **Logging / Observability** | Arize Phoenix | 完整追踪 LLM 调用链 |
| **LangGraph Runtime** | src/graph.py | 工作流编排 + SqliteSaver |
| **DeepAgents Harness** | src/nodes.py | 简单规划 + 记忆检索 |
| **LangChain Components** | src/config.py + tools.py | 本地模型 + 工具集 |
| **Database / Index** | SQLite + Chroma | 结构化 + 向量化存储 |

---

## 🎯 关键设计决策

### 1. 为什么用 Gradio 而不是 FastAPI？

**选择 Gradio 的原因：**
- ✅ 快速原型：无需写前端代码
- ✅ 自动生成 API：支持 `/api/predict` 端点
- ✅ 内置会话管理：通过 `gr.State`
- ✅ 适合演示和内部工具

**何时切换到 FastAPI：**
- 需要复杂的 API 设计
- 需要细粒度的权限控制
- 需要对接移动端 App

---

### 2. 为什么用 SqliteSaver 而不是 PostgreSQL？

**选择 SQLite 的原因：**
- ✅ 零配置：不需要额外服务
- ✅ 轻量级：适合单机部署
- ✅ 完全支持 LangGraph Checkpointer

**何时切换到 PostgreSQL：**
- 多用户并发 > 100
- 需要分布式部署
- 需要高可用保障

---

### 3. 为什么用 Chroma 而不是 Milvus？

**选择 Chroma 的原因：**
- ✅ 开箱即用：pip install 即可
- ✅ 本地持久化：不需要额外服务
- ✅ 与 LangChain 深度集成

**何时切换到 Milvus：**
- 向量数据量 > 100 万
- 需要高性能检索（< 10ms）
- 需要集群部署

---

### 4. 为什么用 Arize Phoenix 而不是 LangSmith？

**选择 Phoenix 的原因：**
- ✅ 完全开源免费
- ✅ 本地部署（数据不出网）
- ✅ 支持 LangChain 自动追踪

**Phoenix vs LangSmith 对比：**

| 特性 | Phoenix | LangSmith |
|------|---------|-----------|
| 开源 | ✅ | ❌ |
| 本地部署 | ✅ | ❌ |
| 追踪功能 | ✅ | ✅ |
| 数据集管理 | ❌ | ✅ |
| 在线评估 | 基础 | 完善 |
| 团队协作 | ❌ | ✅ |

---

## 🔐 安全与合规

### 1. 数据隐私

**本项目的优势：**
- ✅ 所有数据本地存储
- ✅ 不依赖外部 API（除非你选择云端 LLM）
- ✅ 可完全离线运行

**符合：**
- 《儿童个人信息保护规定》
- 教育行业数据安全要求

### 2. 内容安全

**已实现的机制：**

1. **输入过滤**（safety_rules.json）
   - 关键词黑名单
   - 敏感内容拦截

2. **输出验证**（validate_output 节点）
   - 正则检测直接答案
   - 自动重试生成

3. **教学规范约束**（Prompt 设计）
   - 明确禁止直接给答案
   - 要求启发式教学

---

## 📊 性能指标

### 预期性能（基于本地 7B 模型）

| 指标 | 目标值 | 说明 |
|------|--------|------|
| 单次辅导响应时间 | < 10s | 包含分类、检索、生成 |
| 向量检索延迟 | < 100ms | Chroma 本地查询 |
| Checkpoint 写入 | < 50ms | SQLite 写入 |
| 并发用户数 | 10-20 | 单机部署 |

### 优化建议

1. **GPU 加速**
   ```python
   # 在 config.py 中
   embeddings = HuggingFaceEmbeddings(
       model_kwargs={'device': 'cuda'}  # 使用 GPU
   )
   ```

2. **缓存热点数据**
   ```python
   from functools import lru_cache
   
   @lru_cache(maxsize=100)
   def cached_retrieve(query):
       return vectorstore.similarity_search(query)
   ```

3. **批量处理**
   ```python
   # 使用 batch 替代多次 invoke
   results = graph.batch([...])
   ```

---

## 🧪 测试策略

### 单元测试（建议添加）

```python
# tests/test_nodes.py
def test_classify_question():
    nodes = TutorNodes(llm, vectorstore)
    result = nodes.classify_question({
        "question": "小明有 5 个苹果"
    })
    assert result["question_type"] == "数学"

def test_validate_output_rejects_direct_answer():
    nodes = TutorNodes(llm, vectorstore)
    result = nodes.validate_output({
        "explanation": "答案是 3"
    })
    assert result["error"] is not None
```

### 集成测试

```python
# tests/test_graph.py
def test_full_workflow():
    result = graph.invoke({
        "question": "小明有 5 个苹果，吃了 2 个，还剩几个？",
        "student_id": "test_001"
    })
    
    assert "explanation" in result
    assert "答案是" not in result["explanation"]
```

### 追踪验证

通过 Phoenix Dashboard 检查：
- 是否所有节点都被执行
- LLM 调用是否符合预期
- 是否有异常或超时

---

## 🚀 扩展路线图

### Phase 2: 增强功能（2-3 周）

1. **OCR 集成**
   ```python
   from paddleocr import PaddleOCR
   
   @tool
   def ocr_recognize(image_path: str):
       ocr = PaddleOCR(lang='ch')
       result = ocr.ocr(image_path)
       return extract_text(result)
   ```

2. **HITL（人机协作）**
   ```python
   from langgraph.types import interrupt
   
   def parent_review_node(state):
       # 需要家长审核
       approval = interrupt("需要家长确认")
       if not approval:
           return {"error": "家长拒绝"}
       return state
   ```

3. **学生档案系统**
   ```sql
   CREATE TABLE student_profile (
       student_id TEXT PRIMARY KEY,
       weak_points JSON,
       strong_points JSON,
       learning_style TEXT
   );
   ```

### Phase 3: 生产就绪（1-2 月）

1. **Docker 部署**
   ```dockerfile
   FROM python:3.10-slim
   COPY . /app
   RUN pip install -r requirements.txt
   CMD ["python", "app.py"]
   ```

2. **负载均衡**
   - 使用 Nginx 反向代理
   - 多实例部署

3. **监控告警**
   - 集成 Prometheus + Grafana
   - 关键指标：响应时间、错误率、Token 消耗

---

## 📝 总结

本项目是一个**完整的、可运行的、可扩展的** AI 辅导系统原型，它：

✅ **实现了前面讨论的分层架构**
✅ **全部使用免费开源组件**
✅ **支持完全本地部署**
✅ **具备 Durable Execution 能力**
✅ **集成了可观测性工具**
✅ **符合教育场景的安全要求**

从 MVP 到生产的演进路径清晰，可根据实际需求逐步迭代。



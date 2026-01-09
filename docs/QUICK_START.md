# 快速启动指南

## 📋 前置准备

### 1. 启动本地 LLM

选择以下任一方案：

#### 方案 A：使用 Ollama（推荐，最简单）

```bash
# 安装 Ollama
curl -fsSL https://ollama.com/install.sh | sh

# 拉取中文模型
ollama pull qwen2.5:7b

# Ollama 会自动启动服务在 http://localhost:11434
```

#### 方案 B：使用 vLLM（性能更好）

```bash
# 安装 vLLM
pip install vllm

# 启动服务
python -m vllm.entrypoints.openai.api_server \
    --model Qwen/Qwen2.5-7B-Instruct \
    --host 0.0.0.0 \
    --port 8000
```

#### 方案 C：使用你已有的本地模型

如果你的模型服务支持 OpenAI 兼容接口，直接配置即可。

---

## 🚀 5 分钟快速启动

### 步骤 1：创建虚拟环境

```bash
cd tutor-app
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
```

### 步骤 2：安装依赖

```bash
pip install -r requirements.txt
```

### 步骤 3：配置环境变量

```bash
# 复制配置文件
cp env.example .env

# 根据你的 LLM 服务修改 .env
# 如果使用 Ollama：
#   LOCAL_LLM_URL=http://localhost:11434/v1
# 如果使用 vLLM：
#   LOCAL_LLM_URL=http://localhost:8000/v1
```

### 步骤 4：测试 LLM 连接

```bash
python scripts/test_connection.py

# 输出示例：
# ✅ LLM 连接成功！
#    响应：你好！我是一个 AI 助手...
```

### 步骤 5：初始化数据

```bash
python scripts/init_data.py

# 输出示例：
# ✅ 成功导入 13 条数据到向量库
```

### 步骤 6：启动 Phoenix（可选，用于追踪）

```bash
# 需要 Docker
docker compose up -d

# 访问 http://localhost:6006
```

### 步骤 7：启动应用

```bash
python app.py

# 访问 http://localhost:7860
```

---

## 🧪 测试运行

### 测试用例 1：数学题

**输入：**
```
小明有 5 个苹果，吃了 2 个，还剩几个？
```

**预期输出：**
- ✅ 不直接给出答案 "3"
- ✅ 用启发式问题引导思考
- ✅ 举生活中的例子

### 测试用例 2：语文题

**输入：**
```
请解释词语：五彩缤纷
```

**预期输出：**
- ✅ 用儿童化语言解释
- ✅ 结合具体场景
- ✅ 提供引导性问题

### 测试用例 3：会话恢复

1. 输入一个问题，获得回答
2. 刷新浏览器页面
3. 再次输入问题
4. **预期：** 系统能继续之前的会话（thread_id 保持）

---

## 🐛 常见问题

### Q1: "Connection refused" 错误

**原因：** 本地 LLM 服务未启动

**解决：**
```bash
# 检查 LLM 服务是否运行
curl http://localhost:8000/v1/models  # 或你配置的端口

# 如果没有响应，请先启动 LLM 服务
```

### Q2: 嵌入模型下载很慢

**原因：** 需要从 HuggingFace 下载模型（约 100MB）

**解决：**
```bash
# 方案 1：使用国内镜像
export HF_ENDPOINT=https://hf-mirror.com

# 方案 2：手动下载后放到指定目录
# 下载地址：https://hf-mirror.com/BAAI/bge-small-zh-v1.5
# 放到：~/.cache/huggingface/hub/
```

### Q3: Phoenix 启动失败

**原因：** Docker 未安装或端口被占用

**解决：**
```bash
# 检查 Docker
docker --version

# 检查端口占用
lsof -i :6006

# 如果不需要追踪功能，可以跳过 Phoenix
# 系统会继续正常运行
```

### Q4: 回答质量不好

**可能原因：**
1. 模型能力不足（建议使用 7B+ 参数模型）
2. Prompt 需要调优
3. 向量检索未召回相关内容

**优化方法：**
1. 更换更强的本地模型
2. 修改 `src/nodes.py` 中的 Prompt
3. 增加更多 Mock 数据

---

## 📊 监控与调试

### 查看 Phoenix 追踪

访问 http://localhost:6006，可以看到：

- 每个问题的完整处理流程
- LLM 的输入输出
- 向量检索结果
- 执行耗时分析

### 查看 Checkpoint 数据

```bash
# SQLite 数据库
sqlite3 tutor_checkpoints.db

# 查询会话
SELECT * FROM checkpoints;
```

### 查看向量库

```bash
# Chroma 持久化目录
ls -lh chroma_db/
```

---

## 🎯 下一步

- [ ] 增加更多真实题目到 `mock_data/questions.json`
- [ ] 调优 Prompt（`src/nodes.py` 中的 `generate_explanation`）
- [ ] 集成 OCR（用于拍照识别题目）
- [ ] 添加学生档案管理
- [ ] 实现家长审核功能（HITL）

---

## 💬 获取帮助

如遇到问题，请检查：

1. **系统日志：** 运行 `python app.py` 时的控制台输出
2. **Phoenix 追踪：** http://localhost:6006
3. **LLM 服务日志：** 检查你的 LLM 服务日志

祝使用愉快！🎉



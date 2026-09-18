# 场景化词汇学习工具

一个基于 FastAPI 和 LangChain 的四六级英语情景对话生成工具，使用火山 CodingPlan 作为 LLM 后端。

## 项目结构

```
.
├── agent_rules/              # 智能体规则文件
│   ├── IDENTITY.md          # 模型身份定义
│   ├── AGENTS.md            # 硬性创作规则
│   ├── format_spec.md       # 输出格式规范
│   └── dialogue_task.tpl    # 任务模板
├── backend/                 # 后端代码
│   ├── __init__.py
│   ├── main.py              # FastAPI 主应用
│   ├── config.py            # 配置文件
│   ├── database.py          # 数据库连接
│   ├── models.py            # 数据库模型
│   ├── schemas.py           # Pydantic 模式
│   ├── llm/                 # LLM 相关模块
│   │   ├── __init__.py
│   │   ├── prompt_loader.py # 提示词加载器
│   │   ├── volc_llm.py      # 火山 LLM 适配器
│   │   └── dialogue_chain.py # 对话生成链
│   └── routers/             # API 路由
│       ├── __init__.py
│       └── dialogue.py      # 对话生成路由
├── frontend/                # 前端代码
├── vocab.db                 # SQLite 数据库
├── requirements.txt         # Python 依赖
└── test_dialogue.py         # 测试文件
```

## 功能特性

1. **LangChain 链路调用火山 CodingPlan** - 使用 LangChain 框架集成火山引擎的 LLM 服务
2. **FastAPI + LangChain 适配** - 高性能异步 Web API，支持对话生成
3. **多场景词汇学习** - 支持 9 大一级场景，每个场景包含多个细分主题
4. **规则驱动的内容生成** - 通过 MD 文件管理生成规则，灵活可配置

## 安装和运行

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 配置环境变量

```bash
export VOLC_API_KEY="your-volc-api-key"
export VOLC_BASE_URL="https://ark.cn-beijing.volces.com/api/v3"
export MODEL_NAME="ep-20241203153718-9x42h"
```

### 3. 运行服务

```bash
uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
```

### 4. 运行测试

```bash
python test_dialogue.py
```

## API 文档

启动服务后，访问 `http://localhost:8000/docs` 查看完整的 API 文档。

### 主要接口

- `GET /api/scenes` - 获取所有一级场景
- `GET /api/scenes/{scene}/topics` - 获取指定场景的所有主题
- `GET /api/words` - 获取指定场景和主题的词汇
- `POST /api/words` - 创建新词汇
- `POST /api/dialogue/create` - 生成情景对话

## 使用示例

### 生成情景对话

```bash
curl -X POST "http://localhost:8000/api/dialogue/create" \
  -H "Content-Type: application/json" \
  -d '{
    "scene": "校园学习",
    "topic": "作业与学术写作",
    "user_require": "生成一个关于如何准备论文写作的对话"
  }'
```


 nohup venv/bin/python -m
  uvicorn backend.main:app --host 0.0.0.0 --port 8001





• 这个服务是 systemd 托管的（单元名 codex-english.service，端口 8001，WorkingDirectory=/home/ubuntu/codex_english）。

  ## 重启命令

  sudo systemctl restart codex-english

  ## 确认重启成功

  systemctl status codex-english --no-pager

  看最近日志（确认启动无报错、Application started successfully）：

  journalctl -u codex-english -n 50 --no-pager

  实时跟日志（重启后再触发一次 AI 生成，验证是否还出空内容）：

  journalctl -u codex-english -f



## 许可证

MIT License

# 场景化词汇学习工具 — 核心模块代码摘要卡

> 用途：快速定位问题、梳理模块职责、记录关键修改点
> 生成日期：2026-09-13
> 技术栈：FastAPI + SQLAlchemy(SQLite) + LangChain + aiohttp + 前端原生HTML

---

## 一、进程与部署

| 项 | 值 |
|---|---|
| systemd 服务 | `scenedict.service`（`/etc/systemd/system/scenedict.service`） |
| 服务工作目录 | `/home/ubuntu/codex_project`（⚠️ 与当前代码目录**不同**，勿混淆） |
| 服务运行命令 | `sandbox_venv/bin/python -m uvicorn backend.main:app --port 8000`（属 codex_project 项目） |
| 本目录手动进程 | `/home/ubuntu/codex_english/venv/bin/python -m uvicorn backend.main:app --port 8001`（属 codex_english 项目，PID 960，8月10日起未重启） |
| 启动入口 | `backend.main:app` |

> ⚠️ **端口 8000 与 8001 是两个不同项目！** 排查报错前先确认前端连的是哪个端口。

---

## 二、环境变量（.env）

文件位置：`/home/ubuntu/codex_english/.env`

| 变量 | 当前值 | 用途 |
|---|---|---|
| `ARK_API_KEY` | `ark-2b85ba82-...-2d17a` | 旧火山密钥（已弃用） |
| `VOLC_BASE_URL` | `https://ark.cn-beijing.volces.com/api/coding/v3` | 旧火山地址（已弃用） |
| `MODEL_NAME` | `doubao-seed-2.0-lite` | 旧火山模型（已弃用） |
| `AMD_API_KEY` | `rc-7dfd7d2a...af1` | **当前生效** AMD 密钥 |
| `AMD_BASE_URL` | `https://developer.amd.com.cn/radeon/api/v1` | **当前生效** AMD 地址 |
| `AMD_MODEL_NAME` | `Qwen3.8-Flash-Next` | **当前生效** AMD 模型 |

---

## 三、LLM 双套实现（易踩坑点）

### 套件 A：`backend/llm/`（LangChain 版） — 用于 `/api/dialogue/create`
- `backend/llm/volc_llm.py` → `ChatOpenAI`，读 `backend/config.py` 的 `VOLC_API_KEY/VOLC_BASE_URL/MODEL_NAME`
- `backend/config.py` **已改为读 AMD 变量**（第 16-18 行）
- `backend/llm/prompt_loader.py` → `AgentRuleLoader`，加载 `agent_rules/` 下 IDENTITY/AGENTS/format_spec/dialogue_task.tpl
- `backend/llm/dialogue_chain.py` → `generate_english_dialogue()`：目前用**最简单 prompt**（已简化），`llm.ainvoke()`
- ⚠️ `prompt_loader.py` 构造的完整 system 消息链在 dialogue_chain 中未使用（被简化 prompt 替代）

### 套件 B：`llm_volc_responses/`（aiohttp 直连版） — 用于 `/api/examples/generate`
- `llm_volc_responses/client.py` → `VolcCodingResponsesClient`，异步 aiohttp 直连 `/chat/completions`
- `llm_volc_responses/config.py` **2026-09-13 已改为读 AMD 变量**（此前读 ARK/VOLC 旧变量导致 400 报错）
- 请求头：`Authorization: Bearer {api_key}`；payload：`model/messages/temperature/max_tokens`
- 会话管理：内存字典 `sessions`，首轮注入 `agent_rules/IDENTITY.md + AGENTS.md` 全文作为 system 消息
- 全局单例：`llm_client = VolcCodingResponsesClient()`

> 🔧 **2026-09-13 修复记录**：`llm_volc_responses/config.py` 的 VOLC_API_KEY/VOLC_BASE_URL/MODEL_NAME 从旧火山变量改为 AMD 变量（与 backend/config.py 保持一致）。改后需重启对应进程（8001）生效。

---

## 四、Backend 模块地图

| 文件 | 职责 | 关键点 |
|---|---|---|
| `backend/main.py` (281行) | FastAPI 主应用 | 启动时 `load_dotenv()`；引入 `llm_volc_responses.client.llm_client`；定义全部 API 路由 + `/api/examples/generate` |
| `backend/config.py` | 全局配置 | BASE_DIR；LLM 三变量（已切 AMD）；TEMPERATURE=0.72；MAX_TOKENS=1500；TIMEOUT=30；setup_logger |
| `backend/database.py` | SQLAlchemy 连接 | `sqlite:///./vocab.db`（相对路径，依赖运行 CWD）；`get_db` 依赖注入 |
| `backend/models.py` | ORM 模型 | `SceneWord`（词表）；`ExampleParagraph`（AI 生成示例段落） |
| `backend/schemas.py` | Pydantic 模式 | SceneWord/ExampleParagraph 的 Create/Response |
| `backend/routers/dialogue.py` | `/api/dialogue/create` | 查词 → `generate_english_dialogue()` |
| `backend/llm/*` | LangChain 链 | 见上"套件 A" |

### main.py 关键接口
- `GET /api/scenes` → 9 大一级场景（静态常量）
- `GET /api/scenes/{scene}/topics` → 主题列表（DB 去重）
- `GET /api/words` → 分页词表
- `POST /api/words` → 新建词
- `GET /api/examples` → 示例段落列表
- `POST /api/examples/generate` → **AI 生成示例**（走 llm_client，报错源头，session_id 随机、用完 clear）
- `POST /api/dialogue/create` → AI 对话（走 LangChain llm）
- 静态常量：TENSES(8时态)、GERUND_CATS(14类动名词)、PATTERN_CATS(12类句型)
- `load_relevant_doc_content()` → 按场景/主题截取 `场景常用单词.md` 素材

---

## 五、前端

- `frontend/index.html`（单文件）— API 地址自动判断：`window.location.port ? 同源主机:8000 : localhost:8000`（→ 实际打到 8000 端口的 codex_project！需注意）
- ⚠️ 前端默认连 **8000**，而后端 LLM 修复在 **8001**。若前端报 LLM 错，需确认连的是哪个服务。

---

## 六、规则文件（agent_rules/）

| 文件 | 内容 |
|---|---|
| `IDENTITY.md` | 模型身份：四六级英语教研助手（基础身份/专业边界/行为准则） |
| `AGENTS.md` | 硬性创作规则：9场景/14类动名词/12类句型/8时态约束、禁止自创词 |
| `format_spec.md` | 输出排版模板（对话+三模块复盘清单） |
| `dialogue_task.tpl` | Jinja2 任务模板（scene/topic/word_list/user_require 渲染） |

---

## 七、数据文件

- `vocab.db`（SQLite，389KB）— 场景词表 + 示例段落
- `场景常用单词.md` — 场景词汇素材（load_relevant_doc_content 读取）
- `单词句型时态场景汇总.md` — 句型/时态汇总
- `例句文档.md` — 例句库
- `init.sql` / `init_db.sql` — 建表初始化脚本
- `parse_and_populate.py` / `parse_example_paragraphs.py` — 数据导入脚本

---

## 八、测试脚本（根目录）

| 文件 | 说明 |
|---|---|
| `test_llm.py` | 打印 ARK/VOLC 环境变量（旧变量，已过时） |
| `test_llm_client.py` | `load_dotenv(.env)` 后测 `llm_client`（现应读 AMD） |
| `test_simple_prompt.py` | 简单提示词测 LangChain llm |
| `test_random_scene.py` | 随机场景完整链路（参考 prompt 来源） |

---

## 九、常见问题排查路径

1. **AI 生成报 400/401** → 看 `logs/error.log` 中 URL：
   - 若 URL 是 `ark.cn-beijing.volces.com` → 进程未重启/读旧变量（改 `.env` 后必须重启对应端口进程）
   - 若 URL 是 `developer.amd.com.cn` 仍 4xx → 密钥/模型名/路径可能不对
2. **改代码不生效** → 确认改的是 `codex_english`（8001）还是 `codex_project`（8000）下的副本，两边是独立项目
3. **`vocab.db` 找不到** → SQLite 相对路径依赖启动时 CWD，systemd 服务记得设 `WorkingDirectory`
4. **端口混淆** → 8000=codex_project(scenedict.service)、8001=codex_english(手动 nohup 启动)

---

## 十、当前遗留问题（待处理）

- [ ] 8001 进程（PID 960）自 8月10日未重启，AMD 配置修改**尚未生效**，需重启该进程
- [ ] `backend/llm/dialogue_chain.py` 的 prompt 被简化为最简版，完整规则链（prompt_loader）未启用
- [ ] README 仍描述火山配置，未同步 AMD
- [ ] `frontend/index.html` 硬编码优先连 8000，与 LLM 修复端口(8001)可能不一致

---

## 十一、前端摘要卡（frontend/index.html）

> 单文件 SPA，原生 JS + fetch，无构建工具。行号以当前文件为准。

### 基本信息
| 项 | 值 |
|---|---|
| 文件 | `frontend/index.html`（单文件，约600行） |
| API 前缀 | `const API_BASE = "/api"`（第163行） |
| 数据交互 | 原生 `fetch`，JSON，无 axios |
| 页面模块 | 场景/主题级联下拉 + 类型切换(单词/例句) + 单词卡片 + 例句展开/收起 + 日志面板 + 新增弹窗 |

### 前端函数清单（含行号）

| 函数/回调 | 行号 | 触发时机 | 调用接口 |
|---|---|---|---|
| `API_BASE` 常量 | 163 | — | 所有请求前缀 `/api` |
| `loadScenes()` | 238 | 页面初始化、新增成功后 | `GET /api/scenes` |
| `loadModalScenes()` | 251 | 打开新增弹窗 | `GET /api/scenes`（填两个下拉框） |
| `loadTopics(scene)` | 265 | 主下拉选场景 | `GET /api/scenes/{scene}/topics` |
| `loadModalTopics(scene)` | 279 | 弹窗内选场景 | `GET /api/scenes/{scene}/topics`（填两个下拉框） |
| `loadWords(reset)` | 295 | 类型=单词时加载列表 | `GET /api/words?scene=&topic=&offset=` |
| `loadExamples(reset)` | 333 | 类型=例句时加载列表 | `GET /api/examples?scene=&topic=&offset=` |
| `loadContent(reset)` | 388 | 类型/主题/加载更多统一入口 | 按 currentType 转发到 loadWords/loadExamples |
| typeSelect change | 396 | 切换单词/例句 | → `loadContent(true)` |
| sceneSelect change | 404 | 选场景 | → `loadTopics` |
| newScene change | 419 | 弹窗选场景 | → `loadModalTopics` |
| aiScene change | 429 | AI弹窗选场景 | → `loadModalTopics` |
| topicSelect change | 439 | 选主题 | → `loadContent(true)` |
| resetBtn click | 447 | 重置 | 清空本地状态，不发请求 |
| loadMoreBtn click | 459 | 加载更多 | `currentOffset += 20` → `loadContent(false)` |
| addWordBtn click | 464 | 新增单词弹窗 | → `loadModalScenes` + `loadModalTopics` |
| quickAddWordBtn click | 481 | 快速新增弹窗 | 同 addWordBtn |
| addAIExampleBtn click | 495 | 新增AI例句弹窗 | → `loadModalScenes` + `loadModalTopics` |
| submitBtn click | 532 | 提交新增单词 | `POST /api/words` |
| aiSubmitBtn click | 570 | 提交AI例句 | `POST /api/examples/generate` |

### 前端关键流程
```
页面加载 → loadScenes()
选场景 → loadTopics() → 选主题 → loadContent() → loadWords/loadExamples
加载更多 → offset+20 → loadContent(false)
新增单词 → 弹窗 → POST /api/words → 成功后刷新 loadScenes + loadWords
新增AI例句 → 弹窗 → POST /api/examples/generate → 成功后刷新 loadScenes + loadExamples
```

> ⚠️ **前端未调用** `POST /api/dialogue/create`（对话生成路由），该接口只能 curl/Swagger 手动调。
> ⚠️ **静态托管缺失**：FastAPI 未 mount 前端目录，需独立静态服务器/nginx 同源代理 `/api`。

---

## 十二、后端摘要卡（backend/main.py）

> FastAPI 主应用，SQLite(SQLAlchemy) + aiohttp 直连 AMD LLM。行号以当前文件为准。

### 基本信息
| 项 | 值 |
|---|---|
| 启动入口 | `uvicorn backend.main:app` |
| 数据库 | SQLite `vocab.db`（相对路径，依赖运行 CWD） |
| LLM 客户端 | `llm_volc_responses.client.llm_client`（全局单例，aiohttp 直连） |
| 中间件 | CORS(全开放) + `log_requests` 请求日志 |
| 静态常量 | TENSES(8时态)/GERUND_CATS(14类动名词)/PATTERN_CATS(12类句型) |

### 后端函数清单（含行号）

| 函数 | 行号 | 职责 |
|---|---|---|
| `load_relevant_doc_content(scene, topic)` | 47 | 解析 `场景常用单词.md`：按一级场景切分 → 按"## 细分主题"切分 → 取前1500字符作LLM素材 |
| `log_requests(request, call_next)` | 93 | HTTP中间件：记录每个请求的方法/路径/状态码/耗时到 logs |
| `get_scenes(db)` | 108 | `GET /api/scenes`：`distinct(SceneWord.scene)` 去重查9大场景 |
| `get_topics(scene, db)` | 120 | `GET /api/scenes/{scene}/topics`：按场景去重查主题 |
| `get_words(scene, topic, offset, limit, db)` | 134 | `GET /api/words`：分页查词（默认limit=20） |
| `create_word(word, db)` | 154 | `POST /api/words`：新增单词入库 |
| `get_examples(scene, topic, offset, limit, db)` | 169 | `GET /api/examples`：分页查例句 |
| `generate_example(req, db)` | 193 | `POST /api/examples/generate`：**AI例句生成核心**（见下） |
| `startup_event()` | 276 | 启动日志 |
| `shutdown_event()` | 280 | 关闭日志 |

### generate_example 核心链路（193行）
```
① SQLite 查该场景/主题前8个词 word_list
② load_relevant_doc_content() → 场景常用单词.md 素材（前1500字）
③ 手工拼接 user_query 提示词（含8时态/14动名词/12句型常量 + 素材）
④ session_id = f"example-{random.randint(1000,9999)}"  ← 每次随机
⑤ await llm_client.invoke(session_id, user_query)      ← 实际LLM调用（aiohttp→AMD）
⑥ await llm_client.clear_session(session_id)           ← 用完即弃，无上下文累积
⑦ 结果写入 example_paragraph 表 → 返回
```

> ⚠️ 报错排查：AI生成4xx时看 `logs/error.log` 的URL，确认是 AMD 域名且进程已重启。

---

## 十三、路由摘要卡（backend/routers/dialogue.py + LLM链路）

> 对话生成路由：`POST /api/dialogue/create`，走 LangChain 链路（与AI例句的aiohttp链路不同）。

### 基本信息
| 项 | 值 |
|---|---|
| 路由文件 | `backend/routers/dialogue.py`（prefix=`/api/dialogue`） |
| 唯一接口 | `POST /api/dialogue/create` |
| 调用链 | `dialogue.py` → `backend/llm/dialogue_chain.py` → `backend/llm/volc_llm.py`（LangChain ChatOpenAI） |
| 提示词体系 | `backend/llm/prompt_loader.py` → `AgentRuleLoader` 加载 `agent_rules/` 四件套 |
| 当前状态 | ⚠️ **前端未接入**，仅 curl/Swagger 可调 |

### 函数清单（含行号）

| 函数 | 行号 | 职责 |
|---|---|---|
| `DialogueRequest` | 10 | 请求模型：scene/topic/user_require |
| `create_dialogue(req, db)` | 22 | 查该场景/主题前20词 → `generate_english_dialogue()` → 返回 `{"dialogue": str}` |
| `generate_english_dialogue(scene, topic, word_list, user_require)` | dialogue_chain.py:11 | 组装 system+human 消息 → `llm.ainvoke(messages)` |
| `AgentRuleLoader.__init__` | prompt_loader.py:9 | 一次性加载 IDENTITY.md + AGENTS.md + format_spec.md + dialogue_task.tpl(Jinja2) |
| `build_system_prompt()` | prompt_loader.py:32 | system = 仅 IDENTITY.md |
| `build_user_prompt(...)` | prompt_loader.py:39 | user = 渲染 dialogue_task.tpl 模板 |
| `llm = build_llm()` | volc_llm.py:9-23 | `ChatOpenAI(model=Qwen3.8-Flash-Next, base=AMD_URL, ...)` |

### 两条LLM链路对比（易踩坑）

| 维度 | 路由链路（dialogue/create） | AI例句链路（examples/generate） |
|---|---|---|
| 提示词 | agent_rules 四件套（Jinja2模板渲染） | main.py 手工字符串拼接 |
| LLM客户端 | LangChain `ChatOpenAI` | 手写 aiohttp `VolcCodingResponsesClient` |
| 会话管理 | 无会话，每次独立 | SessionContext 内存池，用完 clear |
| 规则注入 | system=IDENTITY | system=IDENTITY+AGENTS 全文（仅首轮） |
| 前端接入 | ❌ 未接入 | ✅ 前端"新增AI例句"按钮 |

> ⚠️ 踩坑点：`prompt_loader.py` 已实现完整规则消息链，但 `dialogue_chain.py` 目前用简化 prompt（system 只含 IDENTITY）；如要启用完整规则链需改 `generate_english_dialogue`。

---

## 十四、完整调用时序图（一次AI例句生成）

```
浏览器：addAIExampleBtn(495) → loadModalScenes(251)/loadModalTopics(279)
  → GET /api/scenes、GET /api/scenes/{s}/topics        [get_scenes:108 / get_topics:120]
  → aiSubmitBtn(570) → POST /api/examples/generate     [generate_example:193]
      → SQLite 查8词
      → load_relevant_doc_content(47) 解析 场景常用单词.md
      → 拼 prompt
      → llm_client.invoke()  [llm_volc_responses/client.py]
          → aiohttp POST https://developer.amd.com.cn/radeon/api/v1/chat/completions
          → 返回 choices[0].message.content
      → 写入 example_paragraph 表
  → 200 返回 → 前端刷新 loadScenes + loadExamples(333)

```

# 项目调用流程全解析

  ## 一、整体架构(两层:前端SPA + 后端FastAPI)

  浏览器用户
     │
     ▼
  frontend/index.html ──────fetch(/api/*)──────▶ backend/main.py (FastAPI)
                                                       │
                            ┌──────────────────────────┼───────────────────────┐
                            ▼                          ▼                       ▼
                      SQLite (vocab.db)          llm_volc_responses        backend/llm/
                       (models.py)               /client.py                 (LangChain链路,当前未启用)
                            │                    (实际使用的LLM链路)              │
                            └──────────────────────┼───────────────────────────┘
                                                   ▼
                                      AMD ChatCompletions API (Qwen3.8)

  关键点:前端不是由 FastAPI 托管静态文件(NO_STATIC_MOUNT),需单独用静态服务器(如 python -m http.server)或别的服务托管 frontend/。

  ———

  ## 二、前端调用链(frontend/index.html)

  ### 1. 常量与入口

  - const API_BASE = "/api"(163行) — 所有请求的前缀
  - 页面底部 loadScenes()(最后一行) — 应用初始化时第一个调用的函数

  ### 2. 前端函数 → 后端API 映射表

   前端函数                  行号    HTTP调用                                    对应后端接口
  ━━━━━━━━━━━━━━━━━━━━━━━━  ━━━━━━  ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━  ━━━━━━━━━━━━━━━━━━━━━━
   loadScenes()              238     GET /api/scenes                             get_scenes (main.py)
  ────────────────────────  ──────  ──────────────────────────────────────────  ──────────────────────
   loadModalScenes()         251     GET /api/scenes                             get_scenes
  ────────────────────────  ──────  ──────────────────────────────────────────  ──────────────────────
   loadTopics(scene)         265     GET /api/scenes/{scene}/topics              get_topics
  ────────────────────────  ──────  ──────────────────────────────────────────  ──────────────────────
   loadModalTopics(scene)    279     GET /api/scenes/{scene}/topics              get_topics
  ────────────────────────  ──────  ──────────────────────────────────────────  ──────────────────────
   loadWords(reset)          295     GET /api/words?scene=&topic=&offset=        get_words
  ────────────────────────  ──────  ──────────────────────────────────────────  ──────────────────────
   loadExamples(reset)       333     GET /api/examples?scene=&topic=&offset=     get_examples
  ────────────────────────  ──────  ──────────────────────────────────────────  ──────────────────────
   loadContent(reset)        388     按类型转发到 loadWords / loadExamples       —
  ────────────────────────  ──────  ──────────────────────────────────────────  ──────────────────────
   submitBtn 点击回调        530     POST /api/words                             create_word
  ────────────────────────  ──────  ──────────────────────────────────────────  ──────────────────────
   aiSubmitBtn 点击回调      584     POST /api/examples/generate                 generate_example
  ────────────────────────  ──────  ──────────────────────────────────────────  ──────────────────────
   loadMoreBtn 点击回调      486     GET /api/words或/api/examples(offset+20)    同上

  ### 3. 前端事件驱动流程

  页面加载 → loadScenes() → 场景下拉框填充
  用户选场景 → sceneSelect change → loadTopics(scene) → 主题下拉框填充
  用户选主题 → topicSelect change → loadContent(true) → 按 currentType 调 loadWords / loadExamples
  点"加载更多" → currentOffset+=20 → loadContent(false)
  点"新增单词" → addWordBtn → loadModalScenes + loadModalTopics → 提交POST /api/words
  点"新增AI例句" → addAIExampleBtn → 同上弹窗 → 提交POST /api/examples/generate

  注意:前端有 typeSelect(单词/例句)切换、展开/收起例句等交互,但没有调用 /api/dialogue/create 对话接口——该接口目前只能通过 curl 或 Swagger 手动调用。

  ———

  ## 三、后端调用链(backend/main.py)

  ### 1. 启动加载流程

  uvicorn backend.main:app
     │
     ▼
  main.py 顶层:
     │  load_dotenv() → 读 .env 环境变量
     │  logger = setup_logger() (config.py) → 输出到控制台 + logs/app.log + logs/error.log
     │  llm_client = VolcCodingResponsesClient() (llm_volc_responses/client.py)
     │       └─ __init__ 时调用 _load_all_rules() → 读取 agent_rules/IDENTITY.md + AGENTS.md
     │  models.Base.metadata.create_all(engine) → 建表 (scene_word, example_paragraph)
     ▼
  app = FastAPI + CORS中间件 + log_requests中间件 + 挂载 dialogue.router

  ### 2. API 接口 → 函数定位

   接口                              函数                                     核心逻辑
  ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━  ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━  ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
   GET /api/scenes                   get_scenes                               db.query(distinct(SceneWord.scene)) 去重查场景
  ────────────────────────────────  ───────────────────────────────────────  ──────────────────────────────────────────────────────
   GET /api/scenes/{scene}/topics    get_topics                               按 scene 过滤去重查 topic
  ────────────────────────────────  ───────────────────────────────────────  ──────────────────────────────────────────────────────
   GET /api/words                    get_words                                按 scene+topic 分页查 SceneWord(offset/limit 默认20)
  ────────────────────────────────  ───────────────────────────────────────  ──────────────────────────────────────────────────────
   POST /api/words                   create_word                              SceneWordCreate → 写入SQLite → commit
  ────────────────────────────────  ───────────────────────────────────────  ──────────────────────────────────────────────────────
   GET /api/examples                 get_examples                             按 scene+topic 分页查 ExampleParagraph
  ────────────────────────────────  ───────────────────────────────────────  ──────────────────────────────────────────────────────
   POST /api/examples/generate       generate_example                         AI生成核心(见下)
  ────────────────────────────────  ───────────────────────────────────────  ──────────────────────────────────────────────────────
   POST /api/dialogue/create         create_dialogue (routers/dialogue.py)    另一条对话生成链(见下)

  ### 3. AI例句生成核心链路 generate_example

  POST /api/examples/generate
     │
     ▼ generate_example(req, db)  [main.py]
     │  ① 查数据库取8个单词 word_list
     │  ② load_relevant_doc_content(scene, topic)  [main.py]
     │       └─ 解析 场景常用单词.md:按场景标题切分 → 按"## 细分主题"切分 → 取前1500字符
     │  ③ 手工拼 prompt(user_query) — 含TENSES/GERUND_CATS/PATTERN_CATS常量 + doc_content
     │  ④ session_id = f"example-{random.randint(1000,9999)}"
     │  ⑤ await llm_client.invoke(session_id, user_query)  ★实际LLM调用
     │  ⑥ await llm_client.clear_session(session_id)  ← 用完即弃,每次新session
     │  ⑦ 结果存 ExampleParagraph 表并返回
     ▼
  llm_client.invoke()  [llm_volc_responses/client.py]
     │  get_or_create_session → SessionContext(内存缓存)
     │  build_request_messages:
     │      首轮: system = base_rule_text(IDENTITY+AGENTS全文) + 历史 + 当前user
     │      后续: 仅历史 + user(load_rule=TRUE后不再重复注入长规则)
     │  构造 payload {model, messages, reasoning_effort, temperature, max_tokens}
     │  aiohttp POST {base_url}/chat/completions  (AMD_API_URL https://developer.amd.com.cn/radeon/api/v1)
     │  解析 resp_json["choices"][0]["message"]["content"]
     │  追加 user/assistant 到 session.history;置 loaded_base_rules=True
     └─ 返回 output_text

  ### 4. 对话生成链路 create_dialogue(当前未接入前端)

  POST /api/dialogue/create  →  routers/dialogue.py
     │  create_dialogue: 查最多20个词 → word_list
     ▼
  generate_english_dialogue(scene, topic, word_list, user_require)  [backend/llm/dialogue_chain.py]
     │  rule_loader = AgentRuleLoader()  [backend/llm/prompt_loader.py]
     │       └─ __init__: 一次性读取 IDENTITY.md + AGENTS.md + format_spec.md + dialogue_task.tpl(Jinja2模板)
     │  system_prompt = build_system_prompt()   → 只含IDENTITY
     │  user_prompt   = build_user_prompt(...)  → 渲染 dialogue_task.tpl 模板
     ▼
  llm.ainvoke(messages)  [backend/llm/volc_llm.py]
     │  llm = ChatOpenAI(model=MODEL_NAME, openai_api_base=AMD_BASE_URL, ...)
     │       — LangChain的ChatOpenAI封装,同一AMD端点
     └─ 返回 response.content

  ———

  ## 四、两条LLM链路对比(重要)

   维度         链路A:AI例句(实际在用)                       链路B:对话生成(未接前端)
  ━━━━━━━━━━━  ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━  ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
   入口         POST /api/examples/generate                  POST /api/dialogue/create
  ───────────  ───────────────────────────────────────────  ────────────────────────────────────────────────────────────────────
   函数         main.generate_example                        routers/dialogue.create_dialogue
  ───────────  ───────────────────────────────────────────  ────────────────────────────────────────────────────────────────────
   提示词       main.py 手工字符串拼接                       agent_rules/ 四件套(IDENTITY+AGENTS+format_spec+dialogue_task.tpl)
  ───────────  ───────────────────────────────────────────  ────────────────────────────────────────────────────────────────────
   LLM客户端    llm_volc_responses/client.py(手写aiohttp)    backend/llm/volc_llm.py(LangChain ChatOpenAI)
  ───────────  ───────────────────────────────────────────  ────────────────────────────────────────────────────────────────────
   规则注入     system首轮注入IDENTITY+AGENTS                system注入IDENTITY,user渲染模板
  ───────────  ───────────────────────────────────────────  ────────────────────────────────────────────────────────────────────
   会话管理     SessionContext 内存池,生成后clear            无会话概念,每次独立调用
  ───────────  ───────────────────────────────────────────  ────────────────────────────────────────────────────────────────────
   依赖         纯aiohttp                                    依赖langchain_openai

  ———

  ## 五、数据流(数据库)

  SQLite vocab.db
  ├── scene_word 表: scene / topic / word / pos / explain / collocation / create_time
  │      ← 读: get_scenes, get_topics, get_words, generate_example(取8词), create_dialogue(取20词)
  │      ← 写: create_word (POST /api/words)
  └── example_paragraph 表: scene / topic / example / create_date
         ← 读: get_examples
         ← 写: generate_example (AI生成结果落库)

  ———

  ## 六、完整时序图(以"新增AI例句"为例)

  用户点"新增AI例句" → addAIExampleBtn回调
    → loadModalScenes() → GET /api/scenes → get_scenes → SQLite distinct(scene)
    → 选场景 → loadModalTopics() → GET /api/scenes/{s}/topics → get_topics → SQLite
    → 点提交 → aiSubmitBtn回调
        → POST /api/examples/generate {scene, topic}
        → generate_example
            → SQLite查8词
            → 解析 场景常用单词.md
            → 拼prompt
            → llm_client.invoke → aiohttp → AMD ChatCompletions API → 返回文本
            → 写入 example_paragraph 表
        → 响应200 → 前端 loadScenes() + loadExamples(true) 刷新列表

  ———

  ## 七、关键结论

  1. 主调用链:前端 fetch(/api/*) → FastAPI 路由函数 → SQLite 查询/写库 → llm_volc_responses/client.py → AMD ChatCompletions API。
  2. 实际启用的 LLM 链路是 llm_volc_responses/client.py(手写 aiohttp 客户端),而 backend/llm/ 下的 LangChain 链路(dialogue_chain.py → volc_llm.py)虽已实
     现并通过 /api/dialogue/create 暴露,但前端没有调用它。

  3. 前端未使用对话接口:/api/dialogue/create 只能通过 curl/docs 手动调用,前端页面只有单词/例句/AI例句功能。
  4. 静态托管缺失:前端 index.html 未被 FastAPI mount,需要独立静态服务器,否则 API_BASE="/api" 需要同源代理(如 nginx 将 /api 反代到 localhost:8000)。


---

## 十五、AI例句异步任务化改造记录（2026-09-14）

### 问题根因
- 症状：`POST /api/examples/generate` 每次都是 `Status: 500 - Time: 120xxx ms`（误差极小，稳定在 120s 附近）
- 根因链：
  1. `llm_volc_responses/config.py` `TIMEOUT = 150.0` → `client.py:37` `aiohttp.ClientTimeout(total=150)`
  2. 完整对话生成（8-12轮+三标注+复盘清单，system注入IDENTITY+AGENTS全文）耗时 **>150s**（实测一句 "Say hi" 就要 8.4s，吞吐极低）
  3. aiohttp 掐断 → 异常 `str()` 为空 → 日志 `Error generating AI example:` 后无内容
  4. HTTP 请求被同步阻塞 120s，前端 fetch 干等 → 表现"总是超时"

### 改造方案（异步任务化 + 超时提升）
| 文件 | 改动 |
|---|---|
| `backend/main.py` | `generate_example` 改为**提交任务立即返回 task_id**；新增 `_run_example_task()` 后台协程（LLM生成+落库）、`_build_example_prompt()`、`_fetch_example_words()`（独立Session）、`_example_tasks` 内存任务表、`GET /api/examples/tasks/{task_id}` 轮询接口；`GenerateExampleRequest` 增加 `user_require` 字段；import 补 `SessionLocal` |
| `backend/schemas.py` | 新增 `ExampleTaskResponse` 模型（task_id/status/scene/topic/result/error） |
| `llm_volc_responses/config.py` | `TIMEOUT = 150.0` → `600.0`（后台任务最长10分钟） |
| `backend/config.py` | `TIMEOUT` 同步改为 `600.0`（LangChain链路一致性） |
| `frontend/index.html` | `aiSubmitBtn` 改为：提交→关弹窗→每5秒轮询任务→完成自动刷新列表；新增 `aiUserRequire` 输入框 |

### 验证结果（2026-09-14 09:35 实测）
- 提交接口毫秒级返回 `{"task_id": "1789349484820-4231", "status": "pending"}`
- 轮询接口 1.88ms 返回状态；任务约3分钟完成
- 生成内容落库 ID=35：10轮对话、8时态全覆盖✓、7类动名词≥5✓、10类句型≥8✓
- 前端无需再等长HTTP连接，无超时窗口

### 注意事项
- ⚠️ `_example_tasks` 是**内存字典**：进程重启后任务丢失；分布式部署需替换 Redis
- ⚠️ 若后台任务失败，`error` 字段可能为空字符串（LLM异常 str() 为空），此时看 `logs/error.log`
- ⚠️ 轮询上限20分钟（240次×5s），超过仍超时提示
- ⚠️ 旧进程（PID 3323122）已 kill，现 8001 端口由新代码进程运行（9-14 09:19 启动）

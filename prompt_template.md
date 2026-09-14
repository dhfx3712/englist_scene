# 修改 englist_scene 前后端的 Prompt 模板（低 token 精准修改）

用途：用【摘要卡】替代整文件投喂，把你的模糊需求转成一份"只输出 unified diff"的修改 prompt。
配套三张卡：前端摘要卡.md / 后端摘要卡.md / 路由摘要卡.md（每次只带相关的一张或几张）。

## 使用方式
你（用户）每次提供三段：
  1. 【摘要卡】粘贴对应的一张/几张卡（前端 / 后端 / 路由）
  2. 【模糊需求】一段自然语言（可含糊，如"把 AI 例句生成结果做成可折叠卡片"）
  3. 【输出格式】默认：只输出 unified diff
我把它们套进下方模板，产出一份"执行型 prompt"。你拿这份 prompt 去落地，或交给执行型 AI 落地，
它**只吐 unified diff**，你按 diff 自己改，不消耗冗长上下文。

---

## 元 Prompt 模板（复制下面整段，替换三处占位即可）

你是一个只做精确代码修改的助手。基于下列信息生成最小改动方案。

【摘要卡】
<在此粘贴 前端摘要卡.md / 后端摘要卡.md / 路由摘要卡.md 中相关的那张或几张>

【模糊需求】
<在此粘贴你的模糊描述，例如：把前端 AI 例句生成结果做成可折叠卡片，并默认收起>

【输出格式】
只输出 unified diff，不输出解释、不输出完整文件、不输出 markdown 代码围栏包裹。
约束：
- 先依据摘要卡的"函数地图 / 常见修改点"定位到具体文件路径、函数名、相近逻辑；
- 输出标准 git unified diff：以 `--- a/<path>` 与 `+++ b/<path>` 开头，含 `@@` 上下文行；
- 只改与需求相关的行，保持现有 id / 函数名 / 接口契约兼容；
- 不引入新依赖、不改无关代码、不重构；
- 若模糊需求存在多种实现，给出可选 diff 分支（仍均为 unified diff 形态）。

---

## 一次完整示范（验证模板可用）

输入：
【摘要卡】= 路由摘要卡.md（节选生成相关部分）+ 前端摘要卡.md（AI 例句部分）
【模糊需求】= "前端现在连 8000 但服务跑在 8001，帮我把默认端口连对；另外 AI 例句生成后做成可折叠卡片"
【输出格式】= 只输出 unified diff

→ 套模板后产出的执行 prompt（节选关键定位）：
   依据前端摘要卡：API_BASE = "/api"（相对路径，无硬编码端口），端口问题实由部署/代理决定，
   不在 index.html 内；因此端口项无需改前端，仅需确认 nginx 同源代理 8001。
   依据前端摘要卡"常见修改点→展示/样式"：折叠卡片改 CSS(.example-content/.expanded) 与
   loadExamples 内联展开/收起按钮逻辑。
   输出 unified diff 命中文件：frontend/index.html（仅 loadExamples 渲染块 + 一段 CSS）。

→ 该 prompt 指导执行 AI 只输出类似下面的 diff（此处仅示意形态，非真实行号）：

--- a/frontend/index.html
+++ b/frontend/index.html
@@
-  .example-content { max-height: 1000px; overflow: hidden; }
+  .example-content { max-height: 0; overflow: hidden; transition: max-height .2s; }
+  .example-card.expanded .example-content { max-height: 4000px; }
@@
-  card.innerHTML = `<div class="example-content">${esc(example.example)}</div>`;
-  list.appendChild(card);
+  const card = document.createElement('div');
+  card.className = 'example-card';
+  card.innerHTML = `<div class="example-content">${esc(example.example)}</div>`;
+  const btn = document.createElement('button');
+  btn.className = 'expand-btn'; btn.textContent = '展开';
+  btn.onclick = () => { card.classList.toggle('expanded'); btn.textContent = card.classList.contains('expanded') ? '收起' : '展开'; };
+  card.appendChild(btn);
+  list.appendChild(card);

（真实使用时，执行 prompt 会按摘要卡定位的真实函数名与文件，产出可直接 patch 的 diff；
 端口问题在模板阶段即被判定为"部署项，非代码项"，从而避免无效改动与多余 token。）

---

## 省 token 要点（为什么有效）
- 摘要卡把"整文件读入"降为"几百字定位"，AI 无需反复读源码即可锁定函数；
- 模板强制"只输出 unified diff"，杜绝 AI 复述整段代码；
- 模糊需求经摘要卡对照后，能提前识别" deployment 项 vs code 项"，减少返工。

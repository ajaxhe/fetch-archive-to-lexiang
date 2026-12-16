---
name: fetch-archive-to-lexiang
version: "4.7.1"
author: ajaxhe
license: MIT
category: research
description: Import WeChat Official Account articles through Lexiang's native MCP interface; discover and fetch other articles, videos, podcasts, and PDFs into standardized source packages, then orchestrate deduplicated archival. 微信公众号文章使用乐享 MCP 原生导入；其他来源经侦察、抓取和标准工作包编排归档。
tags: fetch, archive, wechat, youtube, podcast, pdf, transcribe, lexiang, paywall, substack, medium, arxiv
disable-model-invocation: false
requires:
  skills:
    - name: trans-doc-to-md
      version: ">=3.0.0,<4.0.0"
    - name: upload-markdown-to-lexiang
      version: ">=1.1.0,<2.0.0"
  binaries:
    - python3
    - yt-dlp
  python:
    - playwright
    - pymupdf
    - openai-whisper
    - funasr>=1.3.2
---

# 抓取来源并编排乐享归档

本 Skill 只负责：

1. 来源侦察和抓取方式选择。
2. 网页抓取、视频/播客下载与转录。
3. 生成统一工作包。
4. 乐享目录、去重和视频/音频 VOD 编排。

本 Skill 不负责：

- 非中文 Markdown 的清洗、翻译和完整性验证：统一委托
  `trans-doc-to-md` 的 **Prepared Markdown Package** 模式。
- 任何 Markdown 页面写入：统一委托 `upload-markdown-to-lexiang`。
- 在上传后用 MCP 二次渲染正常富元素：uploader 直接渲染
  `trans-doc-to-md` 标注。

## 强制边界

1. `source.md` 是不可变原文；若同目录已有不同内容，必须换工作目录，禁止覆盖。
2. 禁止摘要替代原文，禁止丢失图片、Show Notes 或转录内容。
3. 最终 Markdown 文件名必须是原文标题；文件名非法字符可安全替换，但 `meta.json`
   中的 `title` 和 `source_title` 必须保留原始标题。
4. 中文来源可由编排流程把 `source.md` 复制为 `<原文标题>.md`；抓取脚本不自行决定。
5. 非中文来源必须先交给 `trans-doc-to-md`，不得在本 Skill 或当前 Agent
   内实现翻译。
6. Markdown 页面只用 uploader 写入，不得恢复任何旧导入、文件上传或本地上传器副本。
7. 视频和音频继续使用 `scripts/upload_video_via_openapi.py` 的 VOD 路径。
8. 上传后少量人工增量修复仅是异常维护路径；每次修复必须同步本地最终 Markdown。
9. `mp.weixin.qq.com` 文章是强制例外：只调用乐享 MCP
   `file_create_hyperlink` 原生导入，禁止浏览器/WebFetch/脚本抓取，禁止生成工作包，
   禁止调用 Markdown uploader；接口失败时报告错误并停止，不得静默回退抓取。
10. 非微信网页抓取的浏览器顺序固定（2026-12-16 起）：**先尝试当前 agent 的内置浏览器
    操作**取回渲染后的 HTML 并走 `--from-html` 快照模式；内置浏览器不可用、取不到 HTML
    或快照模式失败（退出码 2）才回退 playwright + CDP。不得跳过内置浏览器直接上 CDP。

## 统一工作包

```text
<work-dir>/
├── source.md               # 不可变原文
├── images/                 # 可选，引用路径保持相对
├── meta.json
└── <原文标题>.md           # 编排完成后的最终 Markdown
```

`meta.json` 标准字段：

```json
{
  "title": "归档标题",
  "display_title": "原文标题 / 中文标题",
  "source_url": "https://...",
  "source_title": "原文标题",
  "source_type": "article|youtube|podcast|pdf",
  "language": "zh|en|...",
  "parent_id": "可选的目标目录 ID"
}
```

允许保留作者、日期、时长、媒体文件等扩展字段。

## Step 0：预检与来源侦察

1. 阅读 `references/lessons-learned.md` 中全部 P0 教训。
2. **先按 URL 路由**：host 为 `mp.weixin.qq.com` 时直接进入 Step 1 的
   “微信公众号强制分支”；不得打开页面侦察正文或进入任何抓取逻辑。
3. 非微信来源才侦察标题、作者、日期、语言、长度、图片数、媒体时长、付费墙和登录墙。
4. 非微信网页有图片必须用抓取脚本下载，不能只依赖 WebFetch。
5. **浏览器优先级（2026-12-16 起，L075）**：默认先尝试**当前 agent 内置的浏览器操作**
   打开原文并取渲染后的 HTML，写入 `<work-dir>/_agent_snapshot.html`，交给
   `scripts/fetch_article.py fetch "<URL>" --output-dir <DIR> --from-html <快照文件>`
   （见 Step 1「网页抓取：内置浏览器优先」）。只有当内置浏览器不存在、只能拿到截图/纯文本
   拿不到 HTML、页面打不开，或快照模式退出码为 2（失败可回退）时，才回退到
   playwright + CDP 脚本路径（`fetch` 不带 `--from-html`）。回退细节（原默认路径，保留）：
   先检查已配置端口（默认 9222，实际端口记录在 `~/.fetch_article/cdp_port`）和有效
   page target，复用已有浏览器上下文与登录态，并在其中新开任务标签页；端口未启动时
   主动启动 CDP Chrome。CDP 连接失败必须退出，禁止静默回退到无登录态的 Testing Chrome。
   只有用户明确要求隔离浏览器时才使用 `--no-cdp`。
   本机实战补充（L051，修正 L050）：真 Chrome **可以**提供 CDP 端口，此前失败的真因是嵌套沙箱下 GPU
   进程起不来导致 Chrome 自杀（日志 `GPU process isn't usable. Goodbye.`）。需要登录态的付费来源
   （如 Lenny's 付费长文）必须走真 Chrome，做法是：①把日常 Chrome 的 `Local State` +
   `Default/{Cookies,Preferences,Login Data,Web Data,Secure Preferences,Local Storage,Session Storage,IndexedDB}`
   复制到独立目录当 profile，以继承登录态；②启动参数必须含 `--no-sandbox --in-process-gpu --disable-extensions`
   （配 `--headless=new --disable-gpu`）；③跑 `fetch_article.py` 必须关闭沙箱（默认沙箱下 Python 连不上
   127.0.0.1:9222，会误报「端口未就绪」，且 `mkdir(exist_ok=True)` 对已存在目录会抛 EEXIST，重跑前先清 work-dir）；
   ④收尾清理该临时 profile（约 700MB）。
   L050 的 Chrome for Testing 兜底**仅保留给无需登录态的来源**，且必须在交付说明里标注该偏差。
   中国网络环境下抓取需前置本地代理（实测可用 `http://127.0.0.1:1087`），
   并设 `NO_PROXY=127.0.0.1,localhost` 避免 CDP 探测被代理。
   启动 CDP 与执行抓取要写成同一条命令，跨 Bash 调用后台进程会被回收。
6. 非微信来源确定新的独立工作目录，避免覆盖已有 `source.md`。
7. Python 环境：执行抓取脚本用本机带 playwright 的解释器（如 `/opt/homebrew/bin/python3`）；
   WorkBuddy 默认 `python3` 可能是内置运行时、没有 playwright。

### 付费墙：停等登录（L056）

侦察或抓取一旦确认是付费墙、登录墙或截断预览，立刻停住。判定包括：正文出现「剩余 N%，继续学习」、`登录后继续学习`、得到 `packetInfo.has_authority === false`，或脚本退出码对应 `PAYWALL_LOGIN_REQUIRED`。

停住之后只做这三件事：

1. 把登录页留在**当前 CDP Chrome** 里（沿用已有 9222 窗口，不要新开 Testing Chrome）。
2. 告诉用户：这是付费墙，请在这个窗口登录，登录完成后再说继续。
3. 结束本轮，等用户明确说已经登录。

停住期间禁止：

- 把预览、试读或「剩余 N%」归档成全文
- 解密或注入 Cookie、复制浏览器 profile、改抓课程页 / 试读页 / 其他 URL
- 在用户确认登录之前反复调用 `fetch_article.py`

用户确认登录后，只再抓一次。若脚本仍报 `PAYWALL_LOGIN_REQUIRED`，再次停住并说明墙还在，不要换一套办法继续试。

平台细节见 `references/platform-specific.md`。

## Step 1：抓取并生成工作包

| 来源 | 处理方式 |
|---|---|
| 微信公众号 (`mp.weixin.qq.com`) | 强制调用乐享 MCP `file_create_hyperlink`；不抓取、不建工作包、不上传 Markdown |
| 免费/付费网页（默认首选） | 当前 agent 内置浏览器取渲染后 HTML → `scripts/fetch_article.py fetch "<URL>" --output-dir <DIR> --from-html <快照.html>`（不连 CDP） |
| 网页（回退路径） | 内置浏览器不可用 / 拿不到 HTML / 快照模式 exit 2 → `scripts/fetch_article.py fetch "<URL>" --output-dir <DIR>`（playwright + CDP） |
| X.com 长文（Article） | `scripts/x_article_fetch.py "<URL>" --output-dir <DIR> --cdp-port <端口>`（见 `references/platform-specific.md`） |
| YouTube | `scripts/yt_download_transcribe.py "<URL>" --output-dir <DIR>` |
| 播客 | `scripts/podcast_to_lexiang.py "<URL>" --output-dir <DIR>` |
| PDF / 乐享 PDF | 准备 PDF/解析原文后交给 `trans-doc-to-md` |

### 微信公众号强制分支

1. 按 Step 3 的目标规则获取知识库根目录，查询并复用当天 `YYYY-MM-DD` folder。
2. 在当天目录内按来源 URL 和规范化标题去重；同一 URL 已存在时复用现有条目，
   不重复导入。
3. 调用乐享 MCP `file_create_hyperlink`：

```text
url = "https://mp.weixin.qq.com/s/..."
parent_entry_id = "<当天目录 entry_id>"
name = "<可选；已可靠获知标题时才传，禁止为取标题而抓取正文>"
```

4. 必须验证调用成功且返回 `entry.id`；可见响应字段允许时，同时确认
   `entry_type == "flink"`、`extension == "wechat"`。
5. 该分支到此结束，直接执行 Step 4 的微信自检。**跳过工作包生成、Step 2 内容加工、
   uploader 和 block 二次写入。** 接口不可用、返回失败或验证不通过时，报告错误并停止；
   不得调用 `fetch_article.py`、WebFetch、Playwright/CDP 或通用网页导入作为降级。

### 网页抓取：内置浏览器优先（默认首选，2026-12-16 起，L075）

大多数 agent（WorkBuddy、Codex、Claude Code 等）已内置浏览器操作能力。网页抓取的默认
第一步是先用自己的浏览器工具打开原文；只有它不行时才动用 playwright + CDP。

1. **打开页面**：用当前 agent 自带的浏览器工具导航到原文（WorkBuddy：内置浏览器 /
   `workbuddy-browser-use`，或 `agent-browser` CLI 的 `open/snapshot/eval`；其他 agent 用
   各自的浏览器工具；没有内置浏览器能力 → 直接跳到第 6 步回退）。
2. **等人和内容都齐**：等渲染完成；**滚到页底触发懒加载**再滚回顶部（不滚动会缺懒加载
   图片/正文）；关掉挡住正文的 cookie/订阅弹窗；如页面是「展开全文 / 显示更多」这类折叠
   内容，先点开。若页面显示付费墙或登录墙，不要再取 HTML，按「付费墙：停等登录」处理
   （用户确认登录后走 CDP 模式再抓）。
3. **取渲染后的 HTML**：对页面求值取 `document.documentElement.outerHTML`（前面补
   `<!DOCTYPE html>`），或仅取正文容器 `outerHTML`（脚本会补 `<html><body>` 外壳）。
   写入 `<work-dir>/_agent_snapshot.html`（UTF-8）。**只拿得到截图、可访问性快照或
   `innerText` 纯文本时不算取到 HTML**：不要手工拼 Markdown，直接进第 6 步回退。
   WorkBuddy 内置 `agent-browser` CLI 一行取法（已实测）：`agent-browser open "<URL>"` →
   `agent-browser wait --load load` → eval 滚到底再滚回顶部 →
   `agent-browser eval "JSON.stringify('<!DOCTYPE html>'+document.documentElement.outerHTML)"`
   （输出是 JSON 字符串，用 `json.loads` 解码写文件）→ `agent-browser close`。
4. **运行快照模式**（脚本以真实 URL 为 base 回放快照，屏蔽页面脚本/XHR，图片与样式仍联网
   下载；提取、图片下载、Markdown 转换、校验与 CDP 路径完全相同）：

```bash
python3 scripts/fetch_article.py fetch "<URL>" \
  --output-dir "<work-dir>" \
  --from-html "<work-dir>/_agent_snapshot.html"
```

5. **按退出码分流**：
   - `0` 成功：工作包已生成，`meta.json.fetch_mode == "agent_browser_html"`、
     `verification.snapshot_html_sha256` 记录快照指纹；按正常流程进入 Step 2。
   - `2` 快照模式失败（`SNAPSHOT_MISSING/EMPTY`、提取过短、`SNAPSHOT_IMAGE_DOWNLOAD_FAILED`
     等）：脚本已自动清理 staging，`<work-dir>` 里不会留半成品 → 执行第 6 步回退。
   - `3` `PAYWALL_LOGIN_REQUIRED`：按「付费墙：停等登录」处理，不要重试快照模式。
   - `4` 微信公众号：不应进入本路径，改用 Step 1 微信强制分支。
   - `5` 目标目录已有内容不同的 `source.md`：换新的工作目录，不要回退覆盖。
6. **回退 playwright + CDP**（同一条命令）：

```bash
python3 scripts/fetch_article.py fetch "<URL>" --output-dir "<work-dir>"
```

   默认即 `--cdp`（复用真实 Chrome 登录态，细节见 Step 0 第 5 条）；只有用户明确要求
   隔离浏览器才加 `--no-cdp`。回退时在交付说明里写一句原因（例如「内置浏览器无法导出
   HTML」/「快照模式图片需登录态，已回退 CDP」）。

**边界**：快照模式没有浏览器登录态，需要登录才能下载的图片会触发
`SNAPSHOT_IMAGE_DOWNLOAD_FAILED` 并应回退 CDP；内嵌 iframe 正文或需点击展开的内容，要在
第 2 步交互后再取 HTML；每篇网页都应先试内置浏览器，但**微信公众号、YouTube、播客、
X.com 长文**仍按各自既有分支，不套用本流程。若内置浏览器能打开但反复取不到完整正文
（如反爬挑战页、Cloudflare 验证），直接说明并回退 CDP，不要反复刷新耗时间。

三个抓取/转录脚本均以 `source.md` + `meta.json` 为标准输出。YouTube 和播客同时保留
下载媒体、ASR 中间产物；它们不翻译、不上传 Markdown。

网页抓取使用快速保真模式：Substack 以 `domcontentloaded` + 正文条件等待替代固定
等待，图片并行下载，调试截图默认关闭（排障时显式加 `--debug-screenshot`）。
`meta.json.verification` 必须满足 `ok=true`、图片引用/本地文件对账一致且
`platform_noise_hits=[]`；Agent 优先读取该紧凑报告，校验通过时不要为重复确认而读取整篇
`source.md`，以减少 Token 消耗。

## Step 2：内容加工

微信公众号强制分支跳过本步骤。

读取 `meta.json.language`：

- 中文：验证 `source.md` 完整后，由编排流程复制为 `<原文标题>.md`。
- 非中文或语言不确定：调用 `trans-doc-to-md` 的
  **Prepared Markdown Package** 模式，输入整个工作包。该 Skill 负责清洗、双语翻译、
  图片/富元素保真和完整性验证，并输出 `<原文标题>.md`。

不得修改 `source.md`。最终 Markdown 必须继续使用相对图片路径。

## Step 3：乐享目录、去重与上传

目标优先级：用户指定 > 工作区规则 > 本 Skill 的 gitignored `config.json` > 初始化。

微信公众号只执行本步骤的目录定位与导入前去重，随后使用 Step 1 的
`file_create_hyperlink`；不得进入下方 Markdown uploader 流程。

1. 获取目标知识库 `root_entry_id`。
2. 查询并复用当天 `YYYY-MM-DD` folder；不存在才用 OpenAPI 创建。
   **创建后必须立刻置顶**：OpenAPI `POST ?before=` 不会改 folder 顺序。
   用与 uploader `--pin` 相同的 MCP `entry_move_entry`：

```bash
python3 scripts/pin_lexiang_entry.py \
  --entry-id "<新建日期目录ID>" \
  --parent-id "<知识库 root_entry_id>" \
  --json
```

   自检：父目录子条目第一项必须是当天 folder。复用已有日期目录时不必再移。

   **本机已核实的目标目录事实（2026-09-21 实测，省去重复侦察）**：
   - 归档落在 space `b6013f6492894a29abbd89d5f2e636c6`（即 config.json 的「个人知识库」）；
     日期目录的父节点是该知识库 root `a97cd58ddbae4013b7e1025c0be991cc`（名为 `#ROOT#`）。
     日期目录直接挂在 root 下，中间没有 vault 层。
   - ⚠️ MCP `whoami` 返回的 `personal_space`（`50f32b33…`「凡哥的个人知识库」）**不是**归档目标，
     两个知识库不同；不要用 whoami 的 space 建日期目录。
   - MCP `entry_create_entry(entry_type="folder", parent_entry_id=<root>)` **不带 `after` 并不会置顶**，
     新 folder 的 `sort_id` 会落在末尾。必须随后补一次
     `entry_move_entry(entry_id=<新目录>, parent_id=<root>, before=<当前首位兄弟>)`。
     排序规则：子条目按 `sort_id` **升序**展示，置顶 = 取到比原首位更小的 `sort_id`。
   - 本机 deferred 工具索引**不直接暴露** `entry_*` / `file_*` 等乐享业务工具，
     需经 `mcp__lexiang__call_tool(tool_name="...", arguments={...})` 调用；
     参数不确定时先用 `mcp__lexiang__get_tool_schema`（比 `ToolSearch` 精确查名更可靠）。
3. 视频/播客在日期目录下查询并复用 `<原文标题>` 文件夹。
4. 在目标目录内按规范化标题、来源 URL 和条目类型去重；确认是同一来源后才覆盖。
5. 上传前记录目标目录子条目快照；本次任务只允许新增或更新“最终 Markdown 页面 +
   VOD 媒体”各一条。诊断上传必须使用 `--dry-run`，禁止创建 `upload test`、`v2`、
   `中英对照`等试验条目。
6. 调用 uploader：

```bash
python3 "<uploader-root>/scripts/lexiang_upload.py" upload \
  "<work-dir>/<原文标题>.md" \
  --parent-id "<目标目录ID>" \
  --name "<meta.display_title；中文来源回退 meta.title>" \
  --pin \
  --json
```

uploader 版本必须满足 `>=1.1.0,<2.0.0`。它直接渲染
`trans-doc-to-md` 的 callout、表格和图片标注，并完成线上对账。

非中文来源发布时禁止追加“中英对照”“双语版”等机械后缀。页面名称必须直接使用
`trans-doc-to-md` 生成的 `meta.json.display_title`，格式为
`Original Title / 中文标题`；最终 Markdown 不得保留与页面名称重复的文档级 H1。

视频/音频在 Markdown 上传成功后独立归档：

```bash
python3 scripts/upload_video_via_openapi.py "<媒体文件>" \
  --space-id "<SPACE_ID>" \
  --parent-entry-id "<标题目录ID>" \
  --media-type video
```

音频使用 `--media-type audio`。不得用普通文件上传替代 VOD。

访谈类 YouTube 和播客默认启用说话人分离。YouTube 使用 Whisper 保留文本质量，
同时用 SenseVoiceSmall + CAM++ 提供说话人时间区间，再按时间重叠映射并合并：

- 说话人切换是首要段落边界；同一人跨不超过 15 秒的停顿继续合并。
- 开场白按最多 1400 字符或 180 秒形成少数大段；对话段最多 1800 字符或 360 秒。
- 有姓名显示姓名；缺少姓名也必须显示“主持人”/“嘉宾”。
- 多位嘉宾不能仅因都属于 `guest` 就合并；合并必须同时保持同一 `spk`。
- 只有非访谈内容或用户明确接受无角色文字稿时才使用 `--no-speakers`。

## Step 4：交付自检

```text
□ source.md 未被修改，且不是摘要
□ meta.json 标准字段完整，原文标题与来源 URL 可追溯
□ meta.json.verification.ok == true；优先依据紧凑报告完成抓取自检，避免重复通读全文
□ 作者与发布日期来自 canonical meta/time/JSON-LD，并在最终文档顶部只展示一次
□ images/ 中引用文件完整，图文顺序保留
□ 订阅引导、相关推荐、newsletter disclaimer、页脚图片等平台噪音已在抓取转 MD 时过滤
□ 非中文包已通过 trans-doc-to-md 完整性验证
□ 最终文件名为原文标题
□ 非中文页面名为“原文标题 / 中文标题”，没有“中英对照”等机械后缀
□ 最终 Markdown 与线上正文均不含和页面名称重复的首个文档级 H1
□ uploader verified == true，local_images == remote_images
□ 富元素由 uploader 直接渲染，无常规 MCP 二次渲染
□ 文档目录、去重结果和 VOD 媒体目录正确
□ 人工增量修复已同步本地最终 Markdown
□ 网页抓取已先尝试 agent 内置浏览器 HTML 快照（--from-html）；meta.json.fetch_mode 记录了实际模式（agent_browser_html / cdp / playwright），回退 CDP 时已在交付说明写明原因
□ 快照模式：取的是渲染后的完整 HTML（不是截图/纯文本），懒加载内容已滚动加载；若为回退 CDP：复用了 CDP 上下文，未启动 Google Chrome for Testing（仅当来源无需登录态、且真 Chrome 的 CDP 端口在本机无法拉起时才可兜底，且必须在交付说明中标注该偏差，见 L050）
□ 网页快照文件 _agent_snapshot.html 不进入最终交付（工作包只保留 source.md / images/ / meta.json / 最终 Markdown；快照可留作排障或删除），未手工用内置浏览器拼接 Markdown
□ 付费墙或登录墙：发现后已停住，未把预览当全文，未注入 Cookie、未改抓其他 URL、未在用户确认登录前重试；确认后只抓了一次。得到来源须 `has_authority=true`，且正文不再含「剩余 N%，继续学习」（见 L056）
□ 播客：同说话人连续发言与短暂停顿已合并为大段；开场白只有少数大段
□ 播客：每段明确标注“主持人/嘉宾”（有姓名则用姓名）；开场白未与第一问粘连
□ 访谈视频：CAM++ 说话人区间已映射到 Whisper 文本；连续同一 spk 已合并；访谈说话人数不少于 2。SenseVoice 链路不加载 ct-punc；长访谈已传 preset_spk_num
□ 访谈视频：主持人/嘉宾标签完整；多位嘉宾没有因同属 guest 被误合并
□ 新建页面上传失败时已自动回滚，不在日期目录或知识库留下临时空页面
□ 上传后目标目录与上传前快照对账，仅保留最终页面和 VOD；无 test/v2/空白/重复条目
□ 微信公众号：只调用 file_create_hyperlink，未启动浏览器/WebFetch/抓取脚本
□ 微信公众号：未生成工作包、未调用 trans-doc-to-md 或 Markdown uploader
□ 微信公众号：返回 entry.id；可见字段允许时 entry_type=flink、extension=wechat
□ 微信公众号：当天目录内来源 URL 唯一；失败时已停止且未回退抓取
□ Substack：正文提取、图片枚举和 Markdown 转换都锁定 `.available-content`，未因 `article`/`main` 更长而混入评论、Recent Episodes 或页脚
□ Substack：标题取 `window._preloads.post.title` 为首选（作者设置 SEO title 时会同时污染 `<title>`、`og:title` 和 JSON-LD `headline`，旧的 JSON-LD headline 优先方案已废弃，见 L049），未把嘉宾名或正文小标题误作文章标题
□ 页面展示名不超过乐享 150 字符限制；超长双语标题只缩短展示名，`meta.title`、`source_title` 和最终 Markdown 文件名仍保留完整原题
□ Every.to：`[(N)](#marginalia-cite-N)` 改成 `[(N)]`。访谈脚注 `[[N]](/p/...)` 留在原句里，不要改查询串或下划线（见 L059）。订阅卡片、blob 和长边小于约 700px 的动画碎图在抓取时去掉
□ 正文 Markdown 链接留在原句内；禁止把 URL 或 `[link](url)` 单独换行来迁就锚点（见 L057）。元信息裸 URL 仍按 L039：整行 plain <80 或 URL 在行尾
□ MCP 在 CSIG 个人知识库建目录时，uploader 必须用 `--profile csig`；默认凭证的 company_from 与 MCP 不一致会报条目不存在
□ 新建日期目录后已用 `pin_lexiang_entry.py` / MCP `entry_move_entry before=首位兄弟` 置顶；父目录第一项是当天 `YYYY-MM-DD`，不是落在树底部
□ simonwillison.net / Django 博文：正文容器是 `.entry` / `[data-permalink-context]`，不是 `article`/`main`；标题优先 `.entry h2` 与 `og:title`，禁止用站点 masthead H1
□ 提取正文很长但 Markdown 转换结果过短必须报错重抓；图片 alt 不得含未转义 `[]`，引用对账不能用 `!\[[^\]]*\]`
□ Substack 自定义域（如 latent.space）必须被识别为 Substack；白名单未命中时，页面出现 `.available-content` + substackcdn 即锁定正文容器，禁止回退到更长的 article/main；未下载的 32×32 头像不得以远程 URL 残留在 Markdown
□ a16z.com：正文容器锁定 `.js-article-content`，禁止按长度回退到更长的 `main`（会混入分享按钮、推荐文章和站点免责声明）；标题去掉 `| Andreessen Horowitz` 站点后缀
□ canaan.com：正文锁定 `#article-body`；标题用页面 H1，去掉 ` - Canaan`；作者/日期取 `.details`；分享按钮标题和 Tags 在冻结 `source.md` 前删除（见 L060）
```

## Step 5：自省

用户指出错误、自检失败、发现新平台规律或同类问题再次出现时，更新
`references/lessons-learned.md`。历史根因可保留，但必须明确其旧方案已废弃。

问题归属：

- 抓取、转录、工作包、目录/去重/VOD：本 Skill。
- 微信公众号 MCP 原生导入、目录与去重：本 Skill。
- 清洗、翻译、富元素识别、完整性：`trans-doc-to-md`。
- Markdown 渲染、页面写入和线上对账：`upload-markdown-to-lexiang`。

## 脚本边界

| 脚本 | 职责 |
|---|---|
| `fetch_article.py` | 网页抓取，生成 `source.md`、`images/`、`meta.json`；`--from-html <快照>` 为内置浏览器快照模式（默认首选），不带该参数为 playwright + CDP 回退路径 |
| `x_article_fetch.py` | X.com 长文（Article）专用抓取：解析 Draft.js 块结构，还原段落/小标题/列表与封面图 |
| `yt_download_transcribe.py` | YouTube 下载、转录、Show Notes、标准工作包 |
| `podcast_to_lexiang.py` | 播客下载、转录、Show Notes、标准工作包 |
| `lexiang_pdf_parse.py` | 乐享 PDF 来源解析桥接 |
| `upload_video_via_openapi.py` | 视频/音频 VOD 上传 |
| `md_to_pdf.py` | 用户明确要求时生成 PDF |

本 Skill 不包含翻译脚本或 Markdown → 乐享 page 上传脚本。

## 参考文档

- `references/lexiang-upload.md`
- `references/pdf-processing.md`
- `references/youtube-video.md`
- `references/podcast-audio.md`
- `references/platform-specific.md`
- `references/troubleshooting.md`
- `references/lessons-learned.md`

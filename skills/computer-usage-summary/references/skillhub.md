# 生财 SkillHub 发布说明（与线上同步）

本文件是写入生财 SkillHub 的描述与 README 的源码留档。线上内容与这里不一致时，以「同步步骤」为准补齐。

## 包信息

- packageId：`skl_computer-usage-summary`
- code：`computer-usage-summary`
- 页面：https://scys.com/skillhub/skills/skl_computer-usage-summary
- 展示名：**电脑使用复盘**
- 当前状态：v1.0.2 已于 2026-12-18 提交审核（`phase=submitted`、`status=scanning`、versionId 8680），通过后才对外可装。v1.0.1 曾被驳回 3 条并已修复进 1.0.2：①welcome.py 的 `--output` 改走 `output.write_output` 并加测试；②声明与实现对齐；③maintenance.md 删掉「commit and push」表述，改为 loop 本身不写 git 状态。v1.0.0 被驳回的 5 条（删 participation.py 遥测、固定 v0.14.4/SHA256 与 lark-cli @1.0.101 接入、--output 授权根、--project-root、删自动 git push）已在 1.0.1 起包含；本地 main 已备 v1.0.3 候选（period_report 先校验 --project-root、维护文档去除敏感字面量、新增包卫生/--output 旁路单测，82 tests OK），待 v1.0.2 审核结果。
- v1.0.1 已包含：英文优先的双语 SKILL/README/manifest/agent 元数据与 `--welcome --lang en`；`--doctor` 环境自检与 `--trial` 试用跨售；账单判定 20% 阈值与弱匹配不加项目前缀、时长按 ceil 分钟、区间标题包含式结束日与「截至 HH:MM」、周月报「## 区间要点」、单日 JSON 含 11 列 `ledger`、日报标题带周X、中文错误文案（未来日期/空关键词/未知时区/未知配置字段/Screen Time 缺失与无权限）。下一版发版时更新本行与 changelog。
- 元数据源：技能目录根级 `manifest.json`（本文件与它保持一致）
- 标签 / 专题：未选

## 简介（manifest.description）

电脑使用复盘：读取本机屏幕活动，生成每日/每周时间账单与复盘建议（本地处理，数据不出电脑）。English: Computer Usage Summary — local daily & weekly activity reviews.

## 示例问法（examplePrompts）

- 总结一下我今天都做了什么
- 帮我生成本周的电脑使用复盘
- 看看这个月我的时间都花在哪些项目上
- 我是从什么时候开始做小红书的？
- 检查一下活动记录现在是否正常

## 能帮你做什么（itCanHelpYou）

- 每天看清时间花在哪、值不值得
- 把低效时段和明天的优先事项写清楚
- 数据只在本机处理，窗口标题自动脱敏

## 运行上报（runEvents）

- `doctor_checked` · 完成环境自检：运行 `--doctor` 并得到自检结论后上报
- `review_generated` · 生成复盘报告：用 `--review` 生成单日、区间或项目复盘并返回报告后上报
- `feishu_uploaded` · 写入飞书表：`feishu.py upload` 完成并回读校验通过后上报

## README 正文（与线上一致，英文在前中文在后）

## Who it is for

- People who work in front of a computer and want to know where the time actually went: freelancers, indie developers, content creators, side-project builders
- Anyone who wants per-project time rather than only "which app was open"
- Privacy-minded users: everything stays on this machine

Not for: people who want a full review with no tracker installed (there is an app-level trial below); cross-device merged statistics.

## What you get (real output, sanitized example)

A daily review gives you an 11-column time ledger:

| Time | Activity | Minutes | Basis | Active (min) | Switches | Project |
| --- | --- | --- | --- | --- | --- | --- |
| 09:18–09:26 | Teacher worksheet & sample-video sync | 8 | title match | 7.9 | 10 | ExampleProject |
| 10:40–11:10 | Mini-game launch and announcement | 30 | title match | 30.0 | 24 | ExampleProject |

It is followed by three evidence-backed findings (main time investment; effective on-duty span with active share and the longest continuous block; tomorrow's priority), long-break tips (daytime gaps of 40+ minutes only; app switching is listed separately and never called inefficiency), a next-day plan, per-project attribution (matched and unmatched minutes shown), and weekly/monthly roll-ups.

## Before you start

1. Install ActivityWatch (free, open source), pinned release v0.14.4 — macOS: download activitywatch-v0.14.4-macos-arm64.dmg (Apple Silicon) or activitywatch-v0.14.4-macos-x86_64.dmg (Intel) from https://github.com/ActivityWatch/activitywatch/releases/tag/v0.14.4 and verify the SHA256 listed in references/setup.md; other systems: pick the v0.14.4 package for your OS on the same page; keep only the window and AFK watchers running
2. Run a self-check: `python3 scripts/activitywatch_summary.py --doctor` (or just ask "is activity tracking working?"); it prints the next command when something is missing
3. Optional: project keywords in `~/.config/computer-usage-summary/projects.json`
4. Optional: Feishu daily sheet export (off by default; needs a Feishu account and the external lark-cli CLI — install/login steps in references/feishu.md; preview and confirm each write)
5. Optional: Screen Time trial (macOS) reads system Screen Time and needs Full Disk Access; app-level minutes only

## How to use it

1. Ask: "Summarize what I did today" / "Give me a weekly review" / "How did I spend my time on projects this month?"
2. Project tracking: "How much time did I spend on project A this month?"
3. Feishu: preview first, then confirm; it never overwrites an existing date tab
4. "Is activity tracking working?" runs the self-check and explains what is wrong

## Known limits

- Only periods when ActivityWatch was running; untracked time is shown separately and never counted as slacking
- Foreground windows only, not background tabs; two same-title windows are one object
- The Activity column is a local rule-based summary of the window title (≤20 chars), no external model; hidden, URL-like or generic titles are dropped
- Project attribution is keyword matching and incomplete (about 46% in one real month); matched and unmatched minutes are shown together
- Feishu sheets are never written automatically; every write needs your confirmation (a batch can be confirmed at once)
- No browser history or chat logs are read; titles that look like passwords or links become [hidden] / [URL omitted]
- The no-install trial is macOS-only and app-level; the main scripts are cross-platform, but setup guidance is written for macOS

## Privacy

All activity data is processed locally; the skill contains no telemetry or third-party upload script. The only network calls are the local ActivityWatch API (127.0.0.1) and, when you enable it yourself, lark-cli writing the Feishu sheet you confirm each time. Apps or domains can be blocked via deny_apps / deny_domains.

---

# 中文说明

### 适合谁

- 每天在电脑前工作、想搞清楚「时间到底花在哪」的人：自由职业者、独立开发者、做内容或副业的人
- 想按项目 / 业务线看投入产出，而不只是看「用了哪个 App」的人
- 在意隐私、不希望活动数据上传云端的人

**不适合**：只想不安装任何采集工具就要完整复盘的人（文末有免安装的试用方案，但只有 App 级分钟）；需要跨设备合并统计的人。

### 实际产出示例（来自真实运行，已脱敏）

每日复盘给你一张 11 列的时间账单：

| 时段 | 事项 | 时长（分钟） | 判定 | 活跃（分钟） | 切换次数 | 匹配项目 |
| --- | --- | --- | --- | --- | --- | --- |
| 09:18–09:26 | 教师实用图文与样片对接 | 8 | 标题匹配 | 7.9 | 10 | 示例项目 |
| 10:40–11:10 | 三款小游戏上线与宣传 | 30 | 标题匹配 | 30.0 | 24 | 示例项目 |

账单后面自动跟着：

- **复盘结论 3 条**：今天主要时间投入是什么；有效在岗跨度里活跃占比、最长连续段、白天 ≥40 分钟的离开段；明天优先做什么
- **低效提示**：只列白天 ≥40 分钟的离开或未记录段；切换次数单独一行并注明「切换不等于低效」
- **次日改进计划**：绑定同一份证据，不是模板句
- **项目归因**：按你配置的关键词把分钟数归到项目（同时显示未匹配分钟）
- 周报 / 月报：按天汇总、缺记录天数、项目轨迹

### 使用前准备

1. **安装 ActivityWatch**（免费开源，本地记录前台窗口与是否离开）：固定版本 v0.14.4，到官方 release 页 https://github.com/ActivityWatch/activitywatch/releases/tag/v0.14.4 下载对应系统安装包（macOS 选 activitywatch-v0.14.4-macos-arm64.dmg 或 x86_64.dmg，步骤与 SHA256 校验见 references/setup.md）；启动后确认 window 和 AFK 两个 watcher 在运行。只开这两个即可，不需要浏览器扩展或云同步。
2. **跑一次自检**：`python3 scripts/activitywatch_summary.py --doctor`，看到「结论：OK，正在记录」再开始复盘；未通过时会直接给出下一步命令（安装、启动、辅助功能授权）。
3. **可选：项目关键词** 写在 `~/.config/computer-usage-summary/projects.json`，用来把窗口标题里的词归到你的项目。
4. **可选：飞书日报导出** 默认关闭，需要飞书账号和外部 CLI lark-cli（安装、初始化与登录见 references/feishu.md），且只有你本人开启后才会写表。
5. **可选：免安装试用（macOS）** 用系统「屏幕使用时间」的记录给一个 App 级预览，需要在 系统设置 → 隐私与安全性 → 完全磁盘访问权限 里给运行 AI 客户端的进程授权。

### 推荐使用流程

1. 直接问：「总结一下我今天做了什么」「生成本周复盘」「看看这个月的时间花在哪些项目上」
2. 想做项目追踪：「这个月我在项目 A 上花了多少时间」
3. 想写进飞书：先看预览，确认后再写入一张日期页（不会覆盖已有日期页）
4. 怀疑没在记录时：「活动记录正常吗」——会跑自检告诉你哪里不对

### 已知局限

- 只统计 ActivityWatch 运行时段；未记录时间单独列出，不会当成摸鱼
- 记录的是前台窗口，不是后台标签页；不能识别两个同名窗口
- 「事项」由本地规则从窗口标题提炼（≤20 字），不调用外部模型；隐藏、网址类或过于宽泛的标题会被丢弃
- 项目归因靠关键词匹配，覆盖不完整（实测某月约 46%），未匹配分钟会同时展示，不建议当作 100% 准确
- 飞书表不会自动定时写入，每次都需要你确认（可以一次确认一批日期）
- 不读取浏览器历史、聊天记录；疑似含密码 / 链接的标题显示为 [已隐藏] 或 [URL omitted]
- 免安装试用模式仅支持 macOS 且只有 App 级数据；主体脚本跨平台，但安装引导按 macOS 写

### 隐私

所有活动数据只在本机处理，包内含没有任何遥测或第三方上传脚本；唯一的联网是访问本机 ActivityWatch API（127.0.0.1），以及你本人开启飞书扩展后由 lark-cli 写入你逐次确认的飞书表格。可用配置屏蔽指定应用或域名（deny_apps / deny_domains）。

## 同步步骤

- 改 README：先 `skillhubGetReadme(packageId=skl_computer-usage-summary)` 读现状 → 改本文档 → `skillhubUpdateReadme(packageId, contentJson)`，`contentJson` 是 Lark Blocks 根数组 JSON 字符串：`[{"block_type":5002,"sc_markdown":{"content":"<本文档 README 部分>"}}]`
- 审核中的版本已锁定。后续本地改动（--welcome、doctor 配置校验等）等 1.0.0 审核结束后发新版：更新 `manifest.json` 的 version + changelog，重新打包上传，`skillhubPublishUploadUrl → PUT zip → skillhubPublish(uploadKey, sha256, confirm=false) → 展示预览 → skillhubPublish(code, version, confirm=true)`
- 流程与驳回点以 `https://scys.com/skillhub/llms/skillhub-create-guide.md`、`skillhub-readme-guide.md`、`skillhub-review-standard.md` 为准
- 本文档只放公开说明；私人项目词、真实活动数据、飞书链接、凭据一律不进

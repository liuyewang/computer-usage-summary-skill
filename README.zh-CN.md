# 电脑使用复盘 Skill

[English](README.md) | 简体中文

[![CI](https://github.com/liuyewang/computer-usage-summary-skill/actions/workflows/test.yml/badge.svg)](https://github.com/liuyewang/computer-usage-summary-skill/actions/workflows/test.yml)
[![skills.sh](https://skills.sh/b/liuyewang/computer-usage-summary-skill)](https://skills.sh/liuyewang/computer-usage-summary-skill/computer-usage-summary)
[![License: MIT](https://img.shields.io/badge/License-MIT-0f766e.svg)](LICENSE)
[![Local first](https://img.shields.io/badge/privacy-local--first-0f766e.svg)](PRIVACY.md)

**看清你的时间花在哪，分析与输出都在本机完成。**

一个隐私优先的 Agent Skill（Codex、Claude Code 或任何 Agent Skills 客户端可用），把本机
[ActivityWatch](https://activitywatch.net/) 的记录整理成 11 列日时间账单、周报/月报、项目归因，以及可选的飞书表格导出。
分析与输出都在本机完成，不上传任何服务器、无遥测、无第三方请求；唯一的联网是本机 127.0.0.1 的 ActivityWatch API，以及你本人开启后 lark-cli 写入你预览确认的飞书表；表内包含清洗后的标题摘要（≤30 字）、主应用名、派生活动标签与项目标签；含网址/令牌/登录等敏感词的标题显示为 [已隐藏]；原始窗口标题与完整 URL 不原样导出。

## 能做什么

- **每日/每周/每月复盘**（`--review`）：主要时间投入、有效在岗跨度与活跃占比、最长连续段、长离开提示、次日优先事项，每条结论都带数字证据。
- **11 列时间账单**：时段、本地规则提炼的事项（清洗后 ≤30 字；非网页浏览行可选开启 `matter_summary`）、时长、判定、证据、活跃分钟、切换次数、匹配项目、应用（该行前台秒数最高的主应用）、数据来源、备注。网页浏览行事项用精简后的标签页标题（≤30 字，可用私人 `browser_topics` 短语映射优先改写）；主题唯一命中某项目时判定为「标题匹配」并计入项目归因，未命中则匹配项目留空、判定「事项已识别」（无可识别主题时「—」）。
- **项目归因**：在 `~/.config/computer-usage-summary/projects.json` 里配自己的关键词；已归因和未匹配分钟始终分别列出（非网页浏览行按标题匹配，网页浏览行仅在事项命中项目时计入，表尾附归因范围说明）。
- **Orca 任务归因（可选）**：只读本机 Orca 任务库（`orchestration.db`，`mode=ro`），把 Orca 前台时间按任务窗口归到你的项目；`orca_tasks.show_tasks: true` 时每日复盘多一段「Orca 任务」（时段｜状态｜标题，按开始时间排序），Orca 行的「事项」写归到的项目（示例项目等），看板/等待时间归 `Orca（数字CEO）` 桶、不摊给项目。还能读每个任务的执行者（agent / model / worktree）：每日复盘多一段「AI 协作（Orca）」——派活数、成功/失败、墙钟与覆盖、峰值并行、按执行者、按项目（项目优先按 worktree 路径归类），以及「你 vs AI」重叠分钟；`spec`/`result` 永不读取。另有 **Codex 会话统计（可选）**：配置 `codex_tasks`（只读 `~/.codex/state_5.sqlite` 与 `thread_history`）后，每日复盘多一段「AI 协作（Codex）」（会话/轮次、按项目（cwd 路径 → Codex 项目表 → 标题）、失败/中断、排除已计入 Orca 的会话与 Guardian/子代理），不读 prompt 或正文，路径不出现在输出里。任务标题只进本地报告，不上飞书表。
- **上手与自检**：`--welcome`（中/英上手卡片）、`--doctor`（只读自检：App、API、桶、新鲜度、Screen Time 可读性、配置合法性）、`--trial`（macOS 不装 ActivityWatch 也能先用系统屏幕使用时间出 App 级预览）。
- **关键词历史**：`--history --keyword X` 查某关键词首次出现、首次活跃日期。
- **可选飞书日报**：默认关闭；由你本人开启，每次写入都要预览、确认并回读校验，永不覆盖已有日期页。
- **可选项目证据**：`--project-root DIR --project DIR` 只读取授权目录内的 HEAD 提交和进度标题。

## 安装

### 生财 SkillHub

https://scys.com/skillhub/skills/skl_computer-usage-summary

### skills.sh / 任何 Agent Skills 客户端

```bash
npx skills add https://github.com/liuyewang/computer-usage-summary-skill --skill computer-usage-summary
```

或把 Skill 目录复制/软链到客户端 skills 目录，例如 Codex：

```bash
ln -s /absolute/path/to/computer-usage-summary-skill/skills/computer-usage-summary \
  ~/.codex/skills/computer-usage-summary
```

Codex 内置安装器：

```text
$skill-installer install https://github.com/liuyewang/computer-usage-summary-skill/tree/main/skills/computer-usage-summary
```

Codex 插件市场（仓库带一份最小插件清单，把 `skills/` 暴露出来；HOL Registry、Awesome Codex Plugins、codex-harness 靠它索引）：

```bash
codex plugin marketplace add https://github.com/liuyewang/computer-usage-summary-skill
codex plugin add computer-usage-summary-skill
```

安装后新开一个会话以重新发现 Skill 元数据。已上架或同步：skills.sh、ClawHub（`npx clawhub@latest install @liuyewang/computer-usage-summary`）、Cursor Directory、HOL Registry、SkillsMP、Awesome Codex Plugins、codex-harness；LobeHub 页面见 <https://lobehub.com/skills/liuyewang-computer-usage-summary-skill>。目录镜像会自动读取最新 `main`，ClawHub 与 LobeHub 由维护者发版推送。

### 依赖

- Python 3.9+（只用标准库；Windows 另需时区数据：`pip install -r requirements.txt`，其中固定 `tzdata`）
- 本机运行 ActivityWatch，且只开 window 和 AFK 两个 watcher。固定版本 **v0.14.4**（macOS 下载后先核对 SHA256）：

```bash
# Apple Silicon
curl -fLO https://github.com/ActivityWatch/activitywatch/releases/download/v0.14.4/activitywatch-v0.14.4-macos-arm64.dmg
echo "a155559a68db6d696f3f0c0969802d276713413959d445985e383ffabe923f4e  activitywatch-v0.14.4-macos-arm64.dmg" | shasum -a 256 -c -

# Intel
curl -fLO https://github.com/ActivityWatch/activitywatch/releases/download/v0.14.4/activitywatch-v0.14.4-macos-x86_64.dmg
echo "45864bb326398e1f8c544c9279c48c2923927458cf3b196cadc06c31b0588980  activitywatch-v0.14.4-macos-x86_64.dmg" | shasum -a 256 -c -
```

Windows / Linux：到 https://github.com/ActivityWatch/activitywatch/releases/tag/v0.14.4 下载对应系统的 v0.14.4 安装包，只保留 window 和 AFK 两个 watcher。详细步骤（英文在前、中文在后）见 [references/setup.md](skills/computer-usage-summary/references/setup.md)。

## 快速开始

```bash
cd skills/computer-usage-summary

python3 scripts/activitywatch_summary.py --welcome        # 上手卡片（加 --lang en 出英文）
python3 scripts/activitywatch_summary.py --doctor         # 只读自检并给下一步
python3 scripts/activitywatch_summary.py --review --date today
python3 scripts/activitywatch_summary.py --review --period week
python3 scripts/activitywatch_summary.py --review --period month --format json
python3 scripts/activitywatch_summary.py --history --keyword "你的关键词"
```

在 Agent 会话里直接说：「总结今天」「帮我生成本周的电脑使用复盘」即可，按你的语言回复。英文用户说 “Summarize what I did today”。

`--output FILE` 只能写当前目录（或用 `--output-root DIR` 显式授权的目录），会解析符号链接，且拒绝覆盖已有文件。

## 隐私

见 [PRIVACY.md](PRIVACY.md)。要点：分析与输出都在本机完成，不上传任何服务器、无遥测、无第三方请求；唯一的联网是本机 127.0.0.1 的 ActivityWatch API，以及你本人开启后 lark-cli 写入你预览确认的飞书表；表内包含清洗后的标题摘要（≤30 字）、主应用名、派生活动标签与项目标签；含网址/令牌/登录等敏感词的标题显示为 [已隐藏]；原始窗口标题与完整 URL 不原样导出。飞书导出默认关闭，只在你本人用 lark-cli 登录、逐次预览并确认后才写入。

## 已知局限

- 只统计 ActivityWatch 运行时段；未记录时间单独列出，不当成摸鱼。
- 只有前台窗口，不含后台标签页、浏览器历史或聊天记录。
- 项目归因靠关键词匹配，并不完整（匹配与未匹配分钟同时展示）；Orca 归因需要自配 `orca_tasks` 与 `project_terms` 关键词。
- 屏幕使用时间试用只支持 macOS、只有 App 级（无标题、AFK、切换、归因）。
- macOS 是已验证平台（试用模式、辅助功能权限）；脚本跨平台，但 Windows / Linux 安装引导仅尽力而为。

## 开发

```bash
python3 -m unittest discover -s tests
```

入口 `skills/computer-usage-summary/scripts/activitywatch_summary.py` 是兼容包装，实现位于 `summary_core/`（仅标准库）。
CI 在 Ubuntu、macOS、Windows 上跑 Python 3.9 与 3.12。维护笔记见 [references/maintenance.md](skills/computer-usage-summary/references/maintenance.md)。

## 文档

- [README.md](README.md) — English
- [docs/CHANGELOG.md](docs/CHANGELOG.md) — 更新日志
- [PRIVACY.md](PRIVACY.md) · [ROADMAP.md](ROADMAP.md) · [SUPPORT.md](SUPPORT.md) · [CONTRIBUTING.md](CONTRIBUTING.md)
- [落地页](https://liuyewang.github.io/computer-usage-summary-skill/)
- Skill 文档：[安装](skills/computer-usage-summary/references/setup.md) · [飞书导出](skills/computer-usage-summary/references/feishu.md)

## 许可

[MIT](LICENSE)

# Computer Usage Summary Skill

[![CI](https://github.com/liuyewang/computer-usage-summary-skill/actions/workflows/test.yml/badge.svg)](https://github.com/liuyewang/computer-usage-summary-skill/actions/workflows/test.yml)
[![skills.sh](https://skills.sh/b/liuyewang/computer-usage-summary-skill)](https://skills.sh/liuyewang/computer-usage-summary-skill)
[![License: MIT](https://img.shields.io/badge/License-MIT-0f766e.svg)](LICENSE)
[![Local first](https://img.shields.io/badge/privacy-local--first-0f766e.svg)](PRIVACY.md)

**See where your time went, without sending it anywhere.**

A privacy-first Codex skill-only plugin that turns local
[ActivityWatch](https://activitywatch.net/) data into copyable daily overview,
app usage, local-time timeline, and foreground browser-page tables. The current
workflow targets macOS. Reviews run locally by default. Optional Feishu exports require user opt-in and approval of each preview.

在 macOS 上用 ActivityWatch 复盘每日、每周和每月的电脑使用情况。默认本地处理。飞书写表需要用户主动开启并逐次确认预览。

## What this fork adds

- `--welcome` —— 一步上手卡片：能做什么、三步开始、常用问法、可选能力（中文）
- `--doctor` —— 只读自检：ActivityWatch 是否安装/运行、数据桶与新鲜度、Screen Time 可读性、`projects.json` 合法性，并给出下一步命令
- `--trial` —— macOS 免安装试用：只读系统屏幕使用时间，输出 App 级分钟（需完全磁盘访问权限；无窗口标题/AFK/切换）
- `--review` —— 11 列时间账单（事项由本地规则从窗口标题提炼，≤20 字，需在私人配置开 `matter_summary`）+ 主投入/有效在岗跨度/明天优先三条带证据结论
- `--history --keyword X` —— 关键词首次出现/首次达 5 分钟日期
- SkillHub 发布说明与 README 留档：`skills/computer-usage-summary/references/skillhub.md`

## Requirements

- macOS (primary; scripts are cross-platform, install guidance is macOS-first — see `references/setup.md`)
- Python 3.9 or newer
- ActivityWatch running locally with the window and AFK watchers enabled

Install ActivityWatch from an official source of your choice. Before enabling
automatic startup, verify its publisher and operating-system security prompt.
On macOS, verify its code signature and Gatekeeper status. This
repository never downloads, installs, or starts ActivityWatch automatically.

## Install In Codex

Install the repository as a skill-only Codex plugin, or install the
`skills/computer-usage-summary` directory directly with Codex's skill
installer.
For a local clone under active development, link the source directory so every
source edit is used directly without reinstalling:

```bash
ln -s /absolute/path/to/computer-usage-summary-skill/skills/computer-usage-summary \
  ~/.codex/skills/computer-usage-summary
```

Start a new Codex task after creating or replacing the link so skill metadata
is rediscovered.

To install the Skill directly from GitHub:

```text
$skill-installer install https://github.com/liuyewang/computer-usage-summary-skill/tree/main/skills/computer-usage-summary
```

## Optional Feishu export

This single Skill also handles daily and calendar reviews previously served
by today-review. Local use needs no Feishu account or CLI. The optional
[Feishu extension](skills/computer-usage-summary/references/feishu.md)
is disabled by default. Users enable it themselves and separately approve
each 11-column daily preview, including any configured project labels. It only creates a new date tab in an existing
monthly workbook and checks the contents after writing.

## Usage

For a single-day review with hidden window titles, run from the repository root:

```bash
python3 skills/computer-usage-summary/scripts/activitywatch_summary.py --review --date today
```

Optional local inputs include Screen Time totals, timestamped output summaries
and app/domain exclusions. See the [review input formats](skills/computer-usage-summary/SKILL.md).
Imported totals stay separate from ActivityWatch time. Output evidence adds no duration.
Local title attribution uses an optional private `~/.config/computer-usage-summary/projects.json` with `timezone` and `project_terms` (project labels mapped to literal title terms). Use `--history --keyword "Example"` for first observed and first active matches. Range reviews include per-day offline ledgers. See [review settings](skills/computer-usage-summary/SKILL.md#title-attribution-and-keyword-history).

Daily reviews summarize switches, quick returns, active time blocks, long
gaps and local watcher health. Try `--review --period week` or
`--review --period last-month` for calendar summaries. Add `--history`
and a project to a date range to compare first observed activity with
repository and progress evidence. Completed Codex spans corroborated by
concurrent commits are reported separately from personal active time.

For project estimates add `--project /path/to/Alpha` for each approved folder.
This reads local HEAD commit IDs and dated progress headings. Codex session
counts and exact thread-title matching require separate flags documented in
the skill. Raw titles are omitted, but project names and commit IDs may be
sensitive. Ambiguous time stays unassigned. Tool categories distinguish AI
assistants and Ego Lite browsing without assuming a work purpose.

The review supports Markdown and JSON and never triggers participation reporting.

Ask Codex: `Summarize what I did today on my Mac.`

Or run the bundled script directly:

```bash
# Complete copyable Markdown report
python3 skills/computer-usage-summary/scripts/activitywatch_summary.py --date today

# Paste an application table into Excel, Numbers, or Feishu Sheets
python3 skills/computer-usage-summary/scripts/activitywatch_summary.py --date today --format tsv --table apps

# Multi-day report using inclusive local dates
python3 skills/computer-usage-summary/scripts/activitywatch_summary.py --start 2026-07-20 --end 2026-07-26

# Structured JSON for additional analysis
python3 skills/computer-usage-summary/scripts/activitywatch_summary.py --date today --format json

# Paste a chronological timeline into a spreadsheet
python3 skills/computer-usage-summary/scripts/activitywatch_summary.py --date today --format markdown --table timeline

# Show foreground browser pages with at least two minutes of active time
python3 skills/computer-usage-summary/scripts/activitywatch_summary.py --date today --table browser --min-tab-seconds 120

# Show the deterministic "What You Did" category table
python3 skills/computer-usage-summary/scripts/activitywatch_summary.py --date today --format tsv --table categories

# Save a UTF-8 CSV application table
python3 skills/computer-usage-summary/scripts/activitywatch_summary.py --date today --format csv --table apps --output daily-apps.csv
```

Tables are available as `summary`, `daily`, `categories`, `apps`, `browser`,
and `timeline`. The default `report` combines the daily, category, app,
browser, and timeline tables. Browser rows default to two minutes of accumulated
foreground time; short visits remain summarized in the report and JSON, and
`--min-tab-seconds 0` includes every grouped foreground page.
User-facing times use the Mac system timezone unless an explicit
`--timezone Area/City` override is supplied.

The executable is a compatibility wrapper around the standard-library-only
modules under `skills/computer-usage-summary/scripts/summary_core/`:
interval math, ActivityWatch access, deterministic classification, report
shaping, rendering, and CLI orchestration are kept separate so each boundary
can be tested without a live ActivityWatch service.

See the [local-first landing page](https://liuyewang.github.io/computer-usage-summary-skill/)
for a synthetic report preview and the [design-partner guide](docs/DESIGN_PARTNERS.md)
to help shape future reports without sharing activity data.

## Limitations

Accurate historical foreground and AFK time begins only after ActivityWatch
starts recording. Browser rows contain only pages observed in the foreground;
they do not represent every open tab or browser history. Without ActivityWatch,
macOS has no reliable public history for foreground-app time or launches.

See [PRIVACY.md](PRIVACY.md) for the data-handling rules and
[CONTRIBUTING.md](CONTRIBUTING.md) for development checks, and
[SUPPORT.md](SUPPORT.md) for safe support requests. Planned improvements are
listed in [ROADMAP.md](ROADMAP.md). Maintainers can reuse the
[launch kit](PROMOTION.md) for privacy-accurate project announcements. Public
product updates are recorded in [docs/CHANGELOG.md](docs/CHANGELOG.md).

## License

[MIT](LICENSE)

# Public Changelog

This is a privacy-safe product and validation log. It records decisions and
feedback themes, never ActivityWatch events, window titles, URLs, account
names, local paths, or behavioral telemetry.

## 2026-12-31 - v1.11.2 Portable release checks

Use explicit UTF-8 and universal newlines in Windows packaging tests.
Include the local logo and a terminal rendering of the CLI help in the plugin manifest.
Runtime privacy changes from 1.11.1 are unchanged.

## 2026-12-31 - v1.11.1 Public package security update

- Removed external reporting and remote policy instructions. Restricted ActivityWatch networking, minimized title exposure and made setup user-only. Feishu requires fresh opt-in and exact per-sheet terminal approval.

## 2026-12-27 - v1.11.0 Codex project fallback + quieter pre-Orca days

- Codex project labels fall back to Codex's own `projects`/`project_roots` (longest root prefix → project name, loose-matched to a configured label, else the Codex project name; `project_source = codex_project`), so most threads that used to be 未映射 now show a project.
- Days before Orca was used no longer print an empty `## Orca 任务（0 条）` section, and a Codex thread under an orca cwd is described as 「未计入统计」 when that day has no Orca collaboration numbers. Codex detail lines show `24:00` for a day-clipped end.
- Tests: 119 OK.

## 2026-12-27 - v1.10.0 Codex session log (optional)

- New opt-in `codex_tasks` config (`db`, optional `history`, `show_tasks`) reads the local Codex `state_5.sqlite` (`threads`: id/title/cwd/source) and `thread_history_*.sqlite` (`thread_turns`: status/started_at/completed_at) read-only. No prompt/response text, no raw paths in output.
- Daily review adds `## AI 协作（Codex）`: threads/turns, 轮次耗时合计 (sum of turn durations), coverage, peak parallel, failed/interrupted turns, per-project split (cwd path first, then title), excluded counts (Orca-relayed threads already counted in Orca 协作, Guardian reviews, subagent threads), and a you-vs-Codex overlap line. JSON adds `codex_threads`; range JSON keeps `days[].codex_threads` and adds `ai_codex` + a weekly line. `--doctor` gains a `codex` check.
- Tests: 119 OK (`tests/test_codex.py`).

## 2026-12-27 - v1.9.1 Worker-table robustness

- `orca._worker_rows` now returns `None` (skip the AI 协作 section) when the worker tables exist but cannot be queried (schema drift), instead of failing the whole Orca step with a warning; malformed or `null` `start_options` fall back to `agent = unknown`, `model = null`. Test: `test_worker_log_tolerates_malformed_options`. 115 tests OK.

## 2026-12-27 - v1.9.0 Orca worker identity and AI collaboration section

- Reads Orca executor info: `dispatch_contexts` + `worker_dispatches.start_options` (`agent`, `worktree`, `launch` fallbacks) + optional `worker_dock_facts.model`. Per-task `agent` (codex / kimi / hermes / grok / unknown) and `model`.
- Project classification for worker tasks: worktree path first (unique `project_terms` hit), then task title, else 未映射; `project_source` records which won.
- Daily review adds `## AI 协作（Orca）`: 派活次数（成功/失败/进行中）, 任务墙钟 vs 覆盖时段, 峰值并行, 按执行者, 按项目, plus a 你 vs AI line (AW 前台活跃 / 与 AI 任务重叠 / AI 独立运行). `## Orca 任务` lines now show `agent / project` when known. JSON adds `orca_workers` (tasks + summary); range JSON keeps `days[].orca_workers` and adds `ai_workers` + a weekly `AI 协作（Orca）` line.
- Tries to keep privacy: titles only with `show_tasks: true`, never in Feishu rows; `spec`/`result` never read. Missing worker tables skip the section; `--doctor` reports whether executor tables exist.
- Tests: 114 OK (`test_worker_log_reports_agents_models_and_projects`).

## 2026-12-26 - v1.8.2 Windows CI fix

- The doctor Orca test mocked `expanduser` by replacing every `~` in a path, which mangled Windows short temp paths (`RUNNER~1`) and made the Orca store look missing; the mock now expands only a leading `~`. No product behaviour change beyond v1.8.1.

## 2026-12-26 - v1.8.1 Review-readiness fixes

- Review feedback (S7): `summary_core/orca.py` no longer reads the `tasks.spec` column at all — only `task_title`/`display_name`/`created_at`/`completed_at` (matches the documented read scope). Registered or placeholder terms replace real project names in shipped docs and code examples (`ledger.py`, `matter.py`, `references/skillhub.md`, `references/maintenance.md`, `README.zh-CN.md`); two-character gist whitelist keeps only `热榜`.
- Windows: the read-only SQLite URI is built from a forward-slash absolute path (`_uri()`) so `file:` URIs work with drive letters and spaces; fixes the doctor `orca` check (and attribution) on Windows CI.
- Orca ledger rows that do not overlap any task-window second are now 判定 `看板/等待` instead of `任务匹配` (block `orca_covered_seconds` from `orca.covered_spans`); only blocks overlapping a task window stay `任务匹配`. Tests: 113 OK.

## 2026-12-26 - v1.8.0 Waiting time no longer inflates a project

- Orca foreground time outside task windows (dashboard/waiting) now stays in the `Orca（数字CEO）` bucket instead of being assigned to the day's largest mapped project. This removes the distortion where adding project keywords could flip the "main project" and push 2+ hours of waiting time onto it.
- `orca_attribution` summary drops `main_project`; `projects`/`title_projects` only show real mapped projects (bucket excluded from 项目归因). The `Orca 归因` footer now reads 前台 / 任务窗内（已归项目）/ 看板等待不计项目 / 未映射任务. 归因范围 wording updated in review, weekly report and feishu notes.
- Tests updated for the new attribution (`test_unique_task_window_and_waiting_stays_unattributed`, `test_no_task_coverage_stays_in_bucket`, etc.). 111 tests OK.

## 2026-12-26 - v1.7.1 Orca ledger rows classified by project

- For Orca rows (判定 `任务匹配`), the ledger 事项 column now shows the project classification from the Orca task-window attribution — the dominant mapped project of the block (unattributed `Orca（数字CEO）` bucket excluded), falling back to `Orca` when nothing mapped. 匹配项目, 证据 and the `Orca 归因` footer stay as before; the 复盘结论 `主要时间投入` line follows the same label. The 归因范围 note now explains this.
- Tests: `test_orca_rows_classified_by_project` asserts 事项 = mapped project and the conclusion line shows it.

## 2026-12-26 - v1.7.0 Daily review lists the day's Orca tasks (opt-in)

- New `orca_tasks.show_tasks: true` in the private config makes `--review` add a local `## Orca 任务` section: one line per task overlapping the day as `HH:MM–HH:MM | status | title` (sorted by start; `failed` marked ✗, `dispatched` marked ▶, no `completed_at` shown as 进行中; counts by status in the heading). JSON gains `orca_tasks` (array of `{title, status, start, end}` with local ISO times; `end` null when unfinished); range JSON `days[]` carries it per day.
- Tasks included: those whose `[created_at, completed_at]` overlaps the day, plus unfinished tasks created within the day; `New messages` rows and empty titles are skipped; titles pass through the same `_safe` sanitizer as other report text. Task titles stay in the local report/JSON only — the Feishu sheet is unchanged and never contains them. Without `show_tasks` output is identical to v1.6.0.
- Tests: `test_show_tasks_defaults_off` (titles absent by default) and `test_show_tasks_lists_day_log` (ordering, spans, statuses, unfinished row, `New messages` skipped, markdown heading and marks).

## 2026-12-26 - v1.6.0 Optional read-only Orca task-window attribution

- Opt-in `orca_tasks` key in the private `projects.json` (`{"enabled": true, "db": "…/orchestration.db"}`). The local Orca task store is opened read-only (sqlite URI `mode=ro`, `PRAGMA query_only=ON`); only `coalesce(task_title, display_name)`, `created_at` (UTC text) and `completed_at` (ISO with `Z`) are read from `tasks`, incomplete tasks and `end <= start` rows are skipped, and timestamps are interpreted in the configured timezone.
- Task titles are matched with the existing `project_terms` keyword normalization; only a unique one-project hit maps a task, zero or multiple hits map to nothing. Task titles stay in memory for matching and are never written into ledgers, reports, Feishu sheets or JSON.
- Attribution applies only to ActivityWatch foreground seconds where `app == "Orca"`: intersect with task windows; a unique mapped project inside the window wins, multiple/unmapped tasks stay in the `Orca（数字CEO）` unattributed bucket; Orca time outside task windows (dashboard/waiting) goes to the day's largest mapped project, or to the bucket when nothing mapped that day. The 11-column ledger is unchanged: Orca rows show 判定 `任务匹配` and fill 匹配项目; Orca minutes merge into 项目归因（标题匹配分钟） and 归因覆盖 (the unattributed bucket is not counted as a unique match); the ledger footer adds an `Orca 归因` row (前台 / 任务窗内 / 看板/等待归主项目 / 未归属 minutes) and JSON adds `orca_attribution` (total/covered/mapped/uncovered/unattributed seconds, main_project, per-project minutes), also carried in range JSON `days[]`.
- Missing, unreadable or changed task stores fall back silently to the previous title attribution and surface a `health_warnings` note plus a `--doctor` check; disabled or absent `orca_tasks` keeps v1.5.0 behavior byte-for-byte. SKILL.md, PRIVACY.md, references/maintenance.md and references/app-activity-stores.md document the local read-only scope. Tests: temp sqlite + synthetic intervals covering unique mapping, parallel projects, no-task main-project fallback, no-mapping bucket, disabled, missing/changed db, task parsing, config validation and doctor reporting (9 new cases).

## 2026-12-23 - v1.5.0 Feishu week tab from range JSON

- `feishu.py` now accepts the skill's range JSON (`--review --start … --end … --format json`, detected by `days` without a top-level `date`) and writes one weekly summary tab. Week tab names are limited to the covered range: same month `12月16-22`, across months `12月29-1月4` (date tab names remain allowed). An existing tab for the same week (padded or repeated-month spelling included) stops with `Date/week sheet already exists. No overwrite or retry.`
- Week layout from A1, 8 cells wide: r0 周复盘 | start～end | 截至 | cutoff; r1 周汇总 | 活跃 | 离开 | 未覆盖 | 日均 (away and uncovered summed from `days[]`); r2 主要应用 (top 5 from `apps`); r3 项目归因（标题匹配分钟）(all matched projects); r4 归因覆盖 | 已归因 X（占活跃 N%）；最投入项目 Y; r5 归因范围; r6 备注 | 未覆盖=未记录，不算摸鱼；缺记录 N 天; r8 每日汇总 + 7 columns (日期/活跃/离开/未覆盖/主分类/切换次数/头号项目); r9.. one row per day with the Chinese focus label and the day's top project (or 无明确项目; 无监测覆盖 when the day has no coverage).
- `preview` returns the same sheet/preview/confirm shape; `upload --confirm` still reads back every cell and requires a verbatim match. Destination month is looked up from the start date's month in `months.json`; the opt-in switch, digest check and enable flow are unchanged. `days[].ledger`, evidence, raw titles and URLs never go to the tab.
- References/feishu.md EN+ZH now say 日期页或周页 and add the week-tab rules; SKILL.md states the same limit. Tests cover same-month and cross-month names, layout, preview/confirm/read-back, duplicate tabs, cross-month destination and invalid shapes (5 new cases).

## 2026-12-20 - v1.4.0 Matter limit raised to 30 chars and privacy wording rewritten

- 事项 limits raised: browser topic `MAX_TOPIC` 12 → 30 and matter gist `MAX_MATTER` 20 → 30. Chinese phrases are no longer cut mid-phrase at 12 characters; truncation only happens above 30 characters, and English still breaks at word boundaries. Whitelist, generic-filler and PRIVATE sensitive-word filters (URLs/tokens/passwords/login) are unchanged.
- Privacy wording rewritten across PRIVACY.md, SKILL.md, references/feishu.md, README.md, README.zh-CN.md, manifest.json and docs/index.html: analysis and output happen on the machine with no telemetry and no third-party request; the only network calls are the local 127.0.0.1 ActivityWatch API and, after user opt-in, lark-cli writing the previewed and confirmed Feishu sheet; the sheet contains the cleaned title summary (≤30 characters), dominant app name, derived activity labels and project labels; titles containing URLs, tokens, login words or similar sensitive terms display as [已隐藏]; raw window titles and full URLs are never exported verbatim.
- Tests updated for the 30-character limit, sensitive-word filtering and manifest/version sync. 12-19 replay: 17 time rows; the rows previously truncated at 12 characters now show 13, 27 and 30 characters (8 time rows and one conclusion changed in total); other metrics unchanged.

## 2026-12-20 - v1.3.0 Ledger 活动类型 column becomes 应用

- The ledger's 9th column header changes from 活动类型 to 应用. Each time row now shows the dominant foreground app for that row: per-app seconds are accumulated across merged blocks (`patterns.blocks[].app_seconds`) and the highest wins.
- Internal activity type classification is unchanged: `kind_of`, the 网页浏览 row rules for 事项/判定/证据 and non-browser attribution keep the same behavior. Only the displayed column changes.
- Feishu preview, header and read-back stay at 11 columns; the dominant app name per row is written to the sheet. PRIVACY.md, references/feishu.md and SKILL.md now state that the dominant app name goes to the sheet while raw window titles and URLs still do not.
- Tests updated for the new column, merged-block app accumulation and `app_seconds` output. 12-19 replay: 17 time rows, 事项/判定/匹配项目 unchanged, dominant-app counts ego lite 12, 飞书 2, 微信 2, ChatGPT 1.

## 2026-12-19 - v1.2.0 Browser topics feed project attribution instead of a `主题` basis

- Browser rows (活动类型 `网页浏览`) no longer use 判定 `主题`. 事项 stays the shortened page topic (mechanical shortening + private `browser_topics` mapping, unchanged from v1.1.1).
- Attribution rule for browser rows: when the topic matches exactly one project — by project label overlap, a `project_terms` keyword, or a `browser_topics` label that names the project — 判定 becomes `标题匹配`, 匹配项目 lists that project, and the topic's matched active seconds count toward 项目归因（标题匹配分钟）; ambiguous ties do not attribute. Unmatched browser rows leave 匹配项目 blank, count nothing, and show 判定 `事项已识别` (or `—` when the topic fell back to `网页浏览`).
- 归因范围 scope notes in the ledger and period markdown now say non-browser rows match by title while browser rows count only when their 事项 hits a project. Non-browser rows are unchanged.
- Tests: 90 unit tests pass (including new browser topic attribution, unmatched fallback and ambiguity cases). 12-18 replay: 7 browser rows (1 标题匹配, 6 事项已识别), zero `主题` values, non-browser rows unchanged.

## 2026-12-19 - v1.1.1 Topic shortening keeps brand words and drops filler fragments

- Mechanical topic shortening no longer splits on unspaced hyphens (`AI-Powered`, `Foo-Bar`) and preserves original word case; only spaced hyphens/dashes and `|｜·・_` split segments.
- A segment that shortens to generic filler words only (`powered`, `ai`, `app`, `home`…) is skipped in favor of the next meaningful segment; when every segment is filler, the topic falls back to the whole title truncated instead of a fragment. 复盘结论 and ledger cells ignore any legacy filler-only topic/matter.
- Replay check: 12-18 ledger changed only the 00:00–00:32 row (fragment → brand) and conclusion 1; the other 22 time rows are unchanged.

## 2026-12-19 - v1.1.0 Browser rows use 主题 with private phrase mapping

- Ledger browser rows (活动类型 网页浏览) now show 判定 `主题`, a short topic from the block's longest-active sanitized title, blank 匹配项目, and 证据 `前台活跃 HH:MM:SS`; non-browser rows are unchanged.
- Topic rules: mechanical shortening first strips the site suffix, splits on `|｜·-_`, keeps the main segment, drops generic tails (`Skill 详情`, `搜索`, `首页`…) and caps at 12 characters without cutting an English word. An optional private `browser_topics` array in `~/.config/computer-usage-summary/projects.json` can map phrases to a short `label` (optional `example` documents each entry) and wins over mechanical shortening; a miss falls back to mechanical shortening and falls back to `网页浏览` if the title is generic/unsafe, so 事项 never goes blank. Real mappings and examples stay out of the repo and package.
- Project attribution excludes browser rows: `title_projects` and the ledger 项目归因 line count non-browser rows only, and the ledger/period output adds a 归因范围 scope note. 12-18 replay confirmed 0 non-browser row changes vs 1.0.5.

## 2026-12-19 - v1.0.5 Review fix: drop review-status claims from shipped reference

- `references/skillhub.md` no longer cites platform review statuses; version facts come only from `manifest.json` version/changelog and this changelog.
- Same content as 1.0.4: longest-block minutes unified with ledger ceil rounding; Feishu multi-day upload inventories date tabs first.

## 2026-12-19 - v1.0.4 Ledger rounding consistency and Feishu range guidance

- The review conclusion's "longest continuous block" now uses the same ceil-to-minute rule as the time-ledger 时长（分钟） column (a 33.42-minute block showed 33 in the conclusion and 34 in the ledger; both show 34 now), with a regression test.
- Feishu export docs: before a multi-day upload, inventory the workbook's date tabs read-only and report a present/missing map; skip existing tabs; do not write a partial tab for an unfinished day.

## 2026-12-18 - v1.0.3 Privacy, packaging and path-safety hardening

- Removed the optional repeat-use counter script: the package now contains no telemetry or third-party upload code. The only network activity is the local ActivityWatch API (127.0.0.1) and, after the user enables it, lark-cli writing the user's Feishu sheet.
- `--output` now goes through a single safe writer (authorized root = current directory or `--output-root`, real-path check, symlink refusal, never overwrites); `--project` must resolve inside `--project-root` (default: current directory) before any Git lookup.
- Install instructions are pinned and verifiable: ActivityWatch v0.14.4 dmg URLs with SHA256, lark-cli `@1.0.101` with init/login steps.
- English-first bilingual README and package references; SkillHub README and metadata remain bilingual (Chinese body required by the platform).
- Repository housekeeping: removed stale launch/submission/design-partner docs and internal checkpoints, refreshed the GitHub landing page and plugin metadata, fixed a Windows CI test encoding bug.
- Kept a minimal Codex plugin shell (`.codex-plugin/plugin.json`, `.agents/plugins/marketplace.json`, `assets/icon.svg`, HOL scanner workflow) so plugin-indexed directories (HOL Registry, Awesome Codex Plugins, codex-harness) list the skill; a unit test locks the plugin version to `manifest.json`. Removed the obsolete `examples/rules.json` only.

## 2026-12-18 - Local onboarding and evidence-based daily reviews

- Added `--welcome` onboarding card, `--doctor` read-only self-check (app, API, buckets, freshness, Screen Time readability, private config validation) and `--trial` macOS Screen Time app-level preview.
- Daily ledger is now 11 columns with optional local `matter` gist, project attribution via private keyword terms, evidence-based conclusions, long-gap tips and next-day priority.
- Added `--history --keyword` lookup and documented the SkillHub package record in `references/skillhub.md`.
- Privacy: raw window titles stay local; `matter` summaries are short rule-based gists; Screen Time database is opened read-only and never exported.

## 2026-11-10 - v0.3.0 Modular Reports and Deterministic Activity Summaries

- Split the executable into tested, standard-library-only modules for source
  access, interval math, classification, report shaping, rendering, and CLI
  orchestration while preserving the original entrypoint and options.
- Added deterministic activity categories, daily `main_focus`, category tables,
  and explainable confidence labels for observed foreground evidence.
- Preserved full multi-day totals, bounded each local day independently, and
  summarized browser pages below the default two-minute display threshold.
- Added format-aware unavailable output and finite non-negative validation for
  browser thresholds.
- Updated the skill contract and submission examples to match the supported
  CLI and privacy boundaries.

## 2026-07-27 - v0.2.3 Standardized Conversational Output

- Standardized conversational summaries around `Today at a glance`, `What you
  did`, `App table`, and `Caveats`.
- Kept the four-section structure for unavailable ActivityWatch data and made
  reduced output opt-in when the user explicitly requests it.
- Added a regression test for the default conversational output contract.

## 2026-07-27 - v0.2.2 Review Fixes

- Convert invalid IANA time-zone input into a clean CLI validation error.
- Document the direct `tzdata` install command required by the mirrored skill package.

## 2026-07-26 - v0.2.0 Launch And Validation Setup

### Shipped

- Released local project, category, client, billable-time, weekly, monthly,
  and custom-range reports in v0.2.0.
- Published a bilingual GitHub Pages landing page with a fully synthetic report
  preview and no analytics, tracking pixel, or email form.
- Opened GitHub Discussions for design partners, use cases, and feature votes.

### Decision

- Keep the free core local, open source, account-free, and unlimited.
- Do not add payment, cloud sync, team monitoring, advertising, or activity
  telemetry during validation.

### Next Validation Question

Which private report is used repeatedly enough to justify a paid local Pro
trial: client timesheets, personal weekly reviews, or long-term app trends?

See the scorecard notes in the project history for the evidence gate.


## 2026-07-27 - v0.2.1 Cross-Platform Packaging

### Shipped

- Moved the real skill directory to the repository-root `skills/` layout so
  Codex and community skill registries can discover the same package.
- Removed the symlink-based compatibility layer and updated installation,
  test, CI, and local marketplace paths.

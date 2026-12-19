# Public Changelog

This is a privacy-safe product and validation log. It records decisions and
feedback themes, never ActivityWatch events, window titles, URLs, account
names, local paths, or behavioral telemetry.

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

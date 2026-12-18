# Public Changelog

This is a privacy-safe product and validation log. It records decisions and
feedback themes, never ActivityWatch events, window titles, URLs, account
names, local paths, or behavioral telemetry.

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

See [VALIDATION_SCORECARD.md](VALIDATION_SCORECARD.md) for the evidence gate.

## 2026-07-27 - v0.2.1 Cross-Platform Packaging

### Shipped

- Moved the real skill directory to the repository-root `skills/` layout so
  Codex and community skill registries can discover the same package.
- Removed the symlink-based compatibility layer and updated installation,
  test, CI, and local marketplace paths.

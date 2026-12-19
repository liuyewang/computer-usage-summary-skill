# Roadmap

## Where it is now (v1.0.x)

- Local daily, weekly and monthly reviews with an 11-column time ledger, attribution
  coverage, long-gap tips and next-day priority (`--review`).
- Onboarding and preflight: `--welcome`, `--doctor`, and the macOS Screen Time
  `--trial` (app-level, read-only, Full Disk Access required).
- Optional Feishu daily sheet export: off by default, enabled by the user only,
  preview + confirmation + read-back for every write.
- Optional project evidence via `--project-root` / `--project` (Git commits and
  progress headings only; never time from commit spacing).
- No telemetry; network access is limited to the local ActivityWatch API and,
  when the user enables it, lark-cli writing the user's own Feishu sheet. The
  sheet contains the cleaned title summary (≤30 characters), dominant app name,
  and derived activity and project labels; raw window titles and full URLs are
  never exported verbatim.

## Next

- Keep directory mirrors (skills.sh, ClawHub, LobeHub, Cursor Directory, HOL
  Registry, SkillsMP, Awesome Codex Plugins, codex-harness) in sync with each
  release.
- English-first setup walkthroughs for Windows and Linux with pinned
  ActivityWatch installs (macOS is verified today; other systems are best-effort).
- More rule-based `matter` gist patterns and per-project attribution suggestions
  from unmatched minutes (still local; only the cleaned ≤30-character summary
  may go to a sheet the user previewed and confirmed).

## Not planned

- Accounts, cloud sync, browser-history or chat-log collection.
- Background scheduling that uploads or posts anywhere without the user present.

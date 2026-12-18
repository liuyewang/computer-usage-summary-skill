# Computer Usage Summary Checkpoint

## Authority and implementation snapshot (2026-11-10)

- Rules: [AGENTS.md](../../../AGENTS.md); checks and regression lessons: [CONTRIBUTING.md](../../../CONTRIBUTING.md).
- Historical [design](../specs/2026-11-08-computer-usage-summary-optimization-design.md) and [plan](../plans/2026-11-10-computer-usage-summary-optimization.md) preserve evidence; they do not grant future publishing authority.
- Refactor completed in `154523a`; v0.3.0 metadata in `a66278c`; publication checkpoint in `da7b7a0`.
- Baseline 8 tests; final 15 tests, compilation, Ruff, and diff checks passed on November 10. Live CLI returned current-device activity after stale-bucket selection was fixed. Multi-day output included `TOTAL` and complete browser groups in JSON.
- Host plugin validator was unavailable then; JSON/package checks were manual. Cross-session host loading was not verified.

## External snapshot — November 10, not refreshed on November 14

- Awesome Codex Plugins PR #693 was open with all checks passing; merge was not confirmed.
- ClawHub `@liuyewang/computer-usage-summary` v0.3.0 was staged with `clawscan` and `trufflehog` failed and retrying. Public release was not confirmed; scan download returned `Error: Scan results not found`.
- HOL/SkillsMP refresh after catalog merge was an expectation, not verified synchronization. skills.sh API returned 401; CLI discovery did not finish. LobeHub/Cursor Directory were not resubmitted.
- Before resuming publication, read current PR/release receipts and source versions; do not repeat uploads solely because a prior call had no output.

## Documentation maintenance — 2026-11-14

- Scope: reduce stale/repeated rules, retain privacy/compatibility/publication boundaries, and expose actionable bug lessons. Documentation only; no business change, deployment, payment, automation, or external mutation.
- Ownership: this chat maintains this checkpoint; initial Git status was clean at `da7b7a0`, with no repository collaboration lock found. Preserve subsequent unrelated changes.
- First principles: common rules at the user-level entrypoint, project constraints in a short root entry, reusable lessons in existing contributor documentation, dated status here.
- Adversarial verdict: **存活** — preserve historical plans/evidence; do not treat old tests or registry snapshots as current facts, or local rule edits as proof of host/cross-session loading.
- Backup: pre-edit contributor/privacy/checkpoint/local-ledger copies in `/tmp/computer-usage-rules-20261114.5MQLzs` (temporary, not durable storage); tracked originals also remain in Git `da7b7a0`. No root AGENTS existed before this pass.
- Changes: root rule entry added; contributor guide contains module-keyed regression lessons and compact checks; privacy wording separates saving from sharing; stale commit/push next steps replaced and old external expectations qualified. Historical design/plan and security policy unchanged.
- Size and verification: final evidence below. No source code or skill instructions changed; external refresh was not required for this documentation-only pass.
- Next: review/commit documentation only if requested; refresh PR #693 and exact ClawHub v0.3.0 state before future publication work.

### Final evidence

- Line counts before → after: root AGENTS absent → 7; CONTRIBUTING 31 → 47 (adds reusable lessons); PRIVACY 23 → 23; this checkpoint 63 → 34. Net 117 → 111 lines; byte size increases because lessons add actionable detail. SECURITY (9 lines), historical spec/plan, and executable skill remain unchanged.
- Validation: all 15 existing unit tests passed on November 14; the argparse error printed by the invalid-threshold test is expected. `git diff --check` and referenced-file checks passed. Rules loaded for this chat by explicit reading; new-chat discovery and other-device coverage are untested.
- Publication: these documentation edits are uncommitted/unpushed; no deployment or registry mutation performed. External statuses above remain historical, not current verification.
- Ignored local SDD ledger: 45 → 50 lines, adding an archive/pointer notice rather than repeating current status; intermediate evidence preserved. Byte size increased with new lessons and the root entry; no claim of overall token reduction. Backup location above is local-only.

## Automatic evolution adoption — 2026-12-06

- Trigger/source: user's December 6 cross-project instruction and global PROJECT-EVOLUTION v1; this is the main record for this maintenance, not the private activity-report scratch record.
- Scope/owner: current chat maintains project rules and this record at the registered root; main at `4a276ad`. No Git submodule or repository collaboration lock found. Pre-existing CONTRIBUTING, PRIVACY and this checkpoint edits are preserved and excluded from this round's rule-only commit.
- Before/after: no project-specific evolution section → five concise rules in AGENTS, using existing CONTRIBUTING lessons and this checkpoint rather than a new scheduler or knowledge store. Code, dependencies, workflow configuration and activity data are unchanged.
- First principles/verdict: **存活** — evidence-driven maintenance at authorized execution points is sufficient; a daemon would add cost and access beyond this task. If historical coverage is incomplete, investigate bucket boundaries rather than claim completeness; if scans are pending, read receipts rather than republish; if concurrent edits overlap, retain the work and isolate this round's patch instead of broad staging.
- Existing mechanisms: Test is configured on push/pull_request with compileall and unittest (3 OS × Python 3.9/3.12); HOL scanner on main/master push/PR. Neither contains schedule/cron. No new timed trigger was added; desktop/global schedules were not audited or claimed. Config presence is not recent-run evidence.
- Project examples: `source.py` selects the latest bucket per type, which does not establish historical cross-device completeness; `models.py` browser-name matching may omit unfamiliar browsers. Future authorized data/implementation tasks check those boundaries using synthetic fixtures before proposing changes. No new real data was queried this round and no code fix is claimed.
- Verification plan: diff/relative-link checks, synthetic tests, and isolated staging of AGENTS only; inspect remote commit after push. New-context host loading and unattended behavior remain unverified.
- Recovery: pre-edit copies at `/tmp/computer-usage-evolution-20261206.tdcfjy`; tracked baseline `4a276ad`. Restore only this round's rule block if needed, never reset the dirty worktree. Continue at this section and recheck Git/external receipts before future work.
- Final verification: all 15 synthetic unittest cases passed (invalid-threshold argparse stderr is expected); `git diff --check` and referenced-path checks passed. Only AGENTS was committed as `aca5741` and pushed to origin/main; remote main and local HEAD both read back `aca5741e51a184e867f87c140cc4c61563618c29`. Worktree remains at the registered root on main, ahead/behind local main 0/0; no separate merge was needed. Staged files and untracked files: none; the three pre-existing tracked document edits remain (including this record's new section). No activity API, external model, browser, Feishu or publication call occurred in this maintenance.
- Remaining/next: this checkpoint stays local due pre-existing overlapping edits; CONTRIBUTING and PRIVACY are likewise preserved. New-chat rule loading and latest remote CI results are unverified. External catalog state remains the dated November snapshot above, not reverified. On resumption read this section and actual Git/CI receipts, not the historical snapshot.

## Synthetic overlap regression — 2026-12-12

- Trigger/source: user's project implementation request via the global coordinator; local prompt reference `/Users/guan/Documents/ChatGPT/Codex全局任务/project-records/2026-12-12-poteto-prompts.md`. Goal: trustworthy interval statistics with synthetic data only, not a scheduler, release or real-data collection.
- Baseline/ownership: registered root, main at `aca5741`; no submodule or repository lock found. Existing CONTRIBUTING, PRIVACY and checkpoint changes are preserved. Reused public `summarize_period`, `aggregate_browser_pages` and render seams already exercised by the suite; no new dependencies or public interfaces.
- Reproduction: two 60-second observations of the same browser/title starting 30 seconds apart; 90 seconds not-afk coverage. Existing total was 90 seconds, but app/page/category/timeline each reported 120. New `test_overlapping_same_page_is_counted_once_in_all_aggregates` failed with `120.0 != 90.0` before the fix. Probe showed two normalized windows and one active interval; a single-window control reported 60. This rules out duplicated AFK intervals and renderer-only errors for this example.
- Minimal adjustment: `window_entries` now unions intervals grouped by app and normalized title instead of deduplicating only equal start timestamps. All downstream reports reuse that normalization. Same input now yields 90 seconds in every aggregate; session count remains one. Adjacent identical observations can become one timeline row; separate visits across gaps remain separate. No arbitrary attribution is made for conflicting titles/apps.
- Validation: baseline 15 tests passed; after fix 18 tests passed, including existing separate browser sessions and new cross-midnight/AFK/missing-coverage cases, reversed input and duplicates. Boundary example yields active 90, away 30, coverage 120, untracked 86280 seconds. Compileall and diff checks passed. Invalid-threshold argparse stderr is expected, not a test failure.
- Privacy check: synthetic URL/token canaries disappear from timeline output in Markdown/CSV/TSV; apps/daily tables exclude ordinary title canaries. This does NOT promise anonymization of all titles: default browser/timeline/JSON may retain non-URL private text under the existing local-only contract. No real ActivityWatch, Feishu, browser, model or GSC request was made.
- Limits/review: conflicting app/title overlaps may still inflate attributed totals; historical bucket coverage and complete sensitive-text redaction remain unverified. This narrow union does not resolve those distinct policy choices. No performance multiplier, code-halving or deployed effect is claimed. Existing CI will run these regressions on future push/PR; no workflow or timing change.
- Recovery/next: restore only `window_entries` to its `aca5741` version and remove the two overlap regression methods if deliberately reversing the behavior; retain unrelated work and optionally keep the independent privacy test. Recheck the failing fixture before any future attribution-policy change. Publication/registry refresh is outside this round.
- Git/final verification: implementation and three tests committed as `00465d54aece50006bfad882f8d75d056fe87f73`, pushed to origin/main and verified with `git ls-remote` returning the same hash. Ruff, compileall, 18 tests and diff checks passed. Registered worktree remains on main, relative to local main ahead/behind 0/0; changes are directly on main, no separate merge. Remaining tracked edits: CONTRIBUTING.md and PRIVACY.md (pre-existing), and this checkpoint (pre-existing edits plus this round's evidence); excluded from the scoped code commit. Staged and untracked files: none. Remote CI, registry publication and real-data correctness were not verified. If reverting after publication, use a scoped revert of `00465d5`, then rerun tests; never reset the dirty worktree.

### 2026-12-18 — free pilot

Published 5a49eb3 on main. Empty coverage no longer qualifies for the new optional success counter. Participation is off by default and requires user opt-in. No report content is sent. Synthetic tests only, 19 passing. GitHub Test and HOL scanner succeeded. Reinstalled via skills CLI and compared the package. skills.sh page displayed the new notice. ClawHub 0.3.1 was submitted and still pending checks. Recheck exact version before retrying. Revert only this commit for rollback, preserving unrelated local documentation changes.

### 2026-12-18 — Local daily review integration

User requested bounded ActivityWatch queries and optional daily review features from Daily Computer Review. Baseline 5a49eb3, 19 tests passing. Preserve existing local documentation edits. Plan: reproduce parameter mismatch, fix both event queries, add private single-day review and test imports, fallback and legacy outputs. Validate against local API in memory, without storing observations.

Result: both event calls now encode UTC start/end. The previous starttime/endtime pair failed the new request assertion and returned out-of-range history on this Mac. Rechecked a bounded hour and compared a direct day with the same day clipped from three days. All summary fields matched. Recheck parameter handling on API changes. Latest-bucket selection is unchanged.

Single-day --review runs through the existing wrapper. Screen Time excess is a separate comparison because device/app aliases and uncovered intervals cannot be disambiguated from totals. Imported evidence has no duration. A second failing test exposed false matches outside active coverage and now passes. Exclusions preserve aggregate AFK time. No automatic Git, chat or protected database access. Free text and invisible domains cannot be reliably redacted. Review inputs tested with synthetic data only.

Validation: 25 tests passed on macOS Python 3.9, 3.12, 3.14 and 3.15. Ruff, compileall and diff checks passed. Local installed entry rendered JSON and Markdown for three sample dates in memory. No real records saved. No remote CI, publication or separate session discovery checked. Use the original command without --review for ordinary reporting. For full rollback reverse only this round's wrapper CLI, source, SKILL, README and test edits, remove the new review module/test and this entry, retaining unrelated edits. Keep the query fix if only disabling review.

### 2026-12-18 — App classification and project review

User requested project attribution, app recognition and Git synchronization. Keep project inputs opt-in and match only direct foreground evidence. Verify ambiguity, privacy, active intervals, work across days and missing data before syncing main.

Completed cc97eb525f76b65fbe69788401bf0f4d207b5a48 on main, pushed and read back identical origin/main. Includes bounded queries and review from the preceding entry. New tool categories identify AI and browsing without assigning a task. Optional local projects use unique active title matches, approved aliases and exact thread-index matches. Session counts, dated heading references and HEAD commit IDs are separate evidence. Unknown time remains unassigned. Local sample reconciled within rounding; no activity data or private configuration retained. Recheck title ambiguity, format changes and workspace aliases when switching environments. Regression tests caught AI misclassification and macOS path alias mismatch. Local 29 tests passed on Python 3.9/3.12/3.14/3.15, Ruff and compileall passed. GitHub Test 50214182644 all six jobs passed, HOL 50214182553 and Pages 50214180762 succeeded. No marketplace update. To roll back the combined change use a scoped revert of cc97eb5 with authorization. Preserve local CONTRIBUTING, PRIVACY and checkpoint edits.

### 2026-12-18 — Review analytics

Requested P0 and P1 integration. Baseline cc97eb5. Plan: bounded same-device history and health checks, active-only segments and compressed timeline, independent AI evidence, range comparisons and project provenance. Verify synthetic boundaries, real prior-day reconciliation and CI. Keep private data and the independent Feishu workflow outside this change.

Implemented and synchronized 3ba983a on main. Review mode selects same-host data plus explicitly supplied previous names, reports health and separates uncovered gaps from away. Active-only blocks and A-B-A returns preserve chronology. Calendar and provenance reports exclude missing/unfinished days from averages. AI overlap requires completed task timestamps with a contemporaneous same-project commit in the clipped day. It cannot measure compute time, cause or authorship. Recheck if session schema or watcher identity changes. Legacy table selection unchanged.

41 tests passed on local Python 3.9, 3.12, 3.14 and 3.15. Ruff, compileall, diff check, installed daily JSON/Markdown, week/month, two-day history and downstream evidence-reader compatibility passed. Prior-day active totals and project attribution reconciled in memory. No real logs, aliases or personal reports saved. Remote main readback matched. GitHub Test 50215520617, HOL 50215520457 and Pages 50215518650 succeeded. No external workbook or marketplace changes. Restore via scoped revert of 3ba983a if authorized. Preserve local documentation changes.

### 2026-12-18 — Single Skill and optional Feishu

User requested one active review Skill, with Feishu upload disabled unless opted in. Baseline 3ba983a. Preserve separate legacy source and private work. Plan: disabled local extension, strict daily review projection, target and preview checks, simulated write/readback and reversible profile migration. Acceptance: a summary never contacts Feishu, opt-in alone never uploads, off/disable blocks even a previously approved preview, and only the canonical Skill is discovered for review.

Completed f48890b on main and verified identical origin/main. The Hermes daily review profile now shares the Codex Skill directory and has no separate today-review entry. Verified via a fresh Hermes list and skill_view, including the linked Feishu guide, and ran a prior-day local review from the resolved entry. No shared gateway restart, no live chat or Feishu write. Private profile backup single-review-20261218-112113 contains original profile files and legacy-months.json. To roll back, restore those files to their original profile-relative locations and the private monthly file to the former runtime location only if intentionally restoring the legacy write workflow. Keep the new extension off. Revert f48890b separately if authorized. No legacy repository source changed.

48 tests passed locally on 3.9/3.12/3.14/3.15 including seven offline consent and writer tests. Ruff, compile and diff checks passed. Extension status disabled. GitHub HOL 50216675982 and Pages 50216673354 succeeded. Test 50216675931 had five successful jobs and one queued macOS 3.12 job at last check. Check that run before claiming all remote jobs passed. Existing local CONTRIBUTING, PRIVACY and checkpoint changes remain outside the scoped commit.

### 2026-12-18 — Local repository relocation

Moved the complete checkout to Documents/ChatGPT/自建的skill/computer-usage-summary-skill. Codex and Hermes point directly to the Skill within that checkout. The former Documents/Codex path is a compatibility symlink for existing callers and the virtual environment. Before this note, Git HEAD and both diffs matched byte-for-byte. Verified 48 local tests, fresh Hermes skill_view, Feishu disabled, and origin/main f48890b. No remote change. For rollback first confirm the original path is still just the compatibility symlink, then move the checkout back and restore both pointers (Hermes config backup review-move-20261218-112703). Recheck older callers before retiring the symlink.

Reference follow-up: e272da5 aligned README and plugin metadata with opt-in export and calendar reports. Verified origin/main, 48 local tests and fresh Hermes discovery. Local verification guide and the former host project's routing now point to the current checkout and Skill. Backup review-refs-20261218-112847. Archived evidence and retired writer source retain historical paths. Keep the compatibility link until those callers are retired.

### 2026-12-18 — Restore continuity in the unified review

Reproduced empty project attribution in a bare review. User requests a private default keyword table, read-only history, ledger granularity, a configurable review timezone and a consent-preserving daily backfill workflow. No unattended writes, auth, OS clock changes or legacy commits. Verify locally with fixtures and prior records, never save real activity data in this repository.

Decision A implemented in the unified Skill. Daily and range reviews share the 11-column projection with offline drafts. Labels derive from local keyword matches. History separates sightings from activity. Isolated short blocks stay in totals. A regression test reproduced incorrect category weighting when matched seconds differed from active seconds. Fixed and checked with 53 tests on Python 3.9, 3.12, 3.14 and 3.15, Ruff and a local comparison of 11 daily versus range drafts. No remote changes. The last six columns are provisional pending comparison with a live reference tab. Verify the profile in its own Hermes environment and require the user's login, opt-in and per-day approval. Rollback by restoring only this change's hunks and moving aside the private projects configuration. Preserve earlier edits and month mappings.

GitHub sync verified for 891876e on main. Tested the staged snapshot with an isolated home on four Python versions. Private settings and unrelated edits excluded. Live sheet verification deferred until user activation.

# Maintaining this skill locally

The user's copy lives at `~/Documents/ChatGPT/自建的skill/computer-usage-summary-skill` (skill dir `skills/computer-usage-summary`, symlinked at `~/.codex/skills/computer-usage-summary`). Private config is `~/.config/computer-usage-summary/` (`months.json`, `projects.json`, `feishu.json`). Keep real workbook links, term lists and credentials out of the repo.

## Checks before claiming done

- Run the suite from the repo root with the system interpreter: `python3 -m unittest discover -s tests` (pytest is not installed system-wide). Also run `python3 scripts/activitywatch_summary.py --review --date YYYY-MM-DD --format json | python3 scripts/feishu.py draft` and eyeball the 11-column rows.
- Every ledger change alters `rows_for()` output and therefore the Feishu preview confirm hash. Regenerate all day previews after the code change; never reuse a confirm token produced before it.
- After tests pass, `git add -A && git commit` and `git push origin main` (github.com/liuyewang/computer-usage-summary-skill) — the user expects the skill repo synced after verified changes.
- The effective working span must subtract consecutive breaks >2400 s (≥40 min) before computing the active share; a raw first-to-last span puts overnight sleep in the denominator (same day reads 36% raw vs 88% effective).
- Feishu writes need `python3 scripts/feishu.py status` = enabled and a valid user identity (`lark-cli --profile <p> auth status` → `identities.user.tokenStatus: valid`). Token lifetime is short; when expired, start the device flow (see the feishu-lark-cli skill) rather than retrying the upload.

## Review config keys (`projects.json` / `--config`)

- Known keys: `timezone`, `project_terms`, `project_aliases`, `matter_summary`, `deny_apps`, `deny_domains`. `review._policy()` raises `Unknown review config field` for anything else.
- A new key must be popped before `_policy()` in **both** `review.build_review` and `keywords.history` (history re-reads the config and calls `_policy`). Missing the second one breaks `--history --keyword` for any user whose config contains the new key.
- `matter_summary` is boolean-checked and opt-in. It adds `matter` (≤20 chars) and `matter_seconds` per block, derived locally from sanitized titles; never send raw titles through. Anything stored in `matter` must pass `ledger.label()`: allowed characters are `[\w\u4e00-\u9fff ()（）\-、·]`, the first char must be a letter/CJK/underscore, and the value must not start with `=+-@`, otherwise `rows_for()` raises "Use short plain project labels…". Strip leading parentheses/bullets in the gist generator.
- `matter` should be dropped for hidden (`[已隐藏]`), URL-like (`[URL omitted]`), generic page titles (新标签页, 登录, 简单问答, 小程序, 全局, 询问, 账号信息) and pure app names; otherwise the 事项 column degrades into noise. Two-character gists are dropped except the whitelist 热榜 and 映稿 (see `test_matter_gist_filters_noise`). A project prefix (`项目：事项`) is added only when exactly one project matched the block — with two matched projects the prefix would misattribute the gist.

## Test isolation

- `tests/test_review.py` `setUp` patches `pathlib.Path.home` to a temp folder. Without that, the real `~/.config/computer-usage-summary/projects.json` (timezone, project_terms, matter_summary) leaks into fixtures and privacy assertions break (e.g. a fixture title surfacing as `matter`). Any new test that may read private config needs the same isolation.
- `test_feishu.test_changed_report_or_destination` increments `patterns.switches` and expects the confirm hash to change. Keep the switch count referenced inside the ledger conclusions; dropping it makes stale-confirm protection look broken.
- When picking the second item for a conclusion, compare the gist core (`matter`, or the 事项 text without the `项目：` prefix) — otherwise the same task with a project prefix prints twice.

## Attribution tuning

- Coverage = `sum(title_projects[].foreground_seconds) / active_seconds`; the ledger prints it in the `归因覆盖` row (唯一匹配 / 未匹配) and range JSON has `title_projects` per day.
- Before adding a term, list unmatched minutes by app + title from the raw window events; terms match case-insensitively with ASCII word boundaries. Never add generic words (竞品, 公众号, 小红书) to a product project's terms — they match unrelated browsing. Platform or side lines can become their own labels when the user agrees (Upwork, Reddit 运营, Waffo Pancake); a bare generic title like 「分析竞品」 stays unattributed rather than guessed into a product.
- Report matched and unmatched minutes together so coverage is not mistaken for full attribution.
- For "从何时开始做 X", use `--history --keyword "X"` (first_seen / first_active / first_5min_day) and corroborate with `git log --reverse` on the project folder; zero-minute hits are browsing, not work.

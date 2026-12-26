# Privacy

All analysis and output happen on this machine. Nothing is uploaded to any
server; there is no telemetry and no third-party request. The only network
calls are the local ActivityWatch API at `127.0.0.1:5600` and, only after you
enable it yourself, lark-cli writing the Feishu sheet you previewed and
confirmed. Reports stay local to the current conversation. Saving a file
requires an explicit export request; this does not authorize uploading,
syncing, or sharing that file, which require separate explicit permission.

分析与输出都在本机完成，不上传任何服务器、无遥测、无第三方请求；唯一的联网是本机 127.0.0.1 的 ActivityWatch API，以及你本人开启后 lark-cli 写入你预览确认的飞书表；表内包含清洗后的标题摘要（≤30 字）、主应用名、派生活动标签与项目标签；含网址/令牌/登录等敏感词的标题显示为 [已隐藏]；原始窗口标题与完整 URL 不原样导出。

The default report includes cleaned window-title summaries (≤30 characters)
after removing URLs, redacting sensitive words and truncating long text.
Titles can still contain sensitive context. Use the `apps` or `daily` table
when titles are unnecessary, and review timeline or browser-page output before
sharing it.

The skill does not install browser extensions, enable `aw-sync`, parse private
Screen Time databases, or infer historical usage from process uptime or macOS
system logs.

Browser reporting covers foreground window titles only. It does not read
browser history, background tabs, synced browser data, or complete URLs.

The project landing page has no analytics script, tracking pixel, or email
form. Design-partner conversations happen through GitHub Discussions and must
not include raw ActivityWatch exports, titles, URLs, account names, or local
paths.

## Optional local Orca task store

Only when the private config sets `orca_tasks.enabled: true`, the skill opens the configured local Orca task database (`~/Library/Application Support/orca/orchestration.db` by default) read-only (`mode=ro`, `PRAGMA query_only=ON`) and reads each task's title, `created_at` and `completed_at` solely to map Orca foreground minutes to project labels. Task titles are held in memory for keyword matching and are never written into reports, ledgers, Feishu sheets, JSON output or any file; only derived project labels and minutes leave the module. Only when the user explicitly adds `orca_tasks.show_tasks: true` does the local daily review list that day's task rows (local time span, status, sanitized title) and add an `orca_tasks` array to the local JSON; titles still never go to the Feishu sheet. The database is never written to, copied into the repository or attached to a report, and unreadable or changed stores fall back to title attribution with a warning.

## Optional Screen Time trial (macOS)

Only after the user grants Full Disk Access and explicitly runs `--trial`, the skill reads app-usage rows (bundle identifier, start, end) from the local Screen Time store `~/Library/Application Support/Knowledge/knowledgeC.db`, opened read-only. It outputs per-app minutes and segment counts with installed app names; window titles, URLs and databases content are not exported. The trial never writes to that database and its totals are kept separate from ActivityWatch figures.

## Optional Feishu Sheets

Saving a file grants no upload permission. The separate Feishu export
requires interactive user opt-in plus approval of each preview. Only the
daily date, cutoff, time blocks, each row's cleaned title summary (≤30
characters), dominant foreground app name, totals, switch counts, derived
activity and project labels, matched minutes and derived review tips go to the
selected workbook. Titles containing URLs, tokens, login prompts, passwords or
other sensitive words display as [已隐藏] (URL-like titles as [URL omitted]);
raw window titles and full URLs are never exported verbatim. Readers of that
workbook can see these values. Preview requests sheet metadata. Disable stops
this extension on the local account without deleting remote sheets or revoking
CLI access.
See the [controls and data scope](skills/computer-usage-summary/references/feishu.md).

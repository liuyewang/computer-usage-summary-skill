# Privacy

This skill reads ActivityWatch only through its loopback API at
`127.0.0.1:5600`. Reports stay local to the current conversation. Saving a file
requires an explicit export request; this does not authorize uploading,
syncing, or sharing that file, which require separate explicit permission.

The default report includes sanitized window titles after removing URLs and
truncating long text. Titles can still contain sensitive context. Use the
`apps` or `daily` table when titles are unnecessary, and review timeline or
browser-page output before sharing it.

The skill does not install browser extensions, enable `aw-sync`, parse private
Screen Time databases, or infer historical usage from process uptime or macOS
system logs.

Browser reporting covers foreground window titles only. It does not read
browser history, background tabs, synced browser data, or complete URLs.

The project landing page has no analytics script, tracking pixel, or email
form. Design-partner conversations happen through GitHub Discussions and must
not include raw ActivityWatch exports, titles, URLs, account names, or local
paths.

## Optional Screen Time trial (macOS)

Only after the user grants Full Disk Access and explicitly runs `--trial`, the skill reads app-usage rows (bundle identifier, start, end) from the local Screen Time store `~/Library/Application Support/Knowledge/knowledgeC.db`, opened read-only. It outputs per-app minutes and segment counts with installed app names; window titles, URLs and databases content are not exported. The trial never writes to that database and its totals are kept separate from ActivityWatch figures.

## Optional Feishu Sheets

Saving a file grants no upload permission. The separate Feishu export
requires interactive user opt-in plus approval of each preview. Only the
daily date, cutoff, time blocks, totals, switch counts, activity categories,
configured project labels, matched minutes and derived review tips go to
the selected workbook. Raw window titles and URLs are excluded; when the private config sets `matter_summary`, the 事项 column carries a locally derived ≤20-character gist (hidden, URL-like and generic titles dropped). Readers of that workbook can see these
values. Preview requests sheet metadata. Disable stops this extension on
the local account without deleting remote sheets or revoking CLI access.
See the [controls and data scope](skills/computer-usage-summary/references/feishu.md).

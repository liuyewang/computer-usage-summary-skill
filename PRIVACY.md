# Privacy

Local ActivityWatch analysis has no telemetry. Host chat may transmit results. Optional Feishu preview reads workbook metadata. Each new sheet needs interactive approval of its exact contents and destination. Apps and project labels can be sensitive. Window titles and topic text stay out of sheets.

默认仅访问本机 ActivityWatch，无遥测。宿主对话可能上传内容。飞书需本人开启，预览读取目标元数据，写入前逐页核对目标和全部单元格并在终端确认。应用名和项目标签可能敏感，窗口标题和事项摘要不上表。

Scripts query only 127.0.0.1:5600 directly for ActivityWatch. Reports reveal routines and projects. Redaction is heuristic. Default exports hide window titles regardless of visit duration. With explicit --include-titles, detailed JSON can include untrusted titles for every group, including visits below the display threshold in the overall and daily data. Private matter_summary or browser_topics settings allow local title-derived summaries. Avoid synced output folders. Saving does not authorize sharing.

Optional sources require specific permission. Private config can enable read-only Orca task/worker and Codex thread/turn metadata, including timestamps, names, paths and project matching. show_tasks permits local sanitized task titles. Project reviews can read selected local Git history, progress and session metadata. Screen Time trial reads app intervals only. Diagnostics may check configured stores. No automatic setup or service changes.

Feishu is off by default. Enabling stores a local path, digest, consent version and nonce. The user-installed CLI handles credentials, metadata, one approved new tab and readback. Workbook readers see the approved data. Disabling removes local consent only. See [controls and data scope](skills/computer-usage-summary/references/feishu.md).

# 安装、自检与定时（本机指南）

## 一条命令自检

```bash
python3 scripts/activitywatch_summary.py --doctor
python3 scripts/activitywatch_summary.py --doctor --format json
```

检查项：ActivityWatch.app 是否存在、本机 `http://127.0.0.1:5600/api/0` 是否可达、当前主机的 window / AFK 桶是否齐全、两个桶最新事件是否在 10 分钟内、Screen Time 数据库是否可读（只探测存在与权限，不读内容）。有 `fail` 项时退出码为 1，并打印「下一步」命令；不会自动安装、自动重启或修改权限。

首次使用、覆盖率为 0、或用户问「监测器在跑吗」时先跑它。

## 全新安装（macOS）

```bash
brew install --cask activitywatch   # 或从 https://activitywatch.net 下载官方包
open -a ActivityWatch
```

1. 系统设置 → 隐私与安全性 → 辅助功能：允许 ActivityWatch（窗口标题采集需要）。
2. 确认菜单栏出现 ActivityWatch，window watcher 与 AFK watcher 正在运行；只开这两个。
3. 等 2 分钟后运行 `--doctor`，看到 `结论：OK，正在记录` 再开始复盘。
4. 登录项中启用 ActivityWatch（重启后自动采集）。

## 其他系统（Windows / Linux）

- 从 https://activitywatch.net 下载对应系统的安装包（官方 releases），启动后确认 window 与 AFK 两个 watcher 在运行。
- 自检同样用 `python3 scripts/activitywatch_summary.py --doctor`，会按平台给出提示；`--trial`（Screen Time）只支持 macOS。
- Linux 需要图形桌面会话；Wayland 下窗口标题采集可能受限。遇到问题先跑 `--doctor`，再换 `--table apps` 看是否只有 App 级数据。

## 每日 / 每周本地定时（只生成文件，不上传）

Agent 不会也不能自动向飞书写表（规则「不要后台定时上传」）。要每天醒来就有报告，可由用户本人添加本地 launchd 任务，把 Markdown 写到固定目录：

```bash
# ~/Library/LaunchAgents/local.computer-usage-summary.daily.plist
# 关键内容：
#   ProgramArguments: /usr/bin/python3 <skill>/scripts/activitywatch_summary.py --review --date today --output "<dir>/today.md"
#   StartCalendarInterval: 23:45
```

每周同理，把参数换成 `--review --period week --output "<dir>/week.md"`。产物只在本机磁盘，分享与上传永远由用户单独决定。

## Screen Time 试用模式（已可用，需完全磁盘访问权限）

```bash
python3 scripts/activitywatch_summary.py --trial --date 2026-12-17
python3 scripts/activitywatch_summary.py --trial --date today --format json
```

- 只读打开 `~/Library/Application Support/Knowledge/knowledgeC.db` 的 `/app/usage` 流（bundle id + 起止时间），输出 App 级分钟与记录段，App 名从已安装应用 Info.plist 解析。
- 权限：TCC 把「完全磁盘访问权限」记在实际打开文件的进程身份上。Hermes gateway 由 launchd（`~/Library/LaunchAgents/ai.hermes.gateway.plist`）经 `/usr/bin/osascript` → `~/.hermes/tools/python-…/bin/python3` 拉起，不在终端 App 里；只给「终端」授权不会生效。把 gateway 实际使用的那个 python 可执行文件（必要时再加 `/usr/bin/osascript`）加入 系统设置 → 隐私与安全性 → 完全磁盘访问权限，再用 `--doctor` 的 screentime 行确认是否变成「可读」。
- 完整性对照思路：ZOBJECT 的 Z* 时间是 Cocoa 秒（2001-01-01 UTC 起），按本地日切分区间后按 App 求和，与同一天 ActivityWatch 的活跃分钟和 top app 对比应在同一量级（约 ±3%）；差得多就先当试用数据不可信。`/app/usage` 的历史通常只从近几周开始，早于此的日期没有试用数据。
- 局限：只有 App 级，无窗口标题、无 AFK、无切换次数、无项目归因；数据完整度依赖系统记录。不能当完整复盘，只能当免安装试用预览；`--doctor` 的 screentime 行会报告是否可读。

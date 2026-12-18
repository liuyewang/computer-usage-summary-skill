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

## 每日 / 每周本地定时（只生成文件，不上传）

Agent 不会也不能自动向飞书写表（规则「不要后台定时上传」）。要每天醒来就有报告，可由用户本人添加本地 launchd 任务，把 Markdown 写到固定目录：

```bash
# ~/Library/LaunchAgents/local.computer-usage-summary.daily.plist
# 关键内容：
#   ProgramArguments: /usr/bin/python3 <skill>/scripts/activitywatch_summary.py --review --date today --output "<dir>/today.md"
#   StartCalendarInterval: 23:45
```

每周同理，把参数换成 `--review --period week --output "<dir>/week.md"`。产物只在本机磁盘，分享与上传永远由用户单独决定。

## Screen Time 试用模式（未启用）

- 2026-12-18 本机只读探测：`~/Library/Application Support/Knowledge/knowledgeC.db` 存在（约 10 MB），但目录报 `Operation not permitted`，需要「完全磁盘访问权限」才能读。
- 这条路线只作为「免安装试用」候选：推测只能得到 App 级使用分钟（无窗口标题、无 AFK、无切换次数），不能替代 ActivityWatch 的完整复盘。未取得用户明确授权前不要开启，也不要解析该数据库。
- 若要推进：用户先在 系统设置 → 隐私与安全性 → 完全磁盘访问权限 中授权运行本 skill 的终端，再评估字段与数据完整性。

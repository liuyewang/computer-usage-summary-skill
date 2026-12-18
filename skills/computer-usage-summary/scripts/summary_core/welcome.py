"""First-run onboarding card: what this skill does, how to start, what to ask."""

TEXT = """电脑使用复盘 · 上手卡片

能做什么
- 总结今天 / 本周 / 本月：主要时间投入、活跃占比、长离开时段、明天优先事项
- 按项目看投入：用窗口标题里的关键词归到你的项目（可配置词表）
- 隐私：所有活动数据只在本机处理；可选的飞书写表需要你逐次确认

三步开始
1. 有 ActivityWatch 就直接说「总结今天」；没有就先装：
   macOS: brew install --cask activitywatch   其他系统: https://activitywatch.net
2. 运行自检，看到「结论：OK，正在记录」再复盘：
   python3 scripts/activitywatch_summary.py --doctor
3. 直接问：
   「总结一下我今天做了什么」
   「帮我生成本周的电脑使用复盘」
   「看看这个月我的时间都花在哪些项目上」
   「我是从什么时候开始做 X 的？」

想更准（可选）
- 项目词表：~/.config/computer-usage-summary/projects.json 的 project_terms
- 飞书日报：说「写到飞书表」，先预览、你确认后才写（默认关闭）
- 不想装 ActivityWatch（macOS）：--trial 读取系统屏幕使用时间，需要「完全磁盘访问权限」，只有 App 级分钟

卡住了
- 采集异常：说「活动记录正常吗」或跑 --doctor，会给出下一步命令
- 结果不对：直接说哪里不对（例如「把 X 归到 Y 项目」），会调整词表或重新生成
"""


def render():
    return TEXT


def run(args):
    text = render()
    output = getattr(args, "output", None)
    if output:
        with open(output, "w", encoding="utf-8") as handle:
            handle.write(text)
    else:
        print(text, end="")
    return 0

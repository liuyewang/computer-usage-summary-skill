"""First-run onboarding card: what this skill does, how to start, what to ask."""

TEXT = """电脑使用复盘 · 上手卡片

能做什么
- 总结今天 / 本周 / 本月：主要时间投入、活跃占比、长离开时段、明天优先事项
- 按项目看投入：用窗口标题里的关键词归到你的项目（可配词表）
- 隐私：活动数据只在本机处理；飞书写表可选，且每次都要你确认

第一次用，按这个顺序
1. 先问一句：「活动记录正常吗」——我会检查采集和权限，告诉你缺什么、怎么补
2. 还没装 ActivityWatch？macOS 可以在终端跑：brew install --cask activitywatch
   （其他系统去 https://activitywatch.net 下载）；启动后系统会请求「辅助功能」权限，允许即可
3. 可以开始了，直接问：
   「总结一下我今天做了什么」
   「帮我生成本周的电脑使用复盘」
   「看看这个月我的时间都花在哪些项目上」
   「我是从什么时候开始做 X 的？」

想更准（可选）
- 项目词表：告诉我「把 X 归到 Y 项目」，我会帮你记进配置
- 飞书日报：说「写到飞书表」，先给你看预览、你确认了才写
- 不想装 ActivityWatch（仅 macOS）：说「先用系统屏幕使用时间试试」，
  需要给运行 AI 客户端的程序开「完全磁盘访问权限」，结果是 App 级粗版

卡住了 / 结果不对
- 采集异常：说「活动记录正常吗」
- 结果不对：直接说哪里不对（例如「把 X 归到 Y 项目」），我会修正或重新生成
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

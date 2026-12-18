"""Shared private review ledger and optional daily sheet projection."""

import datetime as dt
import math
import re
from collections import Counter

from .models import format_duration

HEADERS = [
    "时段",
    "事项",
    "时长（分钟）",
    "判定",
    "证据",
    "活跃（分钟）",
    "切换次数",
    "匹配项目",
    "活动类型",
    "数据来源",
    "备注",
]
TYPES = {
    "ai_assistant": "AI 工具",
    "browsing": "网页浏览",
    "communication": "沟通",
    "email": "邮件",
    "research": "资料查阅",
    "development": "开发工具",
    "creative": "内容制作",
    "system": "系统操作",
    "other": "前台操作",
}


def duration(value):
    if (
        type(value) not in (int, float)
        or not math.isfinite(value)
        or not 0 <= value <= 86400
    ):
        raise ValueError("Invalid duration")
    return format_duration(value)


def label(text):
    if not isinstance(text, str) or not re.fullmatch(
        r"[\w\u4e00-\u9fff][\w\u4e00-\u9fff ()（）-]{0,79}", text
    ):
        raise ValueError("Use short plain project labels without URLs or formulas")
    return text


def groups(report):
    day = dt.date.fromisoformat(report["date"])
    cutoff = dt.datetime.fromisoformat(report["cutoff"])
    if cutoff.tzinfo is None or day.isoformat() != report["date"]:
        raise ValueError("Invalid review date")
    start = dt.datetime.combine(day, dt.time.min, cutoff.tzinfo)
    if not start < cutoff <= start + dt.timedelta(days=1):
        raise ValueError("Invalid cutoff")
    previous = start
    result = []
    for block in report["patterns"]["blocks"]:
        a, b = (dt.datetime.fromisoformat(block[k]) for k in ("start", "end"))
        seconds = block["active_seconds"]
        duration(seconds)
        if (
            not previous <= a < b <= cutoff
            or seconds > (b - a).total_seconds() + 0.01
            or (b - a).total_seconds() > 3600
        ):
            raise ValueError("Invalid ledger boundaries")
        switches = block.get("switches", 0)
        if type(switches) is not int or switches < 0:
            raise ValueError("Invalid switch count")
        if (
            result
            and (a - previous).total_seconds() <= 60
            and (b - result[-1]["start"]).total_seconds() <= 3600
            and (
                (previous - result[-1]["start"]).total_seconds() < 300
                or (b - a).total_seconds() < 300
            )
        ):
            group = result[-1]
        else:
            group = {
                "start": a,
                "seconds": 0,
                "switches": 0,
                "projects": [],
                "types": Counter(),
                "title_seconds": Counter(),
            }
            result.append(group)
        group["end"] = b
        group["seconds"] += seconds
        group["switches"] += switches
        for name, matched in block.get("title_seconds", {}).items():
            duration(matched)
            group["title_seconds"][label(name)] += matched
        for name in block.get("projects", []):
            if name not in group["projects"]:
                group["projects"].append(label(name))
        group["types"][TYPES.get(block.get("category"), "前台操作")] += seconds
        previous = b
    return result


def rows_for(report):
    if report.get("available") is not True or report.get("days") is not None:
        raise ValueError("Expected one covered daily review")
    blocks = groups(report)
    p = report["patterns"]
    switches, returns = p["switches"], p["quick_returns"]
    if any(type(n) is not int or n < 0 for n in (switches, returns)):
        raise ValueError("Invalid activity counts")
    cutoff = dt.datetime.fromisoformat(report["cutoff"])
    rows = []

    def add(*values):
        rows.append(list(values) + [""] * (11 - len(values)))

    add("今日复盘", report["date"], "截止", cutoff.strftime("%m-%d %H:%M %z"))
    add("时间账单")
    add(*HEADERS)
    short = 0
    for block in blocks:
        a, b = block["start"], block["end"]
        if (b - a).total_seconds() < 300:
            short += block["seconds"]
            continue
        span = int(
            (
                b.replace(second=0, microsecond=0) - a.replace(second=0, microsecond=0)
            ).total_seconds()
            / 60
        )
        names = "、".join(block["projects"])
        evidence = "、".join(
            f"{k} {v / 60:.1f}分" for k, v in block["title_seconds"].most_common()
        )
        kind = block["types"].most_common(1)[0][0]
        when = (
            a.strftime("%H:%M")
            + "-"
            + ("24:00" if b.date() != a.date() else b.strftime("%H:%M"))
        )
        add(
            when,
            f"{names} · {kind}" if names else kind,
            str(span),
            "标题匹配" if names else "项目待确认",
            evidence or f"前台活跃 {duration(block['seconds'])}",
            f"{block['seconds'] / 60:.2f}",
            str(block["switches"]),
            names,
            kind,
            "ActivityWatch",
            "时段跨度含间歇",
        )
    active, away, unknown = (
        duration(report[k])
        for k in ("active_seconds", "afk_seconds", "untracked_seconds")
    )
    add("当日汇总", f"活跃 {active}", "", "离开 " + away, "未记录 " + unknown)
    add("短片段汇总", f"孤立不足 5 分钟的活跃时间 {duration(short)}，仅计入总量")
    if p.get("unresolved_seconds"):
        add(
            "前台缺口",
            f"冲突、隐藏或缺少前台记录的活跃时间 {duration(p['unresolved_seconds'])}",
        )
    items = report.get("title_projects", [])
    for item in items:
        label(item["project"])
        duration(item["foreground_seconds"])
    matched = "、".join(
        f"{r['project']} {r['foreground_seconds'] / 60:.1f}" for r in items
    )
    add("项目归因（标题匹配分钟）", matched or "未匹配")
    if items:
        total = sum(r["foreground_seconds"] for r in items)
        add(
            "归因覆盖",
            f"唯一匹配 {total / 60:.1f} 分钟，未匹配 {max(0, report['active_seconds'] - total) / 60:.1f} 分钟",
        )
    add("复盘结论")
    add(
        "1",
        f"记录到活跃 {active}，有 {unknown} 未覆盖。",
        "",
        "",
        "ActivityWatch 状态区间",
    )
    if items:
        best = items[0]
        add(
            "2",
            f"标题匹配最多的是 {best['project']}，共 {best['foreground_seconds'] / 60:.1f} 分钟。",
            "",
            "",
            "唯一匹配的活跃窗口",
        )
    else:
        add(
            "2",
            f"未识别到项目，记录到 {len(blocks)} 个前台时间块。",
            "",
            "",
            "项目词表和前台时间线",
        )
    add(
        "3",
        f"应用切换 {switches} 次，其中 30 秒内往返 {returns} 次。",
        "",
        "",
        "前台应用序列",
    )
    if blocks and switches:
        peak = max(blocks, key=lambda x: x["switches"])
        when = peak["start"].strftime("%H:%M") + "–" + peak["end"].strftime("%H:%M")
        add(
            "低效提示", f"{when} 切换 {peak['switches']} 次，可能含弹窗或协作，需核对。"
        )
        add("次日改进计划", f"试将 {when} 的同类操作集中处理，再比较切换数与任务结果。")
    else:
        add("低效提示", f"未记录 {unknown}，不能从缺口判断效率。")
        add("次日改进计划", f"先核对采集覆盖，再对照本日活跃 {active} 检查产出。")
    return rows


def markdown(rows):
    lines = [" ".join(c for c in row if c) for row in rows[:2]]
    lines.append("")
    for row in rows[2:]:
        lines.append("| " + " | ".join(row) + " |")
        if row == HEADERS:
            lines.append("| " + " | ".join(["---"] * len(row)) + " |")
    return "\n".join(lines)

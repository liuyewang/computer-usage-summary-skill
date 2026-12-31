import contextlib
import datetime as dt
import io
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(
    0,
    str(Path(__file__).resolve().parents[1] / "skills/computer-usage-summary/scripts"),
)
import feishu


class FeishuTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        root = Path(temp.name)
        self.config = root / "months.json"
        self.config.write_text(
            json.dumps(
                {
                    "months": {
                        "2025-02": {
                            "lark_profile": "example",
                            "workbook_url": "https://example.feishu.cn/sheets/Example123?sheet=ignored",
                        }
                    }
                }
            ),
            encoding="utf-8",
        )
        for patch in [
            mock.patch.object(feishu, "SETTING", root / "state.json"),
            mock.patch.object(feishu.subprocess, "run"),
        ]:
            self.addCleanup(patch.stop)
            self.run_cli = patch.start()
        self.report = {
            "date": "2025-02-03",
            "cutoff": "2025-02-04T00:00:00+08:00",
            "available": True,
            "active_seconds": 60,
            "afk_seconds": 0,
            "untracked_seconds": 86340,
            "patterns": {
                "switches": 5,
                "quick_returns": 1,
                "blocks": [
                    {
                        "start": "2025-02-03T10:00:00+08:00",
                        "end": "2025-02-03T10:01:00+08:00",
                        "active_seconds": 60,
                        "app_seconds": {"Code": 60},
                        "top_apps": ["Code"],
                    }
                ],
            },
            "evidence": [{"title": "=PRIVATE"}],
            "projects": [{"project": "PRIVATE"}],
            "timeline": [{"title": "PRIVATE"}],
        }
        self.meta = self.reply({"sheets": [{"sheet_name": "2月1"}]})

    @staticmethod
    def reply(data):
        return subprocess.CompletedProcess(
            [], 0, json.dumps({"ok": True, "data": data})
        )

    def enable(self, answer="YES"):
        with (
            mock.patch.object(sys.stdin, "isatty", return_value=True),
            mock.patch("builtins.input", return_value=answer),
            contextlib.redirect_stdout(io.StringIO()),
        ):
            feishu.enable(self.config)

    def preview(self):
        self.run_cli.return_value = self.meta
        return feishu.process(self.report)

    def test_token_alone_is_not_consent(self):
        self.enable()
        token = self.preview()["confirm"]
        with mock.patch("builtins.open", side_effect=OSError):
            self.assertRaises(ValueError, feishu.process, self.report, token)
        self.assertTrue(all("+workbook-info" in c.args[0] for c in self.run_cli.call_args_list))

    def test_weekly_free_text_must_not_pass(self):
        self.enable()
        self.run_cli.return_value = self.meta
        for field in ("=1+1", "password example", "https://outside.invalid"):
            report = self.week_report()
            report["days"][0]["focus"] = field
            self.assertRaises(ValueError, feishu.process, report)
        self.run_cli.assert_not_called()

    def test_sensitive_project_blocked_before_metadata(self):
        self.enable()
        self.run_cli.return_value = self.meta
        self.report["title_projects"] = [{"project": "Bearer example", "foreground_seconds": 30}]
        self.assertRaises(ValueError, feishu.process, self.report)
        self.run_cli.assert_not_called()

    def test_no_title_gists_leave_local_ledger(self):
        block = self.report["patterns"]["blocks"][0]
        block.update(matter="Private Meeting", matter_seconds=20, end="2025-02-03T10:10:00+08:00")
        self.assertIn("Private Meeting", str(feishu.rows_for(self.report)))
        self.assertNotIn("Private Meeting", str(feishu.draft_rows(self.report)))

    def test_interactive_exact_approval(self):
        for answer in ("YES", "WRITE old", "WRITE current"):
            inp, out = io.StringIO(answer + "\n"), io.StringIO()
            inp.isatty = out.isatty = lambda: True
            args = ("example", "https://example.feishu.cn/sheets/Example123",
                    {"name": "test", "data": [["row content"]]}, "current")
            with mock.patch("builtins.open", side_effect=[contextlib.nullcontext(inp), contextlib.nullcontext(out)]):
                if answer == "WRITE current":
                    feishu.approve_write(*args)
                else:
                    self.assertRaises(ValueError, feishu.approve_write, *args)
            self.assertIn("row content", out.getvalue())
            self.assertIn(feishu.target_id(args[1]), out.getvalue())
            self.assertNotIn("Example123", out.getvalue())

    def test_target_and_snapshot_guards(self):
        for url in ("http://example.feishu.cn/sheets/Example", "https://example.feishu.cn.invalid/sheets/Example",
                    "https://example.feishu.cn/sheets/Example/other"):
            with self.assertRaises(ValueError):
                feishu.validated_target({"lark_profile": "example", "workbook_url": url})
        self.enable()
        token = self.preview()["confirm"]
        self.report["evidence"] = []
        with mock.patch.object(feishu, "approve_write") as approve:
            self.assertRaises(ValueError, feishu.process, self.report, token)
            approve.assert_not_called()
        self.assertTrue(all("+workbook-info" in c.args[0] for c in self.run_cli.call_args_list))

    def test_disabled_refusal_and_revocation(self):
        self.assertRaises(ValueError, feishu.process, self.report, "old")
        self.assertRaises(ValueError, self.enable, "no")
        self.assertFalse(feishu.SETTING.exists())
        self.enable()
        self.run_cli.assert_not_called()
        token = self.preview()["confirm"]
        with (
            mock.patch.object(sys, "argv", ["feishu.py", "disable"]),
            contextlib.redirect_stdout(io.StringIO()),
        ):
            feishu.main()
        self.assertRaises(ValueError, feishu.process, self.report, token)
        self.assertEqual(self.run_cli.call_count, 1)

    @mock.patch.object(feishu, "approve_write")
    def test_preview_no_sensitive_fields_and_confirmed_write(self, approval):
        self.enable()
        draft = self.preview()
        self.assertEqual(draft["sheet"], "2月3")
        self.assertNotIn("PRIVATE", json.dumps(draft))
        self.assertEqual(self.run_cli.call_count, 1)
        self.run_cli.side_effect = [
            self.meta,
            self.reply({}),
            self.reply({"sheets": [{"name": "2月3", "data": draft["preview"]}]}),
        ]
        self.assertTrue(feishu.process(self.report, draft["confirm"])["verified"])
        approval.assert_called_once()
        self.assertEqual(approval.call_args.args[2]["data"], draft["preview"])
        self.assertEqual(approval.call_args.args[3], draft["confirm"])
        cmd = self.run_cli.call_args_list[-2]
        self.assertEqual(cmd.args[0][-2:], ["--sheets", "-"])
        self.assertNotIn("ignored", str(cmd))
        payload = json.loads(cmd.kwargs["input"])["sheets"][0]
        self.assertFalse(payload["allow_overwrite"])
        self.assertEqual(payload["columns"][8], "应用")
        self.assertEqual(len(payload["columns"]), 11)
        self.assertEqual(payload["data"], draft["preview"])

    def test_changed_report_or_destination(self):
        self.enable()
        token = self.preview()["confirm"]
        self.report["patterns"]["switches"] += 1
        self.assertRaises(ValueError, feishu.process, self.report, token)
        self.config.write_text("{}", encoding="utf-8")
        self.assertRaises(ValueError, feishu.process, self.report, token)
        self.assertEqual(self.run_cli.call_count, 2)
        self.assertTrue(
            all("+workbook-info" in c.args[0] for c in self.run_cli.call_args_list)
        )

    def test_existing_date_tab_blocked(self):
        self.enable()
        for name in ("2025-02-03", "2月3", "02月03日"):
            self.run_cli.return_value = self.reply({"sheets": [{"sheet_name": name}]})
            self.assertRaises(ValueError, feishu.process, self.report, "bad")
        self.assertEqual(self.run_cli.call_count, 3)

    def test_incomplete_or_wrong_month(self):
        self.enable()
        for changes in (
            {"available": False},
            {"days": []},
            {"cutoff": "2025-02-05T00:00:00+08:00"},
        ):
            self.assertRaises(ValueError, feishu.process, {**self.report, **changes})
        self.assertRaises(
            ValueError, feishu.destination, feishu.setting(), "2025-03-01"
        )
        self.run_cli.assert_not_called()

    @mock.patch.object(feishu, "approve_write")
    def test_uncertain_writes_never_retry(self, approval):
        self.enable()
        token = self.preview()["confirm"]
        self.run_cli.side_effect = [self.meta, subprocess.TimeoutExpired("fake", 1)]
        self.assertRaises(ValueError, feishu.process, self.report, token)
        self.assertEqual(self.run_cli.call_count, 3)

    @mock.patch.object(feishu, "approve_write")
    def test_stale_rows_fail_verification(self, approval):
        self.enable()
        draft = self.preview()
        rows = draft["preview"] + [["stale"]]
        self.run_cli.side_effect = [
            self.meta,
            self.reply({}),
            self.reply({"sheets": [{"sheet_name": "2月3", "data": rows}]}),
        ]
        self.assertRaises(ValueError, feishu.process, self.report, draft["confirm"])

    def test_rich_rows_merge_without_padding_or_raw_titles(self):
        def block(left, right):
            return {
                "start": f"2025-02-03T10:{left:02}:00+08:00",
                "end": f"2025-02-03T10:{right:02}:00+08:00",
                "active_seconds": 60 * (right - left),
                "title": "PRIVATE",
                "projects": ["Alpha"],
                "switches": 1,
            }

        self.report["patterns"]["blocks"] = [block(0, 2), block(2, 10), block(30, 31)]
        blocks = self.report["patterns"]["blocks"]
        blocks[0]["category"] = "communication"
        blocks[0]["app_seconds"] = {"Feishu": 120}
        blocks[1].update(
            category="development",
            title_seconds={"Alpha": 20},
            app_seconds={"Code": 480},
        )
        self.report["title_projects"] = [
            {"project": "Alpha", "foreground_seconds": 660}
        ]
        rows = feishu.rows_for(self.report)
        self.assertTrue(all(len(r) == 11 for r in rows))
        self.assertNotIn("PRIVATE", str(rows))
        self.assertIn("Alpha 11.0", str(rows))
        self.assertEqual(
            next(r[8] for r in rows if r[9] == "ActivityWatch"), "Code"
        )
        self.assertNotIn("活动类型", str(rows))
        self.assertEqual([r[2] for r in rows if r[9] == "ActivityWatch"], ["10"])
        weak = [r for r in rows if r[9] == "ActivityWatch"][0]
        self.assertEqual(weak[3], "项目待确认")
        self.assertFalse(weak[1].startswith("Alpha："), weak[1])
        self.assertIn("00:01:00", str(next(r for r in rows if r[0] == "短片段汇总")))
        self.assertEqual(sum(r[0] in ("1", "2", "3") for r in rows), 3)
        self.report["patterns"]["blocks"][0]["projects"] = ["=BAD"]
        self.assertRaises(ValueError, feishu.rows_for, self.report)

    def test_only_date_sheet_and_never_sheet1(self):
        self.enable()
        self.run_cli.return_value = self.reply({"sheets": [{"sheet_name": "Sheet1"}]})
        draft = feishu.process(self.report)
        self.assertEqual(draft["sheet"], self.report["date"])
        self.assertNotIn("Sheet1", str(draft))
        self.assertEqual(self.run_cli.call_count, 1)

    def week_report(self, start="2025-02-03", cutoff="2025-02-10"):
        first = dt.date.fromisoformat(start)
        days = []
        for index in range(7):
            day = first + dt.timedelta(days=index)
            days.append(
                {
                    "date": day.isoformat(),
                    "active_seconds": 1000,
                    "afk_seconds": 200,
                    "untracked_seconds": 100,
                    "focus": ("development", "browsing", None)[index]
                    if index < 3
                    else "other",
                    "health_warnings": [],
                    "ai_overlap": None,
                    "ledger": [],
                    "switches": 5,
                    "project_seconds": (
                        {"Alpha": 600, "Beta": 900}
                        if index == 0
                        else {}
                        if index == 6
                        else {"Alpha": 600}
                    ),
                }
            )
        return {
            "start": f"{start}T00:00:00+08:00",
            "cutoff": f"{cutoff}T00:00:00+08:00",
            "timezone": "Asia/Shanghai",
            "days": days,
            "active_seconds": 7000,
            "mean_active_seconds": 1000.0,
            "apps": {
                "ego lite": 77897,
                "ChatGPT": 50010,
                "Code": 3600,
                "Feishu": 120,
                "Safari": 60,
                "Notes": 10,
            },
            "title_projects": [
                {"project": "Alpha", "foreground_seconds": 1800},
                {"project": "Beta", "foreground_seconds": 900},
            ],
            "projects": [],
            "missing_days": [],
            "peak_date": "2025-02-05",
        }

    def test_week_sheet_names_same_and_cross_month(self):
        self.assertEqual(
            feishu.week_name(dt.date(2025, 12, 16), dt.date(2025, 12, 22)),
            "12月16-22",
        )
        self.assertEqual(
            feishu.week_name(dt.date(2025, 12, 29), dt.date(2026, 1, 4)),
            "12月29-1月4",
        )
        start, end, _ = feishu.week_span(self.week_report("2025-12-29", "2026-01-05"))
        self.assertEqual(str(start), "2025-12-29")
        self.assertEqual(str(end), "2026-01-04")
        report = self.week_report("2025-02-03", "2025-02-10")
        report["cutoff"] = "2025-02-10T15:00:00+08:00"
        self.assertEqual(str(feishu.week_span(report)[1]), "2025-02-10")

    def test_week_rows_layout(self):
        rows = feishu.week_rows_for(self.week_report())
        self.assertEqual(len(rows), 16)
        self.assertTrue(all(len(row) == 8 for row in rows))
        self.assertEqual(
            rows[0], ["周复盘", "2025-02-03～2025-02-09", "截至", "02-10 00:00 +0800"] + [""] * 4
        )
        self.assertEqual(
            rows[1],
            ["周汇总", "活跃 01:56:40", "离开 00:23:20", "未覆盖 00:11:40", "日均 00:16:40"]
            + [""] * 3,
        )
        self.assertEqual(rows[2][0], "主要应用")
        self.assertEqual(
            rows[2][1],
            "ego lite 21:38:17、ChatGPT 13:53:30、Code 01:00:00、Feishu 00:02:00、Safari 00:01:00",
        )
        self.assertEqual(
            rows[3][:2], ["项目归因（标题匹配分钟）", "Alpha 30.0、Beta 15.0"]
        )
        self.assertEqual(
            rows[4][:2],
            ["归因覆盖", "已归因 00:45:00（占活跃 39%）；最投入项目 Alpha 00:30:00"],
        )
        self.assertEqual(
            rows[5][:2],
            [
                "归因范围",
                "非网页浏览行按标题匹配；网页浏览行「事项」命中项目名或关键词时计入对应项目，未命中不计",
            ],
        )
        self.assertEqual(rows[6][:2], ["备注", "未覆盖=未记录，不算摸鱼；缺记录 0 天"])
        self.assertEqual(rows[7], [""] * 8)
        self.assertEqual(rows[8][:8], ["每日汇总"] + feishu.WEEK_COLUMNS)
        self.assertEqual(len(feishu.WEEK_COLUMNS), 7)
        self.assertEqual(
            rows[9][:7],
            ["2025-02-03", "00:16:40", "00:03:20", "00:01:40", "开发工具", "5", "Beta"],
        )
        self.assertEqual(rows[10][4], "网页浏览")
        self.assertEqual(rows[11][4], "未知")
        self.assertEqual(rows[15][6], "无明确项目")
        report = self.week_report()
        report["title_projects"] = []
        report["apps"] = {}
        rows = feishu.week_rows_for(report)
        self.assertEqual(rows[2][1], "无")
        self.assertEqual(rows[3][1], "未匹配")
        self.assertEqual(
            rows[4][1], "已归因 00:00:00（占活跃 0%）；最投入项目 无明确项目"
        )

    @mock.patch.object(feishu, "approve_write")
    def test_week_preview_confirm_and_readback(self, approval):
        report = self.week_report()
        self.enable()
        self.run_cli.return_value = self.meta
        draft = feishu.process(report)
        self.assertEqual(draft["sheet"], "2月3-9")
        self.assertEqual(draft["preview"], feishu.week_rows_for(report))
        self.assertEqual(self.run_cli.call_count, 1)
        self.run_cli.side_effect = [
            self.meta,
            self.reply({}),
            self.reply(
                {"sheets": [{"sheet_name": "2月3-9", "data": draft["preview"]}]}
            ),
        ]
        result = feishu.process(report, draft["confirm"])
        self.assertTrue(result["verified"])
        self.assertEqual(result["rows"], 16)
        approval.assert_called_once()
        self.assertEqual(approval.call_args.args[2]["data"], draft["preview"])
        self.assertEqual(approval.call_args.args[3], draft["confirm"])
        cmd = self.run_cli.call_args_list[-2]
        payload = json.loads(cmd.kwargs["input"])["sheets"][0]
        self.assertEqual(payload["name"], "2月3-9")
        self.assertEqual(payload["columns"], feishu.WEEK_COLUMNS)
        self.assertEqual(payload["start_cell"], "A1")
        self.assertFalse(payload["allow_overwrite"])
        self.assertEqual(payload["data"], draft["preview"])
        report["days"][0]["switches"] += 1
        self.run_cli.side_effect = None
        self.run_cli.return_value = self.meta
        self.assertRaises(ValueError, feishu.process, report, draft["confirm"])

    def test_week_duplicate_and_cross_month_destination(self):
        self.enable()
        for name in ("2月3-9", "02月03-09", "2月3-2月9"):
            self.run_cli.return_value = self.reply({"sheets": [{"sheet_name": name}]})
            self.assertRaises(ValueError, feishu.process, self.week_report())
        cross = self.week_report("2025-02-24", "2025-03-03")
        self.run_cli.return_value = self.reply({"sheets": [{"sheet_name": "Sheet1"}]})
        draft = feishu.process(cross)
        self.assertEqual(draft["sheet"], "2月24-3月2")
        self.assertRaises(
            ValueError, feishu.destination, feishu.setting(), "2025-03-01"
        )

    def test_week_invalid_shapes(self):
        for changes in (
            {"days": []},
            {"cutoff": "2025-02-01T00:00:00+08:00"},
            {"cutoff": "2025-02-10"},
            {"apps": {"Bad:Name": 10}},
            {"missing_days": "0"},
        ):
            report = self.week_report()
            report.update(changes)
            if "apps" in changes:
                report["title_projects"][0]["project"] = "=BAD"
            self.assertRaises(ValueError, feishu.week_rows_for, report)
        report = self.week_report()
        report["days"][0]["active_seconds"] = 90000
        self.assertRaises(ValueError, feishu.week_rows_for, report)
        report = self.week_report()
        report["days"][0]["date"] = "2025-01-01"
        self.assertRaises(ValueError, feishu.week_rows_for, report)

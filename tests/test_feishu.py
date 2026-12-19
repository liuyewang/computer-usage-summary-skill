import contextlib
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

    def test_preview_no_sensitive_fields_and_confirmed_write(self):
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

    def test_uncertain_writes_never_retry(self):
        self.enable()
        token = self.preview()["confirm"]
        self.run_cli.side_effect = [self.meta, subprocess.TimeoutExpired("fake", 1)]
        self.assertRaises(ValueError, feishu.process, self.report, token)
        self.assertEqual(self.run_cli.call_count, 3)

    def test_stale_rows_fail_verification(self):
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

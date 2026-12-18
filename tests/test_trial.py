import contextlib
import datetime as dt
import io
import pathlib
import sqlite3
import sys
import tempfile
import unittest
from unittest import mock

SCRIPTS = (
    pathlib.Path(__file__).resolve().parents[1]
    / "skills/computer-usage-summary/scripts"
)
sys.path.insert(0, str(SCRIPTS))
from summary_core import cli, trial

ZONE = dt.timezone(dt.timedelta(hours=8))


def cocoa(moment):
    return (moment.astimezone(dt.timezone.utc) - trial.COCOA).total_seconds()


class TrialTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.db = pathlib.Path(temp.name) / "knowledgeC.db"
        con = sqlite3.connect(self.db)
        con.execute(
            "create table ZOBJECT (ZSTREAMNAME text, ZVALUESTRING text, ZSTARTDATE real, ZENDDATE real)"
        )
        rows = [
            ("/app/usage", "com.example.alpha", 10 * 60, 40 * 60),
            ("/app/usage", "com.example.alpha", 40 * 60, 55 * 60),
            ("/app/usage", "com.example.beta", 23 * 3600, 25 * 3600),
            ("/app/usage", "com.example.beta", 24 * 3600, 25 * 3600),
            ("/display/isBacklit", "com.example.alpha", 0, 3600),
        ]
        day = dt.datetime(2026, 12, 17, 0, 0, tzinfo=ZONE)
        for stream, bundle, left, right in rows:
            con.execute(
                "insert into ZOBJECT values (?,?,?,?)",
                (stream, bundle, cocoa(day) + left, cocoa(day) + right),
            )
        con.commit()
        con.close()
        patch = mock.patch.object(trial, "_app_names", return_value={})
        patch.start()
        self.addCleanup(patch.stop)

    def summarize(self):
        start = dt.datetime(2026, 12, 17, 0, 0, tzinfo=ZONE)
        return trial.summarize(start, start + dt.timedelta(days=1), ZONE, "Asia/Shanghai", path=self.db)

    def test_clips_intervals_to_the_day_and_sums_per_app(self):
        data = self.summarize()
        self.assertTrue(data["available"] and data["trial"])
        rows = {r["app"]: r for r in data["rows"]}
        self.assertEqual(rows["alpha"]["minutes"], 45.0)
        self.assertEqual(rows["alpha"]["segments"], 2)
        self.assertEqual(rows["beta"]["minutes"], 60.0)
        self.assertEqual(data["active_seconds"], 105 * 60)

    def test_only_app_usage_stream_is_read(self):
        data = self.summarize()
        self.assertEqual(len(data["rows"]), 2)
        self.assertIn("无窗口标题", data["limits"])

    def test_render_keeps_trial_caveat(self):
        text = trial.render(self.summarize())
        self.assertIn("试用版说明", text)
        self.assertIn("安装 ActivityWatch", text)
        self.assertIn("| alpha | 45.0 | 2 |", text)

    def test_missing_database_explains_mac_only(self):
        with self.assertRaises(ValueError) as caught:
            trial.summarize(
                dt.datetime(2026, 12, 17, tzinfo=ZONE),
                dt.datetime(2026, 12, 18, tzinfo=ZONE),
                ZONE,
                "Asia/Shanghai",
                path=str(self.db) + ".missing",
            )
        self.assertIn("仅支持 macOS", str(caught.exception))

    def test_unreadable_database_asks_for_disk_access(self):
        with mock.patch.object(trial, "readable", return_value=False):
            with self.assertRaises(ValueError) as caught:
                trial.summarize(
                    dt.datetime(2026, 12, 17, tzinfo=ZONE),
                    dt.datetime(2026, 12, 18, tzinfo=ZONE),
                    ZONE,
                    "Asia/Shanghai",
                    path=str(self.db),
                )
        self.assertIn("完全磁盘访问权限", str(caught.exception))


    def test_invalid_date_is_a_friendly_error(self):
        err = io.StringIO()
        with contextlib.redirect_stderr(err):
            code = cli.main(["--trial", "--date", "2026-13-01"])
        self.assertEqual(code, 2)
        self.assertIn("YYYY-MM-DD", err.getvalue())


if __name__ == "__main__":
    unittest.main()

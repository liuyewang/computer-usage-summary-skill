import contextlib
import datetime as dt
import io
import json
import os
import pathlib
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(
    0,
    str(
        pathlib.Path(__file__).resolve().parents[1]
        / "skills/computer-usage-summary/scripts"
    ),
)
from summary_core import analytics, cli, periods, review, source

START = dt.datetime(2025, 1, 1, tzinfo=dt.timezone.utc)


def at(second):
    return START + dt.timedelta(seconds=second)


def event(offset, duration, **data):
    return {"timestamp": at(offset).isoformat(), "duration": duration, "data": data}


class AnalyticsTests(unittest.TestCase):
    def patterns(self, windows):
        return analytics.activity_patterns(
            windows, [(START, at(86400))], START, at(86400), str
        )

    def test_no_padding_no_truncation(self):
        windows = [event(i * 300, 2, app="One") for i in range(100)]
        rows = self.patterns(windows)["blocks"]
        self.assertEqual(len(rows), 100)
        self.assertEqual(sum(r["active_seconds"] for r in rows), 200)
        self.assertEqual(rows[-1]["end"], at(29702).isoformat())

    def test_split_long_event_at_midnight_with_afk(self):
        result = analytics.activity_patterns(
            [event(-10, 90000, app="One")],
            [(START, at(3601)), (at(86399), at(86400))],
            START,
            at(86400),
            str,
        )
        self.assertEqual(
            [b["active_seconds"] for b in result["blocks"]], [1800, 1800, 1, 1]
        )
        self.assertEqual(result["apps"][0]["segments"], 2)
        self.assertEqual(result["switches"], 0)

    def test_switches_and_returns(self):
        result = self.patterns(
            [
                event(0, 5, app="A"),
                event(5, 10, app="B"),
                event(15, 8, app="A"),
                event(84, 5, app="A"),
            ]
        )
        self.assertEqual(result["quick_returns"], 1)
        self.assertEqual(result["switches"], 2)
        self.assertEqual(result["apps"][0]["segments"], 2)
        self.assertEqual(result["apps"][0]["mean_seconds"], 9)
        self.assertEqual(result["blocks"][0]["app_seconds"], {"A": 13, "B": 10})

    def test_overlap_is_unresolved(self):
        result = self.patterns([event(0, 30, app="A")] * 2 + [event(10, 10, app="B")])
        self.assertEqual(result["unresolved_seconds"], 86400 - 20)
        self.assertEqual(result["apps"][0]["seconds"], 20)

    def test_parallel_tasks_partition(self):
        result = analytics.task_overlap(
            [(START, at(50)), (at(25), at(100))], [(START, at(20))], [(at(15), at(60))]
        )
        self.assertEqual(
            [result[k + "_seconds"] for k in ("span", "concurrent", "away", "unknown")],
            [100, 20, 40, 40],
        )

    def test_health_and_host_selection(self):
        buckets = {
            kind + host: {
                "type": kind,
                "last_updated": START.isoformat(),
                "hostname": host,
            }
            for kind in ("currentwindow", "afkstatus")
            for host in ("current", "old", "other")
        }
        warnings = []
        ids = source.sources(buckets, "current", ["old"], warnings, at(601).timestamp())
        self.assertEqual(ids[0], ["currentwindowcurrent", "currentwindowold"])
        self.assertTrue(any("更新时间" in w for w in warnings))
        self.assertRaises(
            source.ActivityWatchUnavailable,
            source.sources,
            buckets,
            "missing",
            [],
            [],
            0,
        )
        self.assertEqual(
            source.sources(buckets, "missing", ["old"], [], 0)[1], ["afkstatusold"]
        )

    def run_cli(self, *args):
        with contextlib.redirect_stdout(io.StringIO()) as output:
            cli.main(["--review", "--timezone", "UTC", "--format", "json", *args])
        return json.loads(output.getvalue())

    def test_merged_history_deduplicates(self):
        buckets = {
            kind + host: {
                "type": kind,
                "last_updated": START.isoformat(),
                "hostname": host,
            }
            for kind in ("currentwindow", "afkstatus")
            for host in ("current", "old")
        }
        window = event(0, 60, app="A")
        state = event(0, 60, status="not-afk")
        with mock.patch.object(
            source,
            "get_json",
            side_effect=[
                buckets,
                {"hostname": "current"},
                [window],
                [window, event(60, 20, app="B")],
                [state],
                [state, event(60, 20, status="not-afk")],
            ],
        ):
            result = self.run_cli("--date", "2025-01-01", "--old-host", "old")
        self.assertEqual(result["active_seconds"], 80)
        self.assertEqual(sum(a["seconds"] for a in result["patterns"]["apps"]), 80)

    def test_calendar_boundaries(self):
        date = dt.date(2024, 3, 1)
        self.assertEqual(
            periods.calendar_range("last-month", date),
            (dt.date(2024, 2, 1), dt.date(2024, 2, 29)),
        )
        self.assertEqual(
            periods.calendar_range("week", date), (dt.date(2024, 2, 26), date)
        )
        self.assertEqual(
            periods.calendar_range("last-week", date)[1], dt.date(2024, 2, 25)
        )

    def test_range_missing_day_and_origin(self):
        with tempfile.TemporaryDirectory() as temp:
            folder = pathlib.Path(temp) / "Alpha"
            folder.mkdir()
            (folder / "PROGRESS.md").write_text("# 2025-01-02")
            with (
                mock.patch.object(
                    review,
                    "fetch_events",
                    side_effect=[
                        (
                            [event(0, 10, app="A", title="Alpha")],
                            [event(0, 10, status="not-afk")],
                        ),
                        review.ActivityWatchUnavailable(),
                    ],
                ),
                mock.patch.object(periods, "first_commit", return_value="2024-01-01"),
            ):
                data = self.run_cli(
                    "--start",
                    "2025-01-01",
                    "--end",
                    "2025-01-02",
                    "--project",
                    str(folder),
                    "--project-root",
                    str(folder.parent),
                    "--history",
                )
            self.assertEqual(data["active_seconds"], 10)
            self.assertEqual(data["missing_days"], ["2025-01-02"])
            row = data["projects"][0]
            self.assertEqual(row["first_match"], "2025-01-01")
            self.assertEqual(row["first_evidence"], "2025-01-02")
            self.assertIn("2024-01-01", periods.render_period(data, "markdown"))

    def test_ai_requires_concurrent_commit_same_project(self):
        with tempfile.TemporaryDirectory() as temp:
            folder = pathlib.Path(temp) / "Alpha"
            folder.mkdir()
            root = folder / "sessions"
            log = root / "2025/01/01/rollout-fake.jsonl"
            log.parent.mkdir(parents=True)
            header = {
                "type": "session_meta",
                "payload": {"cwd": str(folder), "id": "example", "source": "vscode"},
            }
            complete = {
                "type": "event_msg",
                "payload": {
                    "type": "task_complete",
                    "started_at": int(START.timestamp()),
                    "completed_at": int(at(60).timestamp()),
                },
            }
            log.write_text(json.dumps(header) + "\n" + json.dumps(complete))
            os.utime(log, (at(120).timestamp(), at(120).timestamp()))
            with (
                mock.patch.object(
                    review,
                    "fetch_events",
                    return_value=(
                        [event(0, 60, app="A")],
                        [event(0, 60, status="afk")],
                    ),
                ),
                mock.patch("summary_core.projects._commits") as commits,
            ):
                for stamp, expected in [(59, 60), (60, 0)]:
                    commits.return_value = [(at(stamp).timestamp(), "abcd")]
                    data = self.run_cli(
                        "--date",
                        "2025-01-01",
                        "--project",
                        str(folder),
                        "--project-root",
                        str(folder.parent),
                        "--codex-sessions",
                        str(root),
                    )
                    self.assertEqual(data["ai_overlap"]["away_seconds"], expected)
                    self.assertEqual(data["active_seconds"], 0)

    def test_gap_does_not_imply_away(self):
        gaps = analytics.long_gaps(
            [(at(3000), at(3010))], [(START, at(3000))], START, at(7200)
        )
        self.assertEqual([g["state"] for g in gaps], ["away", "untracked"])

    def test_current_day_clipped_without_future_untracked_hours(self):
        class Fixed(dt.datetime):
            @classmethod
            def now(cls, tz=None):
                return at(3600).astimezone(tz)

        with (
            mock.patch.object(dt, "datetime", Fixed),
            mock.patch.object(
                review,
                "fetch_events",
                return_value=(
                    [event(0, 30, app="A")],
                    [event(0, 30, status="not-afk")],
                ),
            ),
        ):
            data = self.run_cli("--date", "today")
            self.assertEqual(data["untracked_seconds"], 3570)
            period = self.run_cli("--period", "month")
            self.assertIsNone(period["mean_active_seconds"])

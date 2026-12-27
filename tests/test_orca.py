import contextlib
import datetime as dt
import io
import json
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
from summary_core import cli, doctor, orca, review

TZ = dt.timezone(dt.timedelta(hours=8))
BUCKET = "Orca（数字CEO）"


def at(hour, minute=0, day=2):
    return dt.datetime(2026, 1, day, hour, minute, tzinfo=TZ)


def make_db(path, rows, schema=None):
    connection = sqlite3.connect(path)
    connection.execute("DROP TABLE IF EXISTS tasks")
    connection.execute(
        schema
        or (
            "CREATE TABLE tasks (id TEXT PRIMARY KEY, run_id TEXT, parent_id TEXT,"
            " task_title TEXT, display_name TEXT, spec TEXT, status TEXT,"
            " deps TEXT, result TEXT, created_at TEXT, completed_at TEXT)"
        )
    )
    for row in rows:
        ident, title, created, completed = row[:4]
        spec = row[4] if len(row) > 4 else None
        connection.execute(
            "INSERT INTO tasks (id, task_title, created_at, completed_at, spec)"
            " VALUES (?, ?, ?, ?, ?)",
            (ident, title, created, completed, spec),
        )
    connection.commit()
    connection.close()
    return path


def utc_text(moment):
    return (
        moment.astimezone(dt.timezone.utc).strftime("%Y-%m-%d %H:%M:%S")
    )


def utc_iso(moment):
    return moment.astimezone(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


class OrcaReviewTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.folder = pathlib.Path(temp.name)
        home = mock.patch.object(pathlib.Path, "home", return_value=self.folder)
        home.start()
        self.addCleanup(home.stop)
        patch = mock.patch.object(review, "fetch_events")
        self.fetch = patch.start()
        self.addCleanup(patch.stop)
        self.db = make_db(str(self.folder / "orca.db"), [])

    def config(self, terms=None, enabled=True, db=None):
        return {
            "timezone": "Asia/Shanghai",
            "project_terms": terms
            or {"Alpha": ["alpha"], "Beta": ["beta"], BUCKET: ["Orca"]},
            "orca_tasks": {"enabled": enabled, "db": db or self.db},
        }

    def run_review(self, config, windows, active, fmt="json"):
        events = [
            {
                "timestamp": left.isoformat(),
                "duration": (right - left).total_seconds(),
                "data": {"app": "Orca", "title": "Orca"},
            }
            for left, right in windows
        ]
        if active:
            left, right = active
            afk = [
                {
                    "timestamp": left.isoformat(),
                    "duration": (right - left).total_seconds(),
                    "data": {"status": "not-afk"},
                }
            ]
        else:
            afk = []
        self.fetch.return_value = (events, afk)
        with contextlib.redirect_stdout(io.StringIO()) as output:
            status = cli.main(
                [
                    "--review",
                    "--date",
                    "2026-01-02",
                    "--timezone",
                    "Asia/Shanghai",
                    "--config",
                    str(self.write_config(config)),
                    "--format",
                    fmt,
                ]
            )
        self.assertEqual(status, 0)
        return json.loads(output.getvalue()) if fmt == "json" else output.getvalue()

    def write_config(self, config, name="config.json"):
        path = self.folder / name
        path.write_text(json.dumps(config), encoding="utf-8")
        return path

    def rows(self, data, key):
        return [row for row in data["ledger"] if row[0] == key]

    def test_unique_task_window_and_waiting_stays_unattributed(self):
        make_db(
            self.db,
            [
                (
                    "t1",
                    "Alpha TASKCANARY 修复导出",
                    utc_text(at(9, 50)),
                    utc_iso(at(10, 20)),
                )
            ],
        )
        data = self.run_review(
            self.config(), [(at(10), at(10, 30))], (at(10), at(10, 30))
        )
        stats = data["orca_attribution"]
        self.assertEqual(stats["total_seconds"], 1800)
        self.assertEqual(stats["covered_seconds"], 1200)
        self.assertEqual(stats["mapped_seconds"], 1200)
        self.assertEqual(stats["uncovered_seconds"], 600)
        self.assertEqual(stats["unattributed_seconds"], 0)
        self.assertEqual(stats["projects"], {"Alpha": 20.0, BUCKET: 10.0})
        self.assertEqual(
            [(row["project"], row["foreground_seconds"]) for row in data["title_projects"]],
            [("Alpha", 1200)],
        )
        orca_rows = [
            row
            for row in data["ledger"]
            if row[9] == "ActivityWatch" and "–" in str(row[0])
        ]
        self.assertEqual(len(orca_rows), 1)
        row = orca_rows[0]
        self.assertEqual(row[3], "任务匹配")
        self.assertEqual(row[1], "Alpha")
        self.assertIn("Alpha", row[7])
        self.assertIn(BUCKET, row[7])
        self.assertEqual(row[8], "Orca")
        footer = self.rows(data, "Orca 归因")[0][1]
        self.assertEqual(
            footer,
            "前台 30.0 分；任务窗内 20.0 分（已归项目 20.0 分）；看板/等待 10.0 分不计项目；未映射任务 0.0 分",
        )
        self.assertIn("Orca 行按本地 Orca 任务窗口匹配", self.rows(data, "归因范围")[0][1])
        self.assertNotIn("TASKCANARY", json.dumps(data, ensure_ascii=False))
        text = self.run_review(
            self.config(), [(at(10), at(10, 30))], (at(10), at(10, 30)), fmt="markdown"
        )
        self.assertIn("任务匹配", text)
        self.assertIn("Orca 归因", text)
        self.assertNotIn("TASKCANARY", text)

    def test_orca_block_outside_task_windows_is_marked_waiting(self):
        make_db(
            self.db,
            [("t1", "Alpha 晚上任务", utc_text(at(11)), utc_iso(at(11, 10)))],
        )
        data = self.run_review(
            self.config(), [(at(10), at(10, 30))], (at(10), at(10, 30))
        )
        stats = data["orca_attribution"]
        self.assertEqual(stats["covered_seconds"], 0)
        self.assertEqual(stats["projects"], {BUCKET: 30.0})
        orca_rows = [row for row in data["ledger"] if "–" in str(row[0])]
        self.assertEqual(len(orca_rows), 1)
        self.assertEqual(orca_rows[0][3], "看板/等待")
        self.assertEqual(orca_rows[0][1], "Orca")

    def test_orca_rows_classified_by_project(self):
        make_db(
            self.db,
            [("t1", "Alpha 修复导出", utc_text(at(10)), utc_iso(at(10, 30)))],
        )
        data = self.run_review(
            self.config(), [(at(10), at(10, 30))], (at(10), at(10, 30))
        )
        row = next(r for r in data["ledger"] if r[3] == "任务匹配")
        self.assertEqual(row[1], "Alpha")
        text = self.run_review(
            self.config(), [(at(10), at(10, 30))], (at(10), at(10, 30)), fmt="markdown"
        )
        self.assertIn("主要时间投入：Alpha", text)

    def test_parallel_projects_are_not_attributed(self):
        make_db(
            self.db,
            [
                ("t1", "Alpha 任务", utc_text(at(10)), utc_iso(at(10, 30))),
                ("t2", "Beta 任务", utc_text(at(10, 10)), utc_iso(at(10, 20))),
            ],
        )
        data = self.run_review(
            self.config(), [(at(10), at(10, 30))], (at(10), at(10, 30))
        )
        stats = data["orca_attribution"]
        self.assertEqual(stats["mapped_seconds"], 1200)
        self.assertEqual(stats["uncovered_seconds"], 0)
        self.assertEqual(stats["unattributed_seconds"], 600)
        self.assertEqual(stats["projects"], {"Alpha": 20.0, BUCKET: 10.0})
        self.assertEqual(
            [(row["project"], row["foreground_seconds"]) for row in data["title_projects"]],
            [("Alpha", 1200)],
        )
        row = next(
            r
            for r in data["ledger"]
            if r[9] == "ActivityWatch" and "–" in str(r[0])
        )
        self.assertEqual(row[3], "任务匹配")
        self.assertIn("Alpha", row[7])
        self.assertIn(BUCKET, row[7])
        coverage = self.rows(data, "归因覆盖")[0][1]
        self.assertIn("唯一匹配 20.0 分钟", coverage)
        self.assertIn("未匹配 10.0 分钟", coverage)

    def test_no_task_coverage_stays_in_bucket(self):
        make_db(
            self.db,
            [
                ("t1", "Alpha 任务", utc_text(at(10)), utc_iso(at(10, 10))),
            ],
        )
        data = self.run_review(
            self.config(), [(at(10), at(10, 30))], (at(10), at(10, 30))
        )
        stats = data["orca_attribution"]
        self.assertEqual(stats["covered_seconds"], 600)
        self.assertEqual(stats["mapped_seconds"], 600)
        self.assertEqual(stats["uncovered_seconds"], 1200)
        self.assertEqual(stats["unattributed_seconds"], 0)
        self.assertEqual(stats["projects"], {"Alpha": 10.0, BUCKET: 20.0})
        footer = self.rows(data, "Orca 归因")[0][1]
        self.assertIn("看板/等待 20.0 分不计项目；未映射任务 0.0 分", footer)

    def test_day_without_mapping_keeps_unattributed_bucket(self):
        make_db(
            self.db,
            [
                ("t1", "无关任务", utc_text(at(10)), utc_iso(at(10, 30))),
            ],
        )
        data = self.run_review(
            self.config(), [(at(10), at(10, 30))], (at(10), at(10, 30))
        )
        stats = data["orca_attribution"]
        self.assertEqual(stats["covered_seconds"], 1800)
        self.assertEqual(stats["mapped_seconds"], 0)
        self.assertEqual(stats["unattributed_seconds"], 1800)
        self.assertEqual(stats["projects"], {BUCKET: 30.0})
        self.assertEqual(data["title_projects"], [])
        row = next(
            r
            for r in data["ledger"]
            if r[9] == "ActivityWatch" and "–" in str(r[0])
        )
        self.assertEqual(row[3], "任务匹配")
        self.assertEqual(row[7], BUCKET)
        footer = self.rows(data, "Orca 归因")[0][1]
        self.assertEqual(
            footer,
            "前台 30.0 分；任务窗内 30.0 分（已归项目 0.0 分）；看板/等待 0.0 分不计项目；未映射任务 30.0 分",
        )
        make_db(self.db, [])
        empty = self.run_review(
            self.config(), [(at(10), at(10, 30))], (at(10), at(10, 30))
        )
        stats = empty["orca_attribution"]
        self.assertEqual(stats["covered_seconds"], 0)
        self.assertEqual(stats["uncovered_seconds"], 1800)
        self.assertEqual(stats["unattributed_seconds"], 0)
        self.assertEqual(stats["projects"], {BUCKET: 30.0})

    def test_disabled_keeps_old_title_behavior(self):
        data = self.run_review(
            self.config(enabled=False, db=str(self.folder / "missing.db")),
            [(at(10), at(10, 30))],
            (at(10), at(10, 30)),
        )
        self.assertIsNone(data["orca_attribution"])
        self.assertEqual(
            [(row["project"], row["foreground_seconds"]) for row in data["title_projects"]],
            [(BUCKET, 1800)],
        )
        row = next(
            r
            for r in data["ledger"]
            if r[9] == "ActivityWatch" and "–" in str(r[0])
        )
        self.assertEqual(row[3], "标题匹配")
        self.assertEqual(row[7], BUCKET)
        self.assertFalse(self.rows(data, "Orca 归因"))
        self.assertNotIn("任务匹配", str(data["ledger"]))

    def test_missing_or_changed_database_falls_back_with_warning(self):
        for db in (str(self.folder / "missing.db"),):
            data = self.run_review(
                self.config(db=db), [(at(10), at(10, 30))], (at(10), at(10, 30))
            )
            self.assertIsNone(data["orca_attribution"])
            self.assertTrue(
                any("Orca 任务库不可用" in item for item in data["health_warnings"])
            )
            self.assertEqual(
                [(row["project"], row["foreground_seconds"]) for row in data["title_projects"]],
                [(BUCKET, 1800)],
            )
            row = next(
                r
                for r in data["ledger"]
                if r[9] == "ActivityWatch" and "–" in str(r[0])
            )
            self.assertEqual(row[3], "标题匹配")
        broken = make_db(
            str(self.folder / "broken.db"),
            [],
            schema="CREATE TABLE tasks (id TEXT PRIMARY KEY, task_title TEXT)",
        )
        data = self.run_review(
            self.config(db=broken), [(at(10), at(10, 30))], (at(10), at(10, 30))
        )
        self.assertIsNone(data["orca_attribution"])
        self.assertTrue(
            any("结构变化" in item for item in data["health_warnings"])
        )
        self.assertEqual(
            [(row["project"], row["foreground_seconds"]) for row in data["title_projects"]],
            [(BUCKET, 1800)],
        )

    def test_task_parsing_rules(self):
        path = make_db(
            str(self.folder / "parse.db"),
            [
                ("t1", "Alpha 完成", utc_text(at(10)), utc_iso(at(10, 10))),
                ("t2", "Alpha 未完成", utc_text(at(10)), None),
                ("t3", "Alpha 倒挂", utc_text(at(10, 20)), utc_iso(at(10, 10))),
                ("t4", "Alpha Beta 冲突", utc_text(at(10)), utc_iso(at(10, 10))),
                ("t5", "无关任务", utc_text(at(10)), utc_iso(at(10, 10))),
                ("t6", "beta 修复", utc_text(at(11)), utc_iso(at(11, 10))),
                ("t7", "Orca 侧核验", utc_text(at(12)), utc_iso(at(12, 10))),
                ("t8", "Alpha 昨天", utc_text(at(10, day=1)), utc_iso(at(10, day=1))),
            ],
        )
        terms = {"Alpha": ["alpha"], "Beta": ["beta"], BUCKET: ["Orca"]}
        start, end = at(0), at(0, day=3)
        tasks = orca.load_tasks(path, start, end, terms, lambda value: value)
        mapped = sorted(
            (opened.astimezone(TZ).hour, closed.astimezone(TZ).hour, project or "")
            for opened, closed, project in tasks
        )
        self.assertEqual(
            mapped,
            [
                (10, 10, ""),
                (10, 10, ""),
                (10, 10, "Alpha"),
                (11, 11, "Beta"),
                (12, 12, ""),
            ],
        )

    def test_title_match_takes_priority_over_spec(self):
        make_db(
            self.db,
            [
                (
                    "t1",
                    "Alpha 定稿",
                    utc_text(at(10)),
                    utc_iso(at(10, 10)),
                    "spec mentions Beta and Orca",
                ),
            ],
        )
        data = self.run_review(
            self.config(), [(at(10), at(10, 30))], (at(10), at(10, 30))
        )
        stats = data["orca_attribution"]
        self.assertEqual(stats["mapped_seconds"], 600)
        self.assertEqual(stats["projects"], {"Alpha": 10.0, BUCKET: 20.0})
        dumped = json.dumps(data, ensure_ascii=False)
        self.assertNotIn("spec mentions", dumped)
        self.assertNotIn("定稿", dumped)

    def test_title_only_mapping_ignores_spec(self):
        make_db(
            self.db,
            [
                (
                    "t1",
                    "Beta 定稿：填入正式双语样本",
                    utc_text(at(10)),
                    utc_iso(at(10, 30)),
                    "项目域名 beta.example.com 交付说明",
                ),
                (
                    "t2",
                    "无项目词",
                    utc_text(at(11)),
                    utc_iso(at(11, 10)),
                    "同时涉及 Alpha 与 Beta",
                ),
                (
                    "t3",
                    "无项目词",
                    utc_text(at(12)),
                    utc_iso(at(12, 10)),
                    "Alpha 侧核验",
                ),
            ],
        )
        data = self.run_review(
            self.config(), [(at(10), at(12, 30))], (at(10), at(12, 30))
        )
        stats = data["orca_attribution"]
        self.assertEqual(stats["projects"], {"Beta": 30.0, BUCKET: 120.0})
        self.assertEqual(stats["mapped_seconds"], 1800)
        self.assertEqual(stats["unattributed_seconds"], 1200)
        dumped = json.dumps(data, ensure_ascii=False)
        self.assertNotIn("beta.example.com", dumped)
        self.assertNotIn("同时涉及", dumped)
        self.assertEqual(stats["mapped_seconds"], 1800)

    def test_config_validation(self):
        self.assertIsNone(orca.parse_config(None))
        self.assertEqual(
            orca.parse_config({"enabled": False, "db": "~/x.db"}),
            {"enabled": False, "db": None, "show_tasks": False},
        )
        parsed = orca.parse_config({"enabled": True, "db": "~/x.db"})
        self.assertTrue(parsed["enabled"])
        self.assertFalse(parsed["db"].startswith("~"))
        self.assertFalse(parsed["show_tasks"])
        self.assertTrue(
            orca.parse_config({"enabled": True, "db": "x", "show_tasks": True})["show_tasks"]
        )
        for value in (
            "x",
            {"enabled": "yes", "db": "x"},
            {"enabled": True},
            {"enabled": True, "db": "x", "extra": 1},
            {"enabled": True, "db": "x", "show_tasks": "yes"},
        ):
            with self.subTest(value=value), self.assertRaises(ValueError):
                orca.parse_config(value)

    def test_show_tasks_defaults_off(self):
        make_db(
            self.db,
            [("t1", "Alpha TASKCANARY 修复", utc_text(at(10)), utc_iso(at(10, 30)))],
        )
        data = self.run_review(
            self.config(), [(at(10), at(10, 30))], (at(10), at(10, 30))
        )
        self.assertIsNone(data["orca_tasks"])
        self.assertNotIn("TASKCANARY", json.dumps(data, ensure_ascii=False))

    def test_show_tasks_lists_day_log(self):
        path = make_db(
            self.db,
            [
                ("t1", "Alpha TASKCANARY 修复导出", utc_text(at(9, 50)), utc_iso(at(10, 20))),
                ("t2", "Beta 失败任务", utc_text(at(11)), utc_iso(at(11, 5))),
                ("t3", "Alpha 在途任务", utc_text(at(11, 30)), None),
                ("t4", "New messages", utc_text(at(9)), utc_iso(at(9, 5))),
            ],
        )
        connection = sqlite3.connect(path)
        for ident, status in (("t1", "completed"), ("t2", "failed"), ("t3", "dispatched"), ("t4", "completed")):
            connection.execute("UPDATE tasks SET status=? WHERE id=?", (status, ident))
        connection.commit()
        connection.close()
        config = self.config()
        config["orca_tasks"]["show_tasks"] = True
        data = self.run_review(config, [(at(10), at(10, 30))], (at(10), at(10, 30)))
        tasks = data["orca_tasks"]
        self.assertEqual(
            [task["title"] for task in tasks],
            ["Alpha TASKCANARY 修复导出", "Beta 失败任务", "Alpha 在途任务"],
        )
        self.assertEqual([task["status"] for task in tasks], ["completed", "failed", "dispatched"])
        self.assertEqual(tasks[0]["start"][11:16], "09:50")
        self.assertEqual(tasks[0]["end"][11:16], "10:20")
        self.assertIsNone(tasks[2]["end"])
        text = self.run_review(
            config, [(at(10), at(10, 30))], (at(10), at(10, 30)), fmt="markdown"
        )
        self.assertIn("## Orca 任务（3 条：completed 1 · failed 1 · dispatched 1）", text)
        self.assertIn("- 09:50–10:20 | completed | Alpha TASKCANARY 修复导出", text)
        self.assertIn("failed ✗", text)
        self.assertIn("进行中", text)
        self.assertNotIn("New messages", text)

    def test_worker_log_reports_agents_models_and_projects(self):
        make_db(
            self.db,
            [
                ("t1", "Alpha 标题任务", utc_text(at(10)), utc_iso(at(10, 30))),
                ("t2", "Alpha 标题二", utc_text(at(10, 20)), utc_iso(at(10, 40))),
                ("t3", "Beta 在途任务", utc_text(at(12)), None),
            ],
        )
        connection = sqlite3.connect(self.db)
        for ident, status in (("t1", "completed"), ("t2", "failed"), ("t3", "dispatched")):
            connection.execute("UPDATE tasks SET status=? WHERE id=?", (status, ident))
        connection.execute(
            "CREATE TABLE dispatch_contexts (id TEXT, task_id TEXT, status TEXT, failure_count INTEGER)"
        )
        connection.execute(
            "CREATE TABLE worker_dispatches (dispatch_id TEXT, start_options TEXT)"
        )
        connection.execute("CREATE TABLE worker_dock_facts (dispatch_id TEXT, model TEXT)")
        connection.executemany(
            "INSERT INTO dispatch_contexts VALUES (?, ?, ?, ?)",
            [("d1", "t1", "completed", 0), ("d2", "t2", "failed", 1), ("d3", "t3", "dispatched", 0)],
        )
        connection.executemany(
            "INSERT INTO worker_dispatches VALUES (?, ?)",
            [
                ("d1", json.dumps({"agent": "codex", "worktree": "id:x::/Users/x/orca/workspaces/Beta/proj"})),
                (
                    "d2",
                    json.dumps(
                        {
                            "agent": None,
                            "worktree": "new-child",
                            "launch": {"effective": {"agent": "kimi", "model": "kimi-m"}},
                        }
                    ),
                ),
                ("d3", json.dumps({"agent": "hermes", "worktree": "current"})),
            ],
        )
        connection.executemany("INSERT INTO worker_dock_facts VALUES (?, ?)", [("d1", "gpt-dock")])
        connection.commit()
        connection.close()
        config = self.config()
        config["orca_tasks"]["show_tasks"] = True
        data = self.run_review(config, [(at(10), at(12, 30))], (at(10), at(12, 30)))
        workers = data["orca_workers"]
        self.assertIsNotNone(workers)
        summary = workers["summary"]
        self.assertEqual(summary["tasks"], 3)
        self.assertEqual(summary["completed"], 1)
        self.assertEqual(summary["failed"], 1)
        self.assertEqual(summary["open"], 1)
        self.assertEqual(sorted(summary["agents"]), ["codex", "hermes", "kimi"])
        self.assertEqual(summary["agents"]["codex"]["wall_seconds"], 1800)
        self.assertEqual(summary["peak_parallel"], 2)
        by_title = {task["title"]: task for task in workers["tasks"]}
        self.assertEqual(by_title["Alpha 标题任务"]["project"], "Beta")
        self.assertEqual(by_title["Alpha 标题任务"]["project_source"], "worktree")
        self.assertEqual(by_title["Alpha 标题任务"]["model"], "gpt-dock")
        self.assertEqual(by_title["Alpha 标题二"]["project"], "Alpha")
        self.assertEqual(by_title["Alpha 标题二"]["project_source"], "title")
        self.assertEqual(by_title["Alpha 标题二"]["agent"], "kimi")
        self.assertEqual(by_title["Alpha 标题二"]["model"], "kimi-m")
        self.assertIsNone(by_title["Beta 在途任务"]["end"])
        text = self.run_review(
            config, [(at(10), at(12, 30))], (at(10), at(12, 30)), fmt="markdown"
        )
        self.assertIn("## AI 协作（Orca）", text)
        self.assertIn("派活 3 次：成功 1 · 失败 1 · 进行中 1", text)
        self.assertIn("- 10:00–10:30 | completed | codex / Beta | Alpha 标题任务", text)

    def test_worker_log_tolerates_malformed_options(self):
        make_db(
            self.db,
            [
                ("t1", "Alpha 坏 JSON 任务", utc_text(at(10)), utc_iso(at(10, 30))),
                ("t2", "无关键词任务", utc_text(at(11)), utc_iso(at(11, 10))),
            ],
        )
        connection = sqlite3.connect(self.db)
        connection.execute(
            "CREATE TABLE dispatch_contexts (id TEXT, task_id TEXT, status TEXT, failure_count INTEGER)"
        )
        connection.execute(
            "CREATE TABLE worker_dispatches (dispatch_id TEXT, start_options TEXT)"
        )
        connection.executemany(
            "INSERT INTO dispatch_contexts VALUES (?, ?, ?, ?)",
            [("d1", "t1", "completed", 0), ("d2", "t2", "completed", 0)],
        )
        connection.executemany(
            "INSERT INTO worker_dispatches VALUES (?, ?)",
            [("d1", "not-json"), ("d2", None)],
        )
        connection.commit()
        connection.close()
        config = self.config()
        config["orca_tasks"]["show_tasks"] = True
        data = self.run_review(config, [(at(10), at(12, 30))], (at(10), at(12, 30)))
        workers = data["orca_workers"]
        self.assertIsNotNone(workers)
        self.assertEqual(workers["summary"]["tasks"], 2)
        for task in workers["tasks"]:
            self.assertEqual(task["agent"], "unknown")
            self.assertIsNone(task["model"])
        self.assertEqual(workers["tasks"][0]["project"], "Alpha")

    def test_uri_normalizes_windows_separators(self):
        from summary_core import orca

        uri = orca._uri("C:\\Users\\a b\\orca\\orchestration.db")
        self.assertTrue(uri.startswith("file:"))
        self.assertNotIn("\\", uri)
        self.assertIn("a%20b", uri)
        self.assertTrue(uri.endswith("?mode=ro"))
        self.assertIn("orchestration.db", uri)

    def test_doctor_reports_orca_store(self):
        home = self.folder
        config_path = home / ".config/computer-usage-summary/projects.json"
        config_path.parent.mkdir(parents=True)
        doctor_db = str(self.folder / "doctor.db")
        make_db(doctor_db, [("t1", "Alpha", utc_text(at(10)), utc_iso(at(10, 10)))])
        payload = {
            "timezone": "Asia/Shanghai",
            "project_terms": {"Alpha": ["alpha"]},
            "orca_tasks": {"enabled": True, "db": doctor_db},
        }
        config_path.write_text(json.dumps(payload), encoding="utf-8")
        fresh = "2026-12-18T12:00:00+00:00"
        buckets = {
            f"aw-watcher-{name}_host": {
                "hostname": "host",
                "type": kind,
                "last_updated": fresh,
            }
            for kind, name in (("currentwindow", "window"), ("afkstatus", "afk"))
        }

        def fake_get(path, timeout=4.0):
            if path == "/info":
                return {"version": "v1", "hostname": "host"}
            return buckets

        now = dt.datetime.fromisoformat(fresh).timestamp() + 40
        with (
            mock.patch.object(doctor, "_get", side_effect=fake_get),
            mock.patch.object(doctor.platform, "system", return_value="Darwin"),
            mock.patch.object(doctor.os.path, "isdir", return_value=True),
            mock.patch.object(doctor.os.path, "exists", return_value=False),
            mock.patch.object(doctor.os, "access", return_value=False),
            mock.patch.object(
                doctor.os.path,
                "expanduser",
                side_effect=lambda value: str(home) + value[1:] if value.startswith("~") else value,
            ),
        ):
            data = doctor.collect(now=now, requested_zone="Asia/Shanghai")
        checks = {check["id"]: check for check in data["checks"]}
        self.assertTrue(data["ok"])
        self.assertEqual(checks["orca"]["status"], "ok")
        self.assertIn("1 个任务", checks["orca"]["detail"])
        payload["orca_tasks"]["db"] = str(self.folder / "missing.db")
        config_path.write_text(json.dumps(payload), encoding="utf-8")
        with (
            mock.patch.object(doctor, "_get", side_effect=fake_get),
            mock.patch.object(doctor.platform, "system", return_value="Darwin"),
            mock.patch.object(doctor.os.path, "isdir", return_value=True),
            mock.patch.object(doctor.os.path, "exists", return_value=False),
            mock.patch.object(doctor.os, "access", return_value=False),
            mock.patch.object(
                doctor.os.path,
                "expanduser",
                side_effect=lambda value: str(home) + value[1:] if value.startswith("~") else value,
            ),
        ):
            data = doctor.collect(now=now, requested_zone="Asia/Shanghai")
        checks = {check["id"]: check for check in data["checks"]}
        self.assertEqual(checks["orca"]["status"], "warn")
        self.assertIn("不可用", checks["orca"]["detail"])
        self.assertTrue(any("orca_tasks" in step for step in data["next_steps"]))


if __name__ == "__main__":
    unittest.main()

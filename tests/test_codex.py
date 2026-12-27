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

SCRIPTS = pathlib.Path(__file__).resolve().parents[1] / "skills/computer-usage-summary/scripts"
sys.path.insert(0, str(SCRIPTS))
from summary_core import cli, codex, review

TZ = dt.timezone(dt.timedelta(hours=8))


def at(hour, minute=0, day=2):
    return dt.datetime(2026, 1, day, hour, minute, tzinfo=TZ)


def stamp(moment):
    return int(moment.timestamp())


def make_codex_dbs(folder):
    state = str(folder / "state_5.sqlite")
    history = str(folder / "thread_history_1.sqlite")
    connection = sqlite3.connect(state)
    connection.execute(
        "CREATE TABLE threads (id TEXT PRIMARY KEY, title TEXT, cwd TEXT, source TEXT)"
    )
    connection.executemany(
        "INSERT INTO threads VALUES (?, ?, ?, ?)",
        [
            ("th1", "Alpha 站内改造", "/Users/x/Documents/Beta/app", "vscode"),
            ("th2", "Alpha 文档整理", "/Users/x/scratch", "cli"),
            ("th3", "Beta 失败会话", "/Users/x/Beta/app", "vscode"),
            ("th4", "Orca worker", "/Users/x/orca/workspaces/Beta/w1", "vscode"),
            ("th5", "Guardian review", "/Users/x/Beta/app", "guardian-marker"),
            ("th6", "Sub", "/Users/x/Beta/app", '{"subagent":{"thread_spawn":{}}}'),
        ],
    )
    connection.commit()
    connection.close()
    history_db = sqlite3.connect(history)
    history_db.execute(
        "CREATE TABLE thread_turns (thread_id TEXT, status TEXT, started_at INTEGER, completed_at INTEGER)"
    )
    history_db.executemany(
        "INSERT INTO thread_turns VALUES (?, ?, ?, ?)",
        [
            ("th1", "completed", stamp(at(10)), stamp(at(10, 30))),
            ("th1", "completed", stamp(at(10, 30)), stamp(at(10, 45))),
            ("th2", "completed", stamp(at(11)), stamp(at(11, 10))),
            ("th3", "failed", stamp(at(12)), stamp(at(12, 20))),
            ("th3", "interrupted", stamp(at(12, 20)), stamp(at(12, 25))),
            ("th4", "completed", stamp(at(13)), stamp(at(13, 10))),
            ("th5", "completed", stamp(at(13)), stamp(at(13, 10))),
            ("th6", "completed", stamp(at(13)), stamp(at(13, 10))),
        ],
    )
    history_db.commit()
    history_db.close()
    return state, history


class CodexLogTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.folder = pathlib.Path(temp.name)
        self.state, self.history = make_codex_dbs(self.folder)
        self.terms = {"Alpha": ["alpha"], "Beta": ["beta"]}

    def test_config_validation_and_history_discovery(self):
        self.assertIsNone(codex.parse_config(None))
        config = codex.parse_config({"enabled": True, "db": self.state})
        self.assertEqual(config["history"], self.history)
        with self.assertRaises(ValueError):
            codex.parse_config({"enabled": True, "db": self.state, "bogus": 1})
        with self.assertRaises(ValueError):
            codex.parse_config({"enabled": "yes", "db": self.state})
        with self.assertRaises(ValueError):
            codex.parse_config({"enabled": True})

    def test_thread_log_summarizes_projects_and_excludes(self):
        log = codex.thread_log(
            self.state,
            self.history,
            at(0),
            at(23, 59, day=3),
            self.terms,
            lambda value: value,
            show_titles=True,
        )
        summary = log["summary"]
        self.assertEqual(summary["threads"], 3)
        self.assertEqual(summary["turns"], 5)
        self.assertEqual(summary["failed_turns"], 1)
        self.assertEqual(summary["interrupted_turns"], 1)
        self.assertEqual(summary["completed"], 2)
        self.assertEqual(summary["failed"], 1)
        self.assertEqual(summary["excluded"], {"orca": 1, "guardian": 1, "subagent": 1})
        self.assertEqual(summary["projects"]["Beta"]["threads"], 2)
        self.assertEqual(summary["projects"]["Alpha"]["threads"], 1)
        self.assertEqual(summary["wall_seconds"], 45 * 60 + 10 * 60 + 25 * 60)
        self.assertEqual(summary["peak_parallel"], 1)
        by_title = {item["title"]: item for item in log["items"]}
        self.assertEqual(by_title["Alpha 站内改造"]["project"], "Beta")
        self.assertEqual(by_title["Alpha 站内改造"]["project_source"], "path")
        self.assertEqual(by_title["Alpha 站内改造"]["turns"], 2)
        self.assertEqual(by_title["Alpha 文档整理"]["project"], "Alpha")
        self.assertEqual(by_title["Alpha 文档整理"]["project_source"], "title")
        self.assertEqual(by_title["Beta 失败会话"]["status"], "failed")
        self.assertEqual(by_title["Alpha 站内改造"]["start"][11:16], "10:00")
        self.assertEqual(by_title["Alpha 站内改造"]["end"][11:16], "10:45")

    def test_thread_log_hides_titles_without_opt_in(self):
        log = codex.thread_log(
            self.state, self.history, at(0), at(23, 59, day=3), self.terms, lambda v: v
        )
        self.assertTrue(all(item["title"] is None for item in log["items"]))

    def test_codex_projects_fallback(self):
        folder = self.folder / "pf"
        folder.mkdir()
        state = str(folder / "state_5.sqlite")
        history = str(folder / "thread_history_1.sqlite")
        connection = sqlite3.connect(state)
        connection.executescript(
            "CREATE TABLE threads (id TEXT, title TEXT, cwd TEXT, source TEXT);"
            "CREATE TABLE projects (id TEXT, name TEXT);"
            "CREATE TABLE project_roots (project_id TEXT, path TEXT);"
        )
        connection.execute(
            "INSERT INTO projects VALUES ('p1', '文化科普站(tellmewhy)'), ('p2', '鱼塘')"
        )
        connection.executemany(
            "INSERT INTO project_roots VALUES (?, ?)",
            [("p1", "/Users/x/Documents/文化科普站(tellmewhy)"), ("p2", "/Users/x/Documents/鱼塘")],
        )
        connection.executemany(
            "INSERT INTO threads VALUES (?, ?, ?, ?)",
            [
                ("a", "随便聊聊", "/Users/x/Documents/文化科普站(tellmewhy)/app", "vscode"),
                ("b", "另一件事", "/Users/x/Documents/鱼塘/src", "vscode"),
            ],
        )
        connection.commit()
        connection.close()
        turns = sqlite3.connect(history)
        turns.execute(
            "CREATE TABLE thread_turns (thread_id TEXT, status TEXT, started_at INTEGER, completed_at INTEGER)"
        )
        turns.executemany(
            "INSERT INTO thread_turns VALUES (?, ?, ?, ?)",
            [
                ("a", "completed", stamp(at(10)), stamp(at(10, 20))),
                ("b", "completed", stamp(at(11)), stamp(at(11, 10))),
            ],
        )
        turns.commit()
        turns.close()
        log = codex.thread_log(
            state,
            history,
            at(0),
            at(23, 59, day=3),
            {"文化科普站": ["文化科普站"]},
            lambda value: value,
            show_titles=True,
        )
        items = {item["title"]: item for item in log["items"]}
        self.assertEqual(items["随便聊聊"]["project"], "文化科普站")
        self.assertEqual(items["随便聊聊"]["project_source"], "path")
        self.assertEqual(items["另一件事"]["project"], "鱼塘")
        self.assertEqual(items["另一件事"]["project_source"], "codex_project")

    def test_review_adds_codex_section_and_json(self):
        config_path = self.folder / "projects.json"
        payload = {
            "timezone": "Asia/Shanghai",
            "project_terms": self.terms,
            "codex_tasks": {"enabled": True, "db": self.state, "show_tasks": True},
        }
        config_path.write_text(json.dumps(payload), encoding="utf-8")
        events = [
            {
                "timestamp": at(10).isoformat(),
                "duration": 45 * 60,
                "data": {"app": "VSCode", "title": "Beta 编辑器"},
            }
        ]
        afk = [
            {
                "timestamp": at(10).isoformat(),
                "duration": 45 * 60,
                "data": {"status": "not-afk"},
            }
        ]
        with mock.patch.object(review, "fetch_events", return_value=(events, afk)):
            with contextlib.redirect_stdout(io.StringIO()) as output:
                status = cli.main(
                    [
                        "--review",
                        "--date",
                        "2026-01-02",
                        "--timezone",
                        "Asia/Shanghai",
                        "--config",
                        str(config_path),
                        "--format",
                        "json",
                    ]
                )
        self.assertEqual(status, 0)
        data = json.loads(output.getvalue())
        codex_data = data["codex_threads"]
        self.assertEqual(codex_data["summary"]["threads"], 3)
        titles = [item["title"] for item in codex_data["items"]]
        self.assertNotIn("Guardian review", titles)
        self.assertNotIn("Orca worker", titles)
        with mock.patch.object(review, "fetch_events", return_value=(events, afk)):
            with contextlib.redirect_stdout(io.StringIO()) as output:
                status = cli.main(
                    [
                        "--review",
                        "--date",
                        "2026-01-02",
                        "--timezone",
                        "Asia/Shanghai",
                        "--config",
                        str(config_path),
                    ]
                )
        self.assertEqual(status, 0)
        text = output.getvalue()
        self.assertIn("## AI 协作（Codex）", text)
        self.assertIn("会话 3 段 / 5 轮", text)
        self.assertIn("- 未计入：Orca 相关会话 1 段（今天没有 Orca 协作统计）、Guardian 复核 1 段、子代理会话 1 段", text)
        self.assertIn("10:00–10:45 | 2 轮 | completed | Beta | Alpha 站内改造", text)


if __name__ == "__main__":
    unittest.main()

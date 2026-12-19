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

SCRIPTS = (
    pathlib.Path(__file__).resolve().parents[1]
    / "skills/computer-usage-summary/scripts"
)
sys.path.insert(0, str(SCRIPTS))
from summary_core import cli, review


class ReviewTests(unittest.TestCase):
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
        self.time = "2026-01-01T16:00:00Z"
        self.windows = [self.event(app="Code", title="CANARY")]
        self.fetch.return_value = (self.windows, [self.event(status="not-afk")])

    def event(self, **data):
        return {"timestamp": self.time, "duration": 60, "data": data}

    def file(self, value, name="input.json"):
        path = self.folder / name
        path.write_text(
            value if isinstance(value, str) else json.dumps(value), encoding="utf-8"
        )
        return str(path)

    def run_review(self, *extra, fmt="json"):
        with contextlib.redirect_stdout(io.StringIO()) as output:
            status = cli.main(
                [
                    "--review",
                    "--date",
                    "2026-01-02",
                    "--timezone",
                    "Asia/Singapore",
                    "--format",
                    fmt,
                    *extra,
                ]
            )
        self.assertEqual(status, 0)
        return json.loads(output.getvalue()) if fmt == "json" else output.getvalue()

    def test_csv_excess_separate_and_evidence_has_no_duration(self):
        screen = self.file(
            "app,date,duration_seconds\nCode,2026-01-02,90\nCode,2026-01-01,500\n",
            "s.csv",
        )
        points = self.file(
            {
                "events": [
                    {
                        "timestamp": self.time,
                        "source": "Git",
                        "app": "Code",
                        "title": "Fix bug",
                    },
                    {"timestamp": "2026-01-01T15:59:59Z", "title": "Yesterday"},
                ]
            }
        )
        result = self.run_review("--screen-time", screen, "--evidence", points)
        self.assertEqual(result["active_seconds"], 60)
        self.assertEqual(result["screen_time"][0]["excess_seconds"], 30)
        self.assertEqual(len(result["evidence"]), 1)
        self.assertTrue(result["evidence"][0]["matched"])
        self.assertEqual(result["focus"], "development")
        self.assertEqual(len(result["suggestions"]), 3)
        self.assertNotIn("CANARY", str(result))

    def test_json_includes_ledger_rows(self):
        data = self.run_review()
        self.assertIn("ledger", data)
        self.assertTrue(all(len(row) == 11 for row in data["ledger"]))
        self.assertTrue(any(row[0] == "当日汇总" for row in data["ledger"]))

    def test_longest_block_minutes_match_ledger_rounding(self):
        base = dt.datetime.fromisoformat(self.time.replace("Z", "+00:00"))
        self.windows[:] = [
            {
                "timestamp": (base + dt.timedelta(seconds=60 * i)).isoformat(),
                "duration": 60 if i < 33 else 25,
                "data": {"app": "Code", "title": "Task"},
            }
            for i in range(34)
        ]
        self.fetch.return_value = (
            self.windows,
            [{"timestamp": base.isoformat(), "duration": 2040, "data": {"status": "not-afk"}}],
        )
        data = self.run_review()
        blocks = [r for r in data["ledger"] if "–" in str(r[0])]
        self.assertTrue(blocks)
        row_minutes = max(int(r[2]) for r in blocks)
        conclusion = next(r for r in data["ledger"] if r[0] == "2")[1]
        self.assertIn(f"（{row_minutes} 分钟）", conclusion)

    def test_privacy_across_inputs_and_renderers(self):
        self.windows.extend(
            [
                self.event(app="Private"),
                self.event(app="Safari", title="Sub.HIDDEN.test"),
            ]
        )
        args = [
            "--config",
            self.file(
                {"deny_apps": ["PRIVATE"], "deny_domains": ["hidden.test"]}, "cfg.json"
            ),
            "--screen-time",
            self.file([{"app": "Private", "duration_seconds": 600}], "s.json"),
            "--evidence",
            self.file(
                [
                    {"timestamp": self.time, "app": "Private", "title": "CANARY"},
                    {"timestamp": self.time, "title": "Bearer CANARY"},
                    {"timestamp": self.time, "title": "https://hidden.test/CANARY"},
                ]
            ),
        ]
        for fmt in ("json", "markdown"):
            text = str(self.run_review(*args, fmt=fmt))
            for value in ("Private", "CANARY", "Safari", "hidden.test"):
                self.assertNotIn(value, text)
            self.assertIn("已隐藏", text)

    def test_coarse_only_no_fabricated_time(self):
        self.fetch.side_effect = review.ActivityWatchUnavailable()
        path = self.file({"apps": [{"app": "Code", "duration_seconds": 300}]})
        result = self.run_review("--screen-time", path)
        self.assertFalse(result["available"])
        self.assertIsNone(result["active_seconds"])
        self.assertEqual(result["timeline"], [])
        self.assertIn("粗略", self.run_review("--screen-time", path, fmt="markdown"))

    def test_evidence_only(self):
        self.fetch.side_effect = review.ActivityWatchUnavailable()
        result = self.run_review(
            "--evidence", self.file([{"timestamp": self.time, "title": "Done"}])
        )
        self.assertIsNone(result["active_seconds"])
        self.assertFalse(result["evidence"][0]["matched"])

    def test_reject_missing_data_and_invalid_inputs(self):
        self.fetch.side_effect = review.ActivityWatchUnavailable()
        row = {"app": "Code", "duration_seconds": 10}
        for args in [
            [],
            ["--screen-time", self.file([row, row], "dup.json")],
            ["--screen-time", self.file([dict(row, duration_seconds=-1)], "neg.json")],
            ["--evidence", self.file([{"timestamp": "2026-01-02T12:00:00"}])],
            ["--config", self.file({"deny_app": ["Code"]}, "cfg.json")],
            ["--start", "2026-01-02"],
            ["--table", "apps"],
        ]:
            with (
                self.subTest(args=args),
                contextlib.redirect_stderr(io.StringIO()),
                self.assertRaises(SystemExit),
            ):
                self.run_review(*args)

    def test_evidence_inside_window_but_outside_active_time(self):
        self.windows[0]["duration"] = 120
        path = self.file(
            [
                {
                    "timestamp": "2026-01-01T16:01:01Z",
                    "app": "Code",
                    "title": "Scheduled build",
                }
            ]
        )
        result = self.run_review("--evidence", path)
        self.assertFalse(result["evidence"][0]["matched"])

    def test_ai_and_browser_are_tools_not_inferred_tasks(self):
        from summary_core.classify import classify_activity

        for app in ("ChatGPT", "豆包", "Codex"):
            self.assertEqual(classify_activity(app, "")["category"], "ai_assistant")
        self.assertEqual(classify_activity("ego lite", "")["category"], "browsing")
        self.assertEqual(classify_activity("Code", "")["category"], "development")

    def test_overlap_alias_privacy_and_progress(self):
        a = self.folder / "Alpha"
        b = self.folder / "Bravo"
        a.mkdir()
        b.mkdir()
        (a / "PROGRESS.md").write_text(
            "# 2026-01-02 CANARY\n# 2026-01-03\n", encoding="utf-8"
        )
        self.windows[:] = [
            self.event(app="Code", title="ExampleMarker"),
            self.event(app="Code", title="ExampleMarker"),
            dict(self.event(app="Code", title="Bravo"), duration=20),
            self.event(app="Blocked", title="Bravo"),
        ]
        args = [
            "--project",
            str(a),
            "--project",
            str(b),
            "--project-root",
            str(a.parent),
            "--config",
            self.file(
                {
                    "project_aliases": {"Alpha": ["ExampleMarker"]},
                    "deny_apps": ["Blocked"],
                }
            ),
        ]
        report = self.run_review(*args)
        self.assertEqual([i["foreground_seconds"] for i in report["projects"]], [40, 0])
        self.assertEqual(report["unassigned_seconds"], 20)
        self.assertEqual(report["projects"][0]["progress_lines"], {"PROGRESS.md": [1]})
        self.assertIsNone(report["projects"][1]["commits"])
        self.assertNotIn("CANARY", self.run_review(*args, fmt="markdown"))

    def test_session_matching_excludes_children_wrong_day_and_duplicate_titles(self):
        folder = self.folder / "Alpha"
        folder.mkdir()
        root = self.folder / "sessions"
        old = root / "2025/12/01"
        old.mkdir(parents=True)
        for key, source, stamp in [
            ("main", "vscode", self.time),
            ("child", {"subagent": {}}, self.time),
            ("earlier", "vscode", "2026-01-01T15:59:59Z"),
        ]:
            header = {
                "type": "session_meta",
                "payload": {"id": key, "source": source, "cwd": str(folder)},
            }
            event = {
                "type": "event_msg",
                "payload": {"type": "task_started"},
                "timestamp": stamp,
            }
            (old / f"rollout-{key}.jsonl").write_text(
                "\n".join(map(json.dumps, [header, event, event])), encoding="utf-8"
            )
            os.utime(old / f"rollout-{key}.jsonl", (1767283300, 1767283300))
        name = "CANARY thread"
        self.windows[:] = [self.event(app="ChatGPT", title=name)]
        index = self.file(
            json.dumps({"id": "main", "thread_name": name}), "index.jsonl"
        )
        args = [
            "--project",
            str(folder),
            "--project-root",
            str(folder.parent),
            "--codex-sessions",
            str(root),
            "--session-index",
            index,
        ]
        report = self.run_review(*args)
        self.assertEqual(report["projects"][0]["codex_sessions"], 1)
        self.assertEqual(report["projects"][0]["foreground_seconds"], 60)
        self.assertNotIn(name, str(report))
        with open(index, "a", encoding="utf-8") as stream:
            stream.write("\n" + json.dumps({"id": "another", "thread_name": name}))
        self.assertEqual(self.run_review(*args)["unassigned_seconds"], 60)

    def test_git_boundaries_and_no_time_from_commits(self):
        from summary_core import projects

        folder = self.folder / "Alpha"
        (folder / ".git").mkdir(parents=True)
        self.fetch.side_effect = review.ActivityWatchUnavailable()
        start = 1767283200
        with mock.patch.object(
            projects.subprocess,
            "check_output",
            return_value=f"{start} 1234567890abc\n{start + 86400} abcdef012345\n",
        ):
            report = self.run_review("--project", str(folder), "--project-root", str(folder.parent))
        self.assertEqual(report["projects"][0]["commits"], ["1234567890"])
        self.assertIsNone(report["active_seconds"])
        self.assertIsNone(report["unassigned_seconds"])

    def test_default_private_terms_and_time_zone(self):
        prefs = self.folder / ".config/computer-usage-summary"
        prefs.mkdir(parents=True)
        (prefs / "projects.json").write_text(
            json.dumps(
                {"timezone": "Asia/Shanghai", "project_terms": {"Alpha": ["canary"]}}
            )
        )
        with (
            mock.patch.object(pathlib.Path, "home", return_value=self.folder),
            contextlib.redirect_stdout(io.StringIO()) as out,
        ):
            cli.main(["--review", "--date", "2026-01-02", "--format", "json"])
            data = json.loads(out.getvalue())
            self.assertEqual(data["timezone"], "Asia/Shanghai")
            self.assertEqual(data["projects"][0]["active_minutes"], 1)
            self.assertNotIn("CANARY", str(data))
            self.assertEqual(self.run_review()["timezone"], "Asia/Singapore")
            self.assertIn("项目归因（标题匹配分钟）", self.run_review(fmt="markdown"))

    def test_title_conflicts_and_filters(self):
        cfg = self.file({"project_terms": {"Alpha": ["canary"], "Beta": ["Other"]}})
        self.windows.append(dict(self.event(app="Code", title="Other"), duration=30))
        self.assertEqual(
            self.run_review("--config", cfg)["projects"][0]["foreground_seconds"], 30
        )
        self.windows[0]["data"]["title"] = "CANARY Other"
        self.assertEqual(self.run_review("--config", cfg)["projects"], [])
        cfg = self.file({"project_terms": {"Alpha": ["CANARY"]}, "deny_apps": ["Code"]})
        self.assertEqual(self.run_review("--config", cfg)["projects"], [])

    def test_keyword_history_is_read_only_and_separates_first_sighting(self):
        from summary_core import keywords

        self.windows[0]["duration"] = 600
        states = [
            dict(
                self.event(status="not-afk"),
                timestamp="2026-01-01T16:01:00Z",
                duration=300,
            )
        ]
        with (
            mock.patch.object(
                keywords, "fetch_events", return_value=(self.windows, states)
            ),
            contextlib.redirect_stdout(io.StringIO()) as out,
        ):
            cli.main(
                [
                    "--history",
                    "--keyword",
                    "canary",
                    "--format",
                    "json",
                    "--timezone",
                    "Asia/Shanghai",
                ]
            )
            data = json.loads(out.getvalue())
            self.assertNotIn("CANARY", str(data))
            self.assertNotEqual(data["first_seen"], data["first_active"])
            self.assertEqual(data["first_5min_day"], "2026-01-02")
            self.assertEqual(data["active_seconds"], 300)


    def test_matter_summary_is_opt_in_and_feeds_ledger(self):
        self.windows = [
            dict(
                self.event(app="ChatGPT", title="Alpha|修复导出错误 - ChatGPT"),
                duration=360,
            )
        ]
        self.fetch.return_value = (
            self.windows,
            [dict(self.event(status="not-afk"), duration=360)],
        )
        off = self.run_review()
        self.assertNotIn("matter", off["patterns"]["blocks"][0])
        cfg = self.file(
            {"matter_summary": True, "project_terms": {"Alpha": ["alpha"]}}
        )
        on = self.run_review("--config", cfg)
        block = on["patterns"]["blocks"][0]
        self.assertEqual(block["matter"], "修复导出错误")
        self.assertEqual(block["projects"], ["Alpha"])
        text = self.run_review("--config", cfg, fmt="markdown")
        self.assertIn("Alpha：修复导出错误", text)
        self.assertIn("主要时间投入：Alpha：修复导出错误", text)
        self.assertTrue(
            any("修复导出错误" in item for item in on["suggestions"]),
            on["suggestions"],
        )
        self.assertIn("在岗跨度", text)
        self.assertIn("次日改进计划", text)
        self.assertNotIn("CANARY", text)
        # Hidden or URL titles never become matter.
        self.windows[0]["data"]["title"] = "Alpha|https://example.test/x"
        self.windows[0]["data"]["title"] = "Alpha|Bearer secret token"
        self.assertNotIn(
            "matter", self.run_review("--config", cfg)["patterns"]["blocks"][0]
        )


    def test_matter_gist_filters_noise(self):
        from summary_core import matter

        safe = lambda value: value
        self.assertEqual(matter.gist("询问", safe), "")
        self.assertEqual(matter.gist("新标签页", safe), "")
        self.assertEqual(matter.gist("热榜 - ChatGPT", safe), "热榜")
        self.assertEqual(matter.gist("https://example.test/x", safe), "")
        self.assertEqual(matter.gist("RubricKit|教师实用图文与映稿视频对接 - ChatGPT", safe), "教师实用图文与映稿视频对接")
        self.assertEqual(matter.gist("(3 封私信 3 条消息) 回复", safe), "")

    def test_matter_limit_is_thirty_chars_and_keeps_sensitive_filters(self):
        from summary_core import matter, review

        safe = lambda value: value
        # 13-char Chinese phrase is no longer cut at 12 characters.
        self.assertEqual(
            matter.browser_topic("RubricKit｜教师实用图文与映稿视频对接", safe, []),
            "教师实用图文与映稿视频对接",
        )
        self.assertEqual(
            matter.browser_topic("示例标题一二三四五六七八九十十一十二", safe, []),
            "示例标题一二三四五六七八九十十一十二",
        )
        # Truncation only happens above 30 characters; English keeps word boundaries.
        long_cn = "一二三四五六七八九十" * 4
        got = matter.browser_topic(long_cn, safe, [])
        self.assertEqual(got, long_cn[:30])
        self.assertEqual(len(got), 30)
        self.assertEqual(matter.gist(long_cn, safe), long_cn[:30])
        long_en = "DeploymentPlanner architecture with lots of extra words here"
        got_en = matter.browser_topic(long_en, safe, [])
        self.assertLessEqual(len(got_en), 30)
        self.assertTrue(long_en.startswith(got_en), got_en)
        self.assertEqual(long_en[len(got_en)], " ", got_en)
        # Sensitive-word filters stay active after the limit change.
        self.assertEqual(matter.gist("Alpha|https://example.test/x", review._safe), "")
        self.assertEqual(matter.gist("Alpha|Bearer secret token", review._safe), "")
        self.assertEqual(matter.gist("Alpha|登录后台 密码", review._safe), "")
        self.assertEqual(matter.gist("Alpha|password reset", review._safe), "")
        self.assertEqual(
            matter.browser_topic("登录页 · 示例", review._safe, []), ""
        )
        self.assertEqual(matter.browser_topic("新标签页", review._safe, []), "")
        self.assertTrue(matter.is_fragment("powered"))

    def test_ledger_app_column_uses_highest_cumulative_app_seconds(self):
        from summary_core import ledger

        report = {
            "date": "2026-01-02",
            "cutoff": "2026-01-02T10:00:00+08:00",
            "available": True,
            "patterns": {
                "switches": 1,
                "quick_returns": 0,
                "long_gaps": [],
                "blocks": [
                    {
                        "start": "2026-01-02T09:50:00+08:00",
                        "end": "2026-01-02T09:55:00+08:00",
                        "active_seconds": 300,
                        "switches": 1,
                        "category": "development",
                        "projects": [],
                        "title_seconds": {},
                        "app_seconds": {"AlphaApp": 200, "BetaApp": 100},
                    },
                    {
                        "start": "2026-01-02T09:55:00+08:00",
                        "end": "2026-01-02T10:00:00+08:00",
                        "active_seconds": 300,
                        "switches": 0,
                        "category": "development",
                        "projects": [],
                        "title_seconds": {},
                        "app_seconds": {"AlphaApp": 120, "BetaApp": 180},
                    },
                ],
            },
            "active_seconds": 600,
            "afk_seconds": 0,
            "untracked_seconds": 0,
            "title_projects": [],
        }
        rows = ledger.rows_for(report)
        self.assertEqual(rows[2][8], "应用")
        self.assertNotIn("活动类型", str(rows))
        row = next(r for r in rows if r[9] == "ActivityWatch" and "–" in str(r[0]))
        # Merged blocks: AlphaApp 320s vs BetaApp 280s, though block 2's top is BetaApp.
        self.assertEqual(row[8], "AlphaApp")

    def test_browser_topic_mechanical_mapping_and_fallback(self):
        from summary_core import matter

        safe = lambda value: value
        topics = matter.parse_topics(
            [
                {
                    "phrases": ["示例", "导购"],
                    "label": "示例截流导购",
                    "example": "示例开始截流了 要颠覆整个导购",
                }
            ]
        )
        self.assertEqual(
            matter.browser_topic("示例开始截流了 要颠覆整个导购", safe, topics),
            "示例截流导购",
        )
        self.assertEqual(
            matter.browser_topic("示例页面 · Skill 详情", safe, topics), "示例页面"
        )
        self.assertEqual(
            matter.browser_topic("示例_子页_说明 Figma", safe, topics), "说明 Figma"
        )
        self.assertEqual(
            matter.browser_topic("部署流程与发布说明加长标题测试", safe, []),
            "部署流程与发布说明加长标题测试",
        )
        word = matter.browser_topic("DeploymentPlanner architecture", safe, [])
        self.assertTrue(word.startswith("DeploymentPlanner"), word)
        # Spaced hyphen separates; filler-only segment is dropped and case kept.
        self.assertEqual(
            matter.browser_topic("DemoBrand - AI-Powered", safe, []), "DemoBrand"
        )
        self.assertEqual(
            matter.browser_topic("Demo-Brand - AI-Powered", safe, []),
            "Demo-Brand",
        )
        self.assertEqual(
            matter.browser_topic(
                "DemoBrand - AI-powered grading and feedback assistant", safe, []
            ),
            "AI-powered grading and",
        )
        # All-filler title falls back to the whole string, not a split fragment.
        self.assertEqual(
            matter.browser_topic("AI-Powered", safe, []), "AI-Powered"
        )
        self.assertTrue(matter.is_fragment("powered"))
        self.assertTrue(matter.is_fragment("AI-Powered"))
        self.assertFalse(matter.is_fragment("DemoBrand"))
        self.assertEqual(matter.browser_topic("新标签页", safe, topics), "")
        self.assertRaises(
            ValueError, matter.parse_topics, [{"phrases": [], "label": "x"}]
        )
        self.assertRaises(
            ValueError,
            matter.parse_topics,
            [{"phrases": ["x"], "label": "bad http://example.test"}],
        )
        self.assertRaises(
            ValueError,
            matter.parse_topics,
            [{"phrases": ["x"], "label": "x", "extra": 1}],
        )

    def test_ledger_ignores_generic_topic_fragment(self):
        from summary_core import ledger

        report = {
            "date": "2026-01-02",
            "cutoff": "2026-01-02T10:00:00+08:00",
            "available": True,
            "patterns": {
                "switches": 1,
                "quick_returns": 0,
                "long_gaps": [],
                "blocks": [
                    {
                        "start": "2026-01-02T09:50:00+08:00",
                        "end": "2026-01-02T10:00:00+08:00",
                        "active_seconds": 600,
                        "switches": 1,
                        "category": "browsing",
                        "projects": [],
                        "title_seconds": {},
                        "topic": "powered",
                        "topic_seconds": 600,
                    }
                ],
            },
            "active_seconds": 600,
            "afk_seconds": 0,
            "untracked_seconds": 0,
            "title_projects": [],
        }
        rows = ledger.rows_for(report)
        row = next(r for r in rows if "–" in str(r[0]))
        self.assertEqual(row[1], "网页浏览")
        self.assertEqual(row[3], "—")
        conclusion = next(r for r in rows if r[0] == "1")[1]
        self.assertNotIn("powered", conclusion.lower())

    def test_browser_row_uses_topic_and_excludes_project_attribution(self):
        base = dt.datetime.fromisoformat(self.time.replace("Z", "+00:00"))
        self.windows[:] = [
            {
                "timestamp": base.isoformat(),
                "duration": 300,
                "data": {"app": "ego lite", "title": "示例站点 · Skill 详情"},
            },
            {
                "timestamp": (base + dt.timedelta(seconds=400)).isoformat(),
                "duration": 300,
                "data": {"app": "Code", "title": "示例项目"},
            },
        ]
        self.fetch.return_value = (
            self.windows,
            [
                {
                    "timestamp": base.isoformat(),
                    "duration": 700,
                    "data": {"status": "not-afk"},
                }
            ],
        )
        result = self.run_review(
            "--config",
            self.file(
                {
                    "matter_summary": True,
                    "project_terms": {"Alpha": ["示例"]},
                    "deny_apps": [],
                }
            ),
        )
        self.assertEqual(
            [row["project"] for row in result["title_projects"]], ["Alpha"]
        )
        self.assertEqual(result["title_projects"][0]["foreground_seconds"], 600)
        rows = result["ledger"]
        self.assertEqual(rows[2][8], "应用")
        browsing = next(r for r in rows if r[8] == "ego lite")
        self.assertEqual(browsing[3], "标题匹配")
        self.assertEqual(browsing[1], "示例站点")
        self.assertEqual(browsing[7], "Alpha")
        self.assertEqual(browsing[4], "前台活跃 00:05:00")
        other = next(r for r in rows if r[8] == "Code")
        self.assertEqual(other[3], "标题匹配")
        self.assertIn("Alpha", other[7])
        scope = next(r for r in rows if r[0] == "归因范围")[1]
        self.assertIn("网页浏览行「事项」命中项目名或关键词时计入对应项目", scope)
        mapped = self.run_review(
            "--config",
            self.file(
                {
                    "browser_topics": [
                        {
                            "phrases": ["示例站点"],
                            "label": "重排主题",
                            "example": "示例站点 · Skill 详情",
                        }
                    ]
                },
                "topics.json",
            ),
        )
        row = next(r for r in mapped["ledger"] if r[8] == "ego lite")
        self.assertEqual(row[1], "重排主题")
        self.assertEqual(row[3], "事项已识别")
        self.assertEqual(row[7], "")

    def test_browser_topic_matches_project_name_or_term_else_unattributed(self):
        base = dt.datetime.fromisoformat(self.time.replace("Z", "+00:00"))
        self.windows[:] = [
            {
                "timestamp": base.isoformat(),
                "duration": 300,
                "data": {"app": "ego lite", "title": "无关页面 · Skill 详情"},
            },
            {
                "timestamp": (base + dt.timedelta(seconds=400)).isoformat(),
                "duration": 300,
                "data": {"app": "ego lite", "title": "示例项目 · 详情"},
            },
            {
                "timestamp": (base + dt.timedelta(seconds=800)).isoformat(),
                "duration": 300,
                "data": {"app": "ego lite", "title": "DemoBrand - AI-Powered"},
            },
        ]
        self.fetch.return_value = (
            self.windows,
            [
                {
                    "timestamp": base.isoformat(),
                    "duration": 1200,
                    "data": {"status": "not-afk"},
                }
            ],
        )
        result = self.run_review(
            "--config",
            self.file(
                {
                    "project_terms": {"Alpha": ["示例"], "DemoBrand": ["unused"]},
                    "browser_topics": [
                        {"phrases": ["无关页面"], "label": "无关页面"}
                    ],
                }
            ),
        )
        rows = [
            r
            for r in result["ledger"]
            if r[9] == "ActivityWatch" and "–" in str(r[0])
        ]
        by_item = {r[1]: r for r in rows}
        self.assertEqual(by_item["无关页面"][3], "事项已识别")
        self.assertEqual(by_item["无关页面"][7], "")
        self.assertEqual(by_item["示例项目"][3], "标题匹配")
        self.assertEqual(by_item["示例项目"][7], "Alpha")
        self.assertEqual(by_item["DemoBrand"][3], "标题匹配")
        self.assertEqual(by_item["DemoBrand"][7], "DemoBrand")
        totals = {r["project"]: r["foreground_seconds"] for r in result["title_projects"]}
        self.assertEqual(totals, {"Alpha": 300, "DemoBrand": 300})
        self.assertNotIn("主题", str(result["ledger"]))

    def test_match_topic_name_term_and_ambiguity(self):
        from summary_core import keywords

        safe = lambda value: value
        self.assertEqual(
            keywords.match_topic("示例站点", {"Alpha": ["示例"]}, safe), "Alpha"
        )
        self.assertEqual(
            keywords.match_topic("映稿", {"映稿": ["yinggao"]}, safe), "映稿"
        )
        self.assertEqual(
            keywords.match_topic("Alpha 页面", {"Alpha": ["unused"]}, safe), "Alpha"
        )
        tie = {"Alpha": ["共享词"], "Beta": ["共享词"]}
        self.assertEqual(keywords.match_topic("共享词", tie, safe), "")
        self.assertEqual(
            keywords.match_topic("无关页面", {"Alpha": ["示例"]}, safe), ""
        )

    def test_browser_topic_fallback_never_empty_and_config_rejected(self):
        self.windows[:] = [
            dict(
                self.event(app="ego lite", title="新标签页"),
                duration=300,
            )
        ]
        self.fetch.return_value = (
            self.windows,
            [dict(self.event(status="not-afk"), duration=300)],
        )
        data = self.run_review("--config", self.file({"browser_topics": []}))
        row = next(
            r
            for r in data["ledger"]
            if r[9] == "ActivityWatch" and "–" in str(r[0])
        )
        self.assertEqual(row[8], "ego lite")
        self.assertEqual(row[1], "网页浏览")
        self.assertEqual(row[3], "—")
        with (
            contextlib.redirect_stderr(io.StringIO()),
            self.assertRaises(SystemExit),
        ):
            self.run_review(
                "--config",
                self.file({"browser_topics": [{"phrases": [], "label": "x"}]}),
            )

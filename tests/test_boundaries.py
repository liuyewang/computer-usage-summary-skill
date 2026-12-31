import io
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(
    0,
    str(Path(__file__).resolve().parents[1] / "skills/computer-usage-summary/scripts"),
)
from summary_core import doctor, models, source


class BoundaryTests(unittest.TestCase):
    def test_fixed_api_and_routes(self):
        with (
            mock.patch("urllib.request.urlopen") as remote,
            mock.patch("http.client.HTTPConnection") as http,
        ):
            for api, path in (
                ("https://outside.invalid", "/info"),
                (source.API, "//elsewhere"),
                (source.API, "/buckets/../events"),
                (source.API, "/foo"),
            ):
                with self.subTest(path=path), self.assertRaises(ValueError):
                    source.get_json(path, api)
            http.assert_not_called()
            remote.assert_not_called()

    def test_no_proxy_or_redirect(self):
        with (
            mock.patch.dict(os.environ, {"http_proxy": "http://outside.invalid"}),
            mock.patch("urllib.request.urlopen") as remote,
            mock.patch("http.client.HTTPConnection") as http,
        ):
            client = http.return_value
            client.getresponse.return_value.status = 302
            with self.assertRaises(OSError):
                doctor._get("/info")
            remote.assert_not_called()
            http.assert_called_once_with("127.0.0.1", 5600, timeout=4.0)
            client.request.assert_called_once_with("GET", "/api/0/info")
            client.close.assert_called_once()
            data = io.BytesIO(b"{}")
            data.status = 200
            client.getresponse.return_value = data
            self.assertEqual(source.get_json("/buckets/"), {})

    def test_sensitive_local_titles(self):
        for text in (
            "Bearer EXAMPLE",
            "登录 123456",
            "password: example",
            "someone@example.test",
            "api_key:example",
            "验证码 551122",
            "file:///private/example",
            "4111 1111 1111 1111",
        ):
            with self.subTest(text=text):
                self.assertIn(
                    models.normalize_title(text), ("[已隐藏]", "[URL omitted]")
                )
        self.assertTrue(models.safe_cell("  =1+2").startswith("'"))

    def test_cli_hides_outside_text_by_default(self):
        from summary_core import cli

        events = [
            {
                "timestamp": "2025-01-01T01:00:00+00:00",
                "duration": 300,
                "data": {"app": "Safari", "title": "External Canary"},
            }
        ]
        afk = [dict(events[0], data={"status": "not-afk"})]
        with (
            mock.patch.object(cli, "fetch_events", return_value=(events, afk)),
            mock.patch("summary_core.keywords.configuration", return_value={}),
        ):
            for options in ([], ["--include-titles"]):
                with mock.patch("sys.stdout", new_callable=io.StringIO) as output:
                    cli.main(
                        [
                            "--date",
                            "2025-01-01",
                            "--timezone",
                            "UTC",
                            "--format",
                            "json",
                        ]
                        + options
                    )
                    self.assertEqual(
                        "External Canary" in output.getvalue(), bool(options)
                    )


class TitleOutputTests(unittest.TestCase):
    durations = (30, 119, 120, 121, 300)

    def run_summary(self, *options):
        from summary_core import cli

        windows = [
            {
                "timestamp": f"2025-01-{day:02}T{hour:02}:00:00+00:00",
                "duration": seconds,
                "data": {"app": "Safari", "title": f"Outside canary {day} {seconds}"},
            }
            for day in (1, 2)
            for hour, seconds in enumerate(self.durations, 1)
        ]
        active = [dict(w, data={"status": "not-afk"}) for w in windows]
        with (
            mock.patch.object(cli, "fetch_events", return_value=(windows, active)),
            mock.patch(
                "summary_core.review.fetch_events", return_value=(windows, active)
            ),
            mock.patch("summary_core.keywords.configuration", return_value={}),
            mock.patch("sys.stdout", new_callable=io.StringIO) as output,
        ):
            self.assertEqual(cli.main(["--timezone", "UTC", *options]), 0)
        return output.getvalue()

    def test_root_and_all_days_title_privacy_across_thresholds(self):
        for threshold in (None, 0, 30, 119, 120.5, 300, 301):
            options = [] if threshold is None else ["--min-tab-seconds", str(threshold)]
            minimum = 120 if threshold is None else threshold
            raw = self.run_summary(
                "--start",
                "2025-01-01",
                "--end",
                "2025-01-02",
                "--format",
                "json",
                *options,
            )
            result = json.loads(raw)
            self.assertEqual(len(result["days"]), 2)
            for index, part in enumerate([result, *result["days"]]):
                with self.subTest(threshold=threshold, part=index):
                    copies = 1 if index else 2
                    self.assertEqual(
                        len(part["browser_pages_all"]), len(self.durations) * copies
                    )
                    self.assertEqual(
                        len(part["timeline"]), len(self.durations) * copies
                    )
                    below = [n for n in self.durations if n < minimum]
                    self.assertEqual(
                        part["browser_short_visits"]["count"], len(below) * copies
                    )
                    self.assertEqual(
                        part["browser_short_visits"]["active_seconds"],
                        sum(below) * copies,
                    )
                    self.assertEqual(
                        len(part["browser_pages"]),
                        (len(self.durations) - len(below)) * copies,
                    )
                    for key in ("timeline", "browser_pages", "browser_pages_all"):
                        self.assertTrue(
                            all(row["title"] == "[已隐藏]" for row in part[key]), key
                        )
            with self.subTest(threshold=threshold):
                self.assertNotIn("Outside canary", raw)

    def test_tables_formats_and_review_do_not_expose_titles(self):
        date = ["--date", "2025-01-01"]
        for table in (
            "report",
            "summary",
            "daily",
            "categories",
            "apps",
            "browser",
            "timeline",
        ):
            for fmt in ("json", "markdown", "csv", "tsv"):
                with self.subTest(table=table, fmt=fmt):
                    raw = self.run_summary(*date, "--format", fmt, "--table", table)
                    self.assertTrue(raw)
                    self.assertNotIn("Outside canary", raw)
        for fmt in ("json", "markdown"):
            for scope in (date, ["--start", "2025-01-01", "--end", "2025-01-02"]):
                with self.subTest(review=scope, fmt=fmt):
                    self.assertNotIn(
                        "Outside canary",
                        self.run_summary(*scope, "--review", "--format", fmt),
                    )

    def test_file_and_title_free_tables_even_on_opt_in(self):
        args = ["--date", "2025-01-01", "--format", "json"]
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "report.json"
            self.run_summary(*args, "--output-root", tmp, "--output", str(path))
            self.assertNotIn("Outside canary", path.read_text(encoding="utf-8"))
        for table in ("apps", "daily", "categories", "summary"):
            self.assertNotIn(
                "Outside canary",
                self.run_summary(*args, "--include-titles", "--table", table),
            )

    def test_renderers_default_safe_without_mutating_opt_in_data(self):
        from summary_core import render

        raw = self.run_summary(
            "--date", "2025-01-01", "--format", "json", "--include-titles"
        )
        report = json.loads(raw)
        self.assertIn("Outside canary 1 30", raw)
        self.assertNotIn(
            "Outside canary", render.render_table(report, "json", "report")
        )
        self.assertNotIn("Outside canary", render.render_report(report, "markdown"))
        self.assertNotIn("Outside canary", str(render.table_data(report, "timeline")))
        self.assertEqual(json.loads(raw), report)
        self.assertIn(
            "Outside canary 1 300",
            self.run_summary("--date", "2025-01-01", "--include-titles"),
        )

import contextlib
import io
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills" /
                       "computer-usage-summary" / "scripts"))
from summary_core import cli


class ReportObserver(unittest.TestCase):
    def test_coverage(self):
        events = []
        with patch.object(cli, "fetch_events", return_value=([], [])), \
                contextlib.redirect_stdout(io.StringIO()):
            for seconds in (0, 60):
                with patch.object(cli, "summarize_period", side_effect=lambda *a, seconds=seconds: {
                    "coverage_seconds": seconds, "browser_pages": []
                }), patch.object(cli, "render_table", return_value="demo"):
                    cli.main(["--timezone", "UTC"], on_report=lambda: events.append(1))
        self.assertEqual(events, [1])

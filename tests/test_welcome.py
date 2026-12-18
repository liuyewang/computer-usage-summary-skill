import contextlib
import io
import pathlib
import sys
import unittest

SCRIPTS = (
    pathlib.Path(__file__).resolve().parents[1]
    / "skills/computer-usage-summary/scripts"
)
sys.path.insert(0, str(SCRIPTS))
from summary_core import cli, welcome


class WelcomeTests(unittest.TestCase):
    def test_card_covers_start_steps_and_examples(self):
        with contextlib.redirect_stdout(io.StringIO()) as out:
            status = cli.main(["--welcome"])
        text = out.getvalue()
        self.assertEqual(status, 0)
        self.assertIn("能做什么", text)
        self.assertIn("--doctor", text)
        self.assertIn("总结一下我今天做了什么", text)
        self.assertIn("完全磁盘访问权限", text)
        self.assertTrue(welcome.render().startswith("电脑使用复盘"))


if __name__ == "__main__":
    unittest.main()

import os
import pathlib
import sys
import tempfile
import unittest

SCRIPTS = (
    pathlib.Path(__file__).resolve().parents[1]
    / "skills/computer-usage-summary/scripts"
)
sys.path.insert(0, str(SCRIPTS))
from summary_core import cli, output, projects


class OutputSafetyTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = pathlib.Path(self.tmp.name) / "root"
        self.root.mkdir()
        self.other = pathlib.Path(self.tmp.name) / "other"
        self.other.mkdir()
        self.old = os.getcwd()
        os.chdir(self.root)

    def tearDown(self):
        os.chdir(self.old)
        self.tmp.cleanup()

    def test_writes_inside_current_directory(self):
        target = output.write_output("report.md", "hello")
        self.assertEqual(target.read_text(), "hello")

    def test_refuses_to_overwrite_existing_file(self):
        output.write_output("report.md", "first")
        with self.assertRaises(ValueError) as caught:
            output.write_output("report.md", "second")
        self.assertIn("拒绝覆盖", str(caught.exception))
        self.assertEqual((self.root / "report.md").read_text(), "first")

    def test_refuses_paths_outside_authorized_roots(self):
        target = str(self.other / "out.md")
        with self.assertRaises(ValueError) as caught:
            output.write_output(target, "x")
        self.assertIn("不在授权目录内", str(caught.exception))
        output.write_output(target, "x", roots=[str(self.other)])

    def test_refuses_symlinked_target(self):
        real = self.root / "real.md"
        real.write_text("keep")
        link = self.root / "link.md"
        link.symlink_to(real)
        with self.assertRaises(ValueError) as caught:
            output.write_output(str(link), "x")
        self.assertIn("符号链接", str(caught.exception))
        self.assertEqual(real.read_text(), "keep")

    def test_welcome_output_uses_authorized_root_and_refuses_overwrite(self):
        self.assertEqual(
            cli.main(["--welcome", "--output", str(self.other / "card.md")]), 2
        )
        self.assertFalse((self.other / "card.md").exists())
        code = cli.main(["--welcome", "--output", "card.md"])
        self.assertEqual(code, 0)
        self.assertTrue((self.root / "card.md").read_text(encoding="utf-8").startswith("电脑使用复盘"))
        self.assertEqual(cli.main(["--welcome", "--output", "card.md"]), 2)


class ProjectRootTests(unittest.TestCase):
    def test_project_outside_authorized_root_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = pathlib.Path(tmp) / "project"
            folder.mkdir()
            other = pathlib.Path(tmp) / "elsewhere"
            other.mkdir()
            with self.assertRaises(ValueError) as caught:
                projects.collect_projects(
                    [str(folder)],
                    None,
                    None,
                    {},
                    None,
                    None,
                    None,
                    None,
                    None,
                    None,
                    None,
                    None,
                    roots=[str(other)],
                )
            self.assertIn("授权根目录", str(caught.exception))


if __name__ == "__main__":
    unittest.main()

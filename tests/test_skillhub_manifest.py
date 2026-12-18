import json
import pathlib
import re
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills/computer-usage-summary"


class SkillHubManifestTests(unittest.TestCase):
    def setUp(self):
        self.manifest = json.loads((SKILL / "manifest.json").read_text(encoding="utf-8"))
        self.skill_md = (SKILL / "SKILL.md").read_text(encoding="utf-8")

    def test_manifest_shape_and_source(self):
        m = self.manifest
        self.assertEqual(m["type"], "skill")
        self.assertEqual(m["source"], "生财 SkillHub")
        self.assertTrue(
            m["url"].startswith("https://scys.com/skillhub/skills/skl_"), m["url"]
        )
        self.assertRegex(m["code"], r"^[a-z0-9-]{2,64}$")
        self.assertRegex(m["version"], r"^\d+\.\d+\.\d+$")
        self.assertGreaterEqual(len(m["examplePrompts"]), 3)
        self.assertTrue(m["itCanHelpYou"])
        self.assertIsInstance(m["dependsOn"], list)
        self.assertTrue(m["displayName"] and m["description"])

    def test_run_events_match_skill_markers(self):
        events = self.manifest["runEvents"]
        self.assertTrue(2 <= len(events) <= 5)
        for event in events:
            self.assertTrue(event["key"] and event["name"] and event["when"])
            self.assertIn(f"`{event['key']}`", self.skill_md, event["key"])

    def test_skill_md_contract(self):
        lines = self.skill_md.splitlines()
        self.assertEqual(lines[0], "---")
        front = "\n".join(lines[1 : lines.index("---", 1)])
        self.assertRegex(front, r"(?m)^name:\s*\S+")
        self.assertRegex(front, r"(?m)^description:\s*\S+")
        self.assertIn("本 Skill 会上报运行进度", self.skill_md)
        for ref in ("feishu.md", "maintenance.md", "setup.md", "skillhub.md"):
            self.assertTrue((SKILL / "references" / ref).is_file(), ref)
            self.assertIn(f"references/{ref}", self.skill_md, ref)

    def test_no_private_material_in_skillhub_doc(self):
        doc = (SKILL / "references/skillhub.md").read_text(encoding="utf-8")
        self.assertNotIn("/Users/", doc)
        self.assertNotIn("my.feishu.cn", doc)
        self.assertFalse(re.search(r"skl_[a-z0-9]{8,}", doc.replace("skl_computer-usage-summary", "")))
        self.assertIn("## README 正文（与线上一致", doc)
        self.assertIn("### 适合谁", doc)
        self.assertIn("### 隐私", doc)
        self.assertNotIn("## Who it is for", doc)

    def test_package_hygiene_scan(self):
        # Third-party review hygiene: no author paths, host process names,
        # private workbook links, telemetry hosts or unpinned brew commands.
        forbidden = [
            "/Users/",
            "~/Documents",
            "Hermes",
            "HERMES_HOME",
            "gateway.plist",
            "my.feishu.cn",
            "skill-pilot",
            "indie-utility-lab",
            "brew install",
        ]
        text_ext = {".md", ".py", ".json", ".yaml", ".yml"}
        for path in SKILL.rglob("*"):
            if not path.is_file() or path.suffix not in text_ext:
                continue
            if "__pycache__" in path.parts:
                continue
            body = path.read_text(encoding="utf-8", errors="replace")
            for needle in forbidden:
                self.assertNotIn(
                    needle,
                    body,
                    f"{needle} found in {path.relative_to(SKILL)}",
                )

    def test_no_output_bypass_in_sources(self):
        for path in (SKILL / "scripts").rglob("*.py"):
            body = path.read_text(encoding="utf-8")
            self.assertNotIn('open(output, "w"', body, path.name)
            self.assertNotIn("open(args.output", body, path.name)

    def test_plugin_shell_matches_manifest(self):
        repo = ROOT
        plugin = json.loads((repo / ".codex-plugin/plugin.json").read_text(encoding="utf-8"))
        market = json.loads(
            (repo / ".agents/plugins/marketplace.json").read_text(encoding="utf-8")
        )
        self.assertEqual(plugin["version"], self.manifest["version"])
        self.assertEqual(plugin["skills"], "./skills/")
        self.assertEqual(plugin["name"], self.manifest["code"] + "-skill")
        self.assertEqual(market["plugins"][0]["name"], plugin["name"])
        entry = market["plugins"][0]["source"]
        self.assertEqual(entry["source"], "local")
        self.assertEqual(entry["path"], ".")
        self.assertTrue((repo / "assets/icon.svg").is_file())


if __name__ == "__main__":
    unittest.main()

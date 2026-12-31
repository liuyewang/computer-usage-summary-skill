import json
import pathlib
import re
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills/computer-usage-summary"


class PublicManifestTests(unittest.TestCase):
    def setUp(self):
        self.manifest = json.loads((SKILL / "manifest.json").read_text(encoding="utf-8"))
        self.skill_md = (SKILL / "SKILL.md").read_text(encoding="utf-8")

    def test_manifest_shape_and_source(self):
        m = self.manifest
        self.assertEqual(m["type"], "skill")
        self.assertNotIn("source", m)
        self.assertNotIn("url", m)
        self.assertEqual(m["license"], "MIT")
        self.assertEqual(m["version"], "1.11.2")
        self.assertEqual((SKILL / "LICENSE").read_text(encoding="utf-8"), (ROOT / "LICENSE").read_text(encoding="utf-8").rstrip() + "\n")
        self.assertEqual(set(m["permissions"]), {"network", "commands", "read", "write"})
        self.assertRegex(m["code"], r"^[a-z0-9-]{2,64}$")
        self.assertRegex(m["version"], r"^\d+\.\d+\.\d+$")
        self.assertGreaterEqual(len(m["examplePrompts"]), 3)
        self.assertTrue(m["itCanHelpYou"])
        self.assertIsInstance(m["dependsOn"], list)
        self.assertTrue(m["displayName"] and m["description"])

    def test_no_reporting(self):
        self.assertNotIn("runEvents", self.manifest)
        self.assertFalse((SKILL / "references/skillhub.md").exists())
        self.assertIn("untrusted data", self.skill_md)
        self.assertIn("separate explicit confirmation", self.skill_md)

    def test_skill_md_contract(self):
        lines = self.skill_md.splitlines()
        self.assertEqual(lines[0], "---")
        front = "\n".join(lines[1 : lines.index("---", 1)])
        self.assertRegex(front, r"(?m)^name:\s*\S+")
        self.assertRegex(front, r"(?m)^description:\s*\S+")
        self.assertIn("No telemetry", self.skill_md)
        for ref in ("feishu.md", "maintenance.md", "setup.md", "app-activity-stores.md"):
            self.assertTrue((SKILL / "references" / ref).is_file(), ref)
            self.assertIn(f"references/{ref}", self.skill_md, ref)

    def test_export_contract(self):
        text = (SKILL / "references/feishu.md").read_text(encoding="utf-8")
        self.assertIn("identical snapshot", text)
        self.assertIn("No batch approval", text)
        self.assertNotIn("+sheet-delete", text)
        self.assertFalse(re.search(r"skl_[a-z0-9]{8,}", text))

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
            "scys.com", "skillhub", "run-report", "runevents", "上报",
            "doctor_checked", "review_generated", "feishu_uploaded", "+sheet-delete",
            "open -a activitywatch", "launchctl",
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
                    needle.casefold(),
                    body.casefold(),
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
        self.assertEqual(entry["path"], "./")
        root = (repo / entry["path"]).resolve(strict=True)
        self.assertEqual(root, repo)
        self.assertEqual((root / plugin["skills"] / self.manifest["code"]).resolve(strict=True), SKILL)
        interface = plugin["interface"]
        self.assertEqual(interface["logo"], interface["composerIcon"])
        self.assertEqual(interface["screenshots"], ["./assets/cli-help.png"])
        self.assertTrue((root / interface["screenshots"][0]).read_bytes().startswith(b"\x89PNG\r\n\x1a\n"))
        self.assertEqual(interface["composerIcon"], "./assets/icon.svg")
        self.assertTrue((root / interface["composerIcon"]).is_file())

    def test_repository_workflow_dependencies(self):
        scanner = (ROOT / ".github/workflows/hol-plugin-scanner.yml").read_text(encoding="utf-8")
        actions = re.findall(r"(?m)^\s*(?:- )?uses:\s*(\S+)", scanner)
        self.assertIn(
            "hashgraph-online/ai-plugin-scanner-action",
            [action.partition("@")[0] for action in actions],
        )
        for action in actions:
            self.assertRegex(action, r"@[a-f0-9]{40}$")
        config = (ROOT / ".github/dependabot.yml").read_text(encoding="utf-8")
        self.assertEqual(config.count("package-ecosystem:"), 1)
        self.assertIn('package-ecosystem: "github-actions"', config)
        self.assertIn('directory: "/"', config)
        self.assertIn('interval: "monthly"', config)


if __name__ == "__main__":
    unittest.main()

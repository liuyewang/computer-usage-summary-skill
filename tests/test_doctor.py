import datetime as dt
import pathlib
import sys
import unittest
from unittest import mock

SCRIPTS = (
    pathlib.Path(__file__).resolve().parents[1]
    / "skills/computer-usage-summary/scripts"
)
sys.path.insert(0, str(SCRIPTS))
from summary_core import doctor

FRESH = "2026-12-18T12:00:00+00:00"
STALE = "2026-12-18T11:00:00+00:00"
NOW = dt.datetime.fromisoformat(FRESH).timestamp() + 40


def buckets(updated=FRESH, kinds=("currentwindow", "afkstatus")):
    name = {"currentwindow": "window", "afkstatus": "afk"}
    return {
        f"aw-watcher-{name[kind]}_host": {
            "hostname": "host",
            "type": kind,
            "last_updated": updated,
        }
        for kind in kinds
    }


def fake_get(data):
    def inner(path, timeout=4.0):
        if path == "/info":
            return {"version": "v1", "hostname": "host"}
        return data

    return inner


class DoctorTests(unittest.TestCase):
    def collect(self, get, isdir=True, exists=False, readable=False):
        with (
            mock.patch.object(doctor, "_get", side_effect=get),
            mock.patch.object(doctor.platform, "system", return_value="Darwin"),
            mock.patch.object(doctor.os.path, "isdir", return_value=isdir),
            mock.patch.object(doctor.os.path, "exists", return_value=exists),
            mock.patch.object(doctor.os, "access", return_value=readable),
        ):
            return doctor.collect(now=NOW, requested_zone="Asia/Shanghai")

    def test_ok_when_server_buckets_fresh(self):
        data = self.collect(fake_get(buckets()))
        self.assertTrue(data["ok"])
        ids = {c["id"]: c for c in data["checks"]}
        self.assertEqual(ids["fresh-window"]["status"], "ok")
        self.assertIn("0.7 分钟前", ids["fresh-window"]["detail"])
        self.assertEqual(data["next_steps"], [])
        self.assertEqual(data["timezone"], "Asia/Shanghai")

    def test_failed_server_gives_install_and_permission_steps(self):
        data = self.collect(OSError("connection refused"), isdir=False)
        self.assertFalse(data["ok"])
        steps = " ".join(data["next_steps"])
        self.assertIn("activitywatch/releases/tag/v0.14.4", steps)
        self.assertIn("启动采集前须单独确认", steps)
        self.assertNotIn("open -a", steps)
        self.assertIn("辅助功能", steps)
        text = doctor.render(data)
        self.assertIn("结论：未通过", text)
        self.assertTrue(any(line.startswith("- 下一步：") for line in text.splitlines()))
        self.assertIn('"ok": false', doctor.render(data, fmt="json"))

    def test_stale_bucket_fails_with_restart_step(self):
        data = self.collect(fake_get(buckets(STALE)))
        self.assertFalse(data["ok"])
        self.assertIn("超过 10 分钟未更新", doctor.render(data))
        self.assertIn("重启监测器须单独确认", " ".join(data["next_steps"]))
        self.assertNotIn("open -a", doctor.render(data))

    def test_missing_bucket_fails(self):
        data = self.collect(fake_get(buckets(kinds=("currentwindow",))))
        self.assertFalse(data["ok"])
        self.assertIn("缺少 afk 桶", doctor.render(data))

    def test_invalid_config_fails_with_fix_step(self):
        with (
            mock.patch.object(doctor, "_get", side_effect=fake_get(buckets())),
            mock.patch.object(doctor.platform, "system", return_value="Darwin"),
            mock.patch.object(doctor.os.path, "isdir", return_value=True),
            mock.patch.object(doctor.os.path, "exists", return_value=False),
            mock.patch.object(doctor.os.path, "isfile", return_value=True),
            mock.patch("builtins.open", side_effect=ValueError("bad json")),
        ):
            data = doctor.collect(now=NOW, requested_zone="Asia/Shanghai")
        self.assertFalse(data["ok"])
        self.assertIn("项目词表无法解析", doctor.render(data))
        self.assertTrue(any("projects.json" in step for step in data["next_steps"]))

    def test_unknown_config_key_is_reported(self):
        payload = '{"timezone":"Asia/Shanghai","typo_key":1}'
        with (
            mock.patch.object(doctor, "_get", side_effect=fake_get(buckets())),
            mock.patch.object(doctor.platform, "system", return_value="Darwin"),
            mock.patch.object(doctor.os.path, "isdir", return_value=True),
            mock.patch.object(doctor.os.path, "exists", return_value=False),
            mock.patch.object(doctor.os.path, "isfile", return_value=True),
            mock.patch.object(
                doctor, "open", mock.mock_open(read_data=payload), create=True
            ),
        ):
            data = doctor.collect(now=NOW, requested_zone="Asia/Shanghai")
        self.assertFalse(data["ok"])
        self.assertIn("typo_key", doctor.render(data))

    def test_failure_with_readable_screen_time_offers_trial(self):
        data = self.collect(OSError("down"), isdir=False, exists=True, readable=True)
        self.assertFalse(data["ok"])
        self.assertIn("--trial", " ".join(data["next_steps"]))

    def test_screen_time_probe_never_reads_contents(self):
        data = self.collect(fake_get(buckets()), exists=True, readable=True)
        checks = {c["id"]: c for c in data["checks"]}
        self.assertIn("screentime", checks)
        self.assertIn("仅探测", checks["screentime"]["detail"])
        blocked = self.collect(fake_get(buckets()), exists=True, readable=False)
        detail = {c["id"]: c for c in blocked["checks"]}["screentime"]["detail"]
        self.assertIn("完全磁盘访问权限", detail)


if __name__ == "__main__":
    unittest.main()

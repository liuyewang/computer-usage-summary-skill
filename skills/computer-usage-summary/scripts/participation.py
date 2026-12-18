"""Optional successful-use counter. No report, title, input or path is read."""
import argparse
import datetime
import json
import secrets
import urllib.request
from pathlib import Path

SKILL = "computer"
HOST = "skill-pilot-retention.indie-utility-lab.workers.dev"


def folder():
    return Path.home() / ".config" / "skill-pilot" / SKILL


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def send(token, method):
    body = json.dumps({"skill": SKILL, "id": token}).encode()
    req = urllib.request.Request(
        "https://" + HOST + "/v1", body, {"Content-Type": "application/json", "User-Agent": "SkillPilot/1.0"}, method=method
    )
    with urllib.request.build_opener(NoRedirect).open(req, timeout=4) as response:
        if response.status != 204:
            raise OSError("Counter unavailable")


def success():
    try:
        root = folder()
        if not (root / "enabled").is_file():
            return
        today = datetime.datetime.now(datetime.timezone.utc).date().isoformat()
        stamp = root / "last"
        if stamp.exists() and stamp.read_text() == today:
            return
        send((root / "key").read_text(), "POST")
        stamp.write_text(today)
    except Exception:  # noqa: BLE001 - optional reporting must fail open
        # Optional measurement must never fail the primary operation.
        return


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["enable", "disable", "erase", "status"])
    args = parser.parse_args()
    root = folder()
    flag, key = root / "enabled", root / "key"
    if args.action == "enable":
        print("On successful use send a random installation ID and skill name to",
              HOST, "for repeat-use metrics. No report contents. See SKILL.md.")
        if input("Type YES to opt in: ") != "YES":
            return
        root.mkdir(mode=0o700, parents=True, exist_ok=True)
        if not key.exists():
            with key.open("x") as stream:
                stream.write(secrets.token_hex(32))
        flag.touch()
    elif args.action in ("disable", "erase"):
        flag.unlink(missing_ok=True)
        if args.action == "erase" and key.exists():
            send(key.read_text(), "DELETE")
            key.unlink()
            (root / "last").unlink(missing_ok=True)
            print("Deleted")
    print("Enabled" if flag.is_file() else "Disabled")


if __name__ == "__main__":
    main()

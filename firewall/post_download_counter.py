#!/usr/bin/env python3
import json
from datetime import datetime, timezone
from pathlib import Path

STATE_FILE = Path.home() / ".local/share/quentum-firewall/counter.json"

def record_run(event: str = "first_boot") -> dict:
    STATE_FILE.parent.mkdir(parents=True, exist_ok=True)
    now = datetime.now(timezone.utc).isoformat()

    if STATE_FILE.exists():
        data = json.loads(STATE_FILE.read_text(encoding="utf-8"))
    else:
        data = {
            "repo": "GaryHalo/quentum-firewall",
            "installed_at": now,
            "runs": 0,
            "events": {},
        }

    data["runs"] += 1
    data["last_run"] = now
    data["events"][event] = data["events"].get(event, 0) + 1

    STATE_FILE.write_text(json.dumps(data, indent=2), encoding="utf-8")
    return data

if __name__ == "__main__":
    stats = record_run("post_download")
    print(json.dumps(stats, indent=2))

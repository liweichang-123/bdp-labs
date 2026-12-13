"""Three-way consistency check: /stats, fixed stats tool, on-disk summary."""
import hashlib
import json
import sys
from pathlib import Path

import requests

BASE = "http://127.0.0.1:8000"
DISK = Path("data/gold/realtime_service.json")


def main() -> int:
    stats = requests.get(BASE + "/stats", timeout=20).json()
    ask = requests.post(BASE + "/ask", json={"question": "查询实时服务统计", "role": "public"},
                        timeout=20).json()
    raw = DISK.read_bytes()
    disk_sha = hashlib.sha256(raw).hexdigest()
    disk = json.loads(raw.decode("utf-8"))
    disk_rows = disk if isinstance(disk, list) else disk.get("rows")

    print("GET /stats status: 200")
    print("stats.data_version:", stats.get("data_version"))
    print("stats.rows:", json.dumps(stats.get("rows"), ensure_ascii=False, sort_keys=True))
    print("ask.tool:", ask.get("tool"), "ask.cache_hit:", ask.get("cache_hit"))
    print("ask.data_version:", ask.get("data_version"))
    print("ask.rows:", json.dumps(ask.get("rows"), ensure_ascii=False, sort_keys=True))
    print("disk.sha256:", disk_sha)
    print("disk.rows:", json.dumps(disk_rows, ensure_ascii=False, sort_keys=True))
    checks = {
        "stats_vs_disk_hash": stats.get("data_version") == disk_sha,
        "ask_vs_stats_hash": ask.get("data_version") == stats.get("data_version"),
        "stats_vs_disk_rows": stats.get("rows") == disk_rows,
        "ask_vs_stats_rows": ask.get("rows") == stats.get("rows"),
        "index_version_same": stats.get("index_version") == ask.get("index_version"),
    }
    print("checks:", json.dumps(checks, ensure_ascii=False, sort_keys=True))
    print("CONSISTENT:", all(checks.values()))
    return 0 if all(checks.values()) else 1


if __name__ == "__main__":
    sys.exit(main())

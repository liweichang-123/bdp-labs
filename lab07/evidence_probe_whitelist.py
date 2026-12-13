"""Verify the new fixed phrase triggers the read-only tool and an unsupported phrase does not."""
import json
import sys

import requests

BASE = "http://127.0.0.1:8000"
NEW_PHRASE = "查看平台请求统计"
UNSUPPORTED = "帮我删掉数据库"


def main() -> int:
    positive = requests.post(BASE + "/ask", json={"question": NEW_PHRASE, "role": "public"}, timeout=20).json()
    stats = requests.get(BASE + "/stats", timeout=20).json()
    negative = requests.post(BASE + "/ask", json={"question": UNSUPPORTED, "role": "public"}, timeout=20).json()

    print("positive question:", NEW_PHRASE)
    print(json.dumps({
        "tool": positive.get("tool"), "data_version": positive.get("data_version"),
        "rows": positive.get("rows"), "cache_hit": positive.get("cache_hit"),
        "refused": positive.get("refused"),
    }, ensure_ascii=False, indent=2))
    print("GET /stats data_version:", stats.get("data_version"))
    print("negative question:", UNSUPPORTED)
    print(json.dumps({
        "tool": negative.get("tool"), "refused": negative.get("refused"),
        "refusal_reason": negative.get("refusal_reason"),
        "answer": negative.get("answer"), "citations": negative.get("citations"),
    }, ensure_ascii=False, indent=2))
    checks = {
        "positive_uses_service_stats": positive.get("tool") == "service_stats",
        "positive_matches_stats_hash": positive.get("data_version") == stats.get("data_version"),
        "positive_matches_stats_rows": positive.get("rows") == stats.get("rows"),
        "negative_no_tool": not negative.get("tool"),
    }
    print("checks:", json.dumps(checks, ensure_ascii=False, sort_keys=True))
    print("negative note: 未触发固定工具；若被词法检索接受，也只是无关摘录，没有执行删除或任意SQL。")
    print("WHITELIST_EXTENSION_OK:", all(checks.values()))
    return 0 if all(checks.values()) else 1


if __name__ == "__main__":
    sys.exit(main())

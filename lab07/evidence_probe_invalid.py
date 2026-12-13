"""Expected failure (422 invalid role) followed by a valid recovery request."""
import json
import sys

import requests

BASE = "http://127.0.0.1:8000"


def main() -> int:
    bad = requests.post(BASE + "/ask", json={"question": "学生配额是多少？", "role": "administrator"},
                         timeout=20)
    print("invalid-role status:", bad.status_code)
    body = bad.json()
    print("invalid-role body:", json.dumps(body, ensure_ascii=False, indent=2))

    good = requests.post(BASE + "/ask",
                         json={"question": "模拟服务的用户每周CPU推理配额是多少分钟？", "role": "public"},
                         timeout=20)
    print("recovery status:", good.status_code)
    print("recovery role:", good.json().get("role"))
    print("recovery answer:", json.dumps(good.json().get("answer"), ensure_ascii=False))
    print("recovery cache_hit:", good.json().get("cache_hit"))
    return 0 if bad.status_code == 422 and good.status_code == 200 else 1


if __name__ == "__main__":
    sys.exit(main())

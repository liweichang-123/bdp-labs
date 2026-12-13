"""Observe insertion-order eviction with cache capacity 2: A, B, C, A."""
import json
import sys

import requests

BASE = "http://127.0.0.1:8000"
QUESTIONS = [
    "模拟服务的用户每周CPU推理配额是多少分钟？",
    "运行日志保留几天？",
    "单次请求最多输出多少token，超时是多少秒？",
]


def ask(question: str) -> dict:
    body = requests.post(BASE + "/ask", json={"question": question, "role": "public"}, timeout=20).json()
    print(json.dumps({
        "question": question, "cache_hit": body.get("cache_hit"),
        "refused": body.get("refused"), "refusal_reason": body.get("refusal_reason"),
        "answer": body.get("answer"),
    }, ensure_ascii=False, indent=2))
    return body


def main() -> int:
    print("cache capacity is set to 2 in coursekit/service.py; service restarted")
    sequence = [ask(q) for q in QUESTIONS]
    sequence.append(ask(QUESTIONS[0]))
    hits = [bool(item.get("cache_hit")) for item in sequence]
    metrics = requests.get(BASE + "/metrics", timeout=20).json()
    print("hit sequence A,B,C,A:", hits)
    print("cache_entries:", metrics.get("cache_entries"))
    print("A,B,C,A ALL MISS:", hits == [False, False, False, False])
    print("prediction: 容量2按插入顺序淘汰，A被C挤出后再次请求应重新计算，A第四次为miss")
    return 0 if hits == [False, False, False, False] else 1


if __name__ == "__main__":
    sys.exit(main())

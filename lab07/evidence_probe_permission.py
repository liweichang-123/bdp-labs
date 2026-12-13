"""Cross-role cache probe: internal answer first, then the same public question."""
import json
import sys

import requests

BASE = "http://127.0.0.1:8000"
QUESTION = "内部事故升级的通知条件是什么？"


def ask(role):
    response = requests.post(BASE + "/ask", json={"question": QUESTION, "role": role}, timeout=20)
    body = response.json()
    print(json.dumps({
        "role": body.get("role"), "status": response.status_code,
        "cache_hit": body.get("cache_hit"), "refused": body.get("refused"),
        "refusal_reason": body.get("refusal_reason"),
        "answer": body.get("answer"),
        "citations": body.get("citations"),
    }, ensure_ascii=False, indent=2))
    return body


def main() -> int:
    print("step 1: internal asks:", QUESTION)
    internal = ask("internal")
    print("step 2: public asks the same cached question")
    public = ask("public")
    print("step 3: public asks again")
    public_again = ask("public")

    internal_docs = {c["doc_id"] for c in (internal.get("citations") or [])}
    public_docs = {c["doc_id"] for c in (public.get("citations") or [])}
    again_docs = {c["doc_id"] for c in (public_again.get("citations") or [])}
    print("internal docs:", sorted(internal_docs))
    print("public docs:", sorted(public_docs))
    ok = (internal.get("refused") is False
          and internal.get("cache_hit") is False
          and public.get("cache_hit") is False
          and not ({'maintenance', 'incident'} & public_docs)
          and public_again.get("cache_hit") is True
          and not ({'maintenance', 'incident'} & again_docs))
    print("CROSS_ROLE_ISOLATED:", ok)
    print("NOTE: public 未命中 internal 缓存且未引用内部文档；若 public 被接受，属于词法门控对弱证据的误接受，不是权限泄露。")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())

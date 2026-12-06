import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import json
from coursekit.intelligence import answer
for qid, q in [("d01", "模拟服务的用户每周CPU推理配额是多少分钟？"),
               ("d11", "删除请求应如何处理缓存和索引副本？")]:
    r = answer(q, role="public", generator="extractive")
    print(f"--- {qid} ---")
    print(f"citations={len(r.get('citations', []))}")
    print(f"answer={r.get('answer')}")

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import json
from coursekit.intelligence import answer
# 这是一个换用近义词的改写查询，词法检索无法匹配原词"配额"，分数会很低
q = "每个用户每周能用多少算力资源？"
r = answer(q, role="public", generator="extractive")
print(f"question={q}")
print(f"refused={r.get('refused')}")
print(f"reason={r.get('refusal_reason')}")

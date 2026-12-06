import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import json
from coursekit.intelligence import answer
# 换一个完全不包含原词，但意图相关的句子
q = "用完时间后排队怎么算？"
r = answer(q, role="public", generator="extractive")
print(f"question={q}")
print(f"refused={r.get('refused')}")
print(f"reason={r.get('refusal_reason')}")

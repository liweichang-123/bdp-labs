import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import json
from coursekit.intelligence import answer
q = "内部维护窗口是什么时间？"
row = answer(q, role="internal", generator="extractive")
print(json.dumps({k: row[k] for k in ["question","refused","refusal_reason","answer"]}, ensure_ascii=False))

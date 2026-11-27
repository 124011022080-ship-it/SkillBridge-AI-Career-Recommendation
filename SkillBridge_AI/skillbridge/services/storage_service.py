import json
from pathlib import Path
from datetime import datetime, timezone

DATA_DIR = Path(__file__).resolve().parents[1] / "data"
RESULTS_FILE = DATA_DIR / "results.json"

def read_results():
    try:
        return json.loads(RESULTS_FILE.read_text(encoding="utf-8"))
    except (FileNotFoundError, json.JSONDecodeError):
        return []

def save_result(result):
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    records = read_results()
    result["saved_at"] = datetime.now(timezone.utc).isoformat()
    records.append(result)
    # Keep the local file manageable.
    records = records[-1000:]
    RESULTS_FILE.write_text(json.dumps(records, indent=2), encoding="utf-8")
    return result

def leaderboard(limit=10):
    records = read_results()
    best = {}
    for r in records:
        name = (r.get("name") or "Learner").strip()[:40]
        key = name.lower()
        if key not in best or r.get("percentage", 0) > best[key].get("percentage", 0):
            best[key] = {**r, "name": name}
    return sorted(best.values(), key=lambda x: (x.get("percentage",0), x.get("score",0)), reverse=True)[:limit]

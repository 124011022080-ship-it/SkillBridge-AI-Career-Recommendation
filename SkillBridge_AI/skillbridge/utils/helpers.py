import random
from datetime import datetime

def score_answers(questions, answers):
    rows, correct = [], 0
    for q in questions:
        chosen = answers.get(q["id"])
        is_correct = chosen == q["answer"]
        correct += int(is_correct)
        rows.append({**q, "chosen": chosen, "is_correct": is_correct})
    total = len(questions)
    return {"score": correct, "total": total, "percentage": round(correct/total*100, 1) if total else 0, "rows": rows}

def topic_summary(rows):
    result = {}
    for r in rows:
        t = r.get("topic", "General")
        result.setdefault(t, {"correct":0,"total":0})
        result[t]["total"] += 1
        result[t]["correct"] += int(r.get("is_correct",False))
    return {t: {"correct":v["correct"],"total":v["total"],
                "accuracy":round(v["correct"]/v["total"]*100,1) if v["total"] else 0}
            for t,v in result.items()}

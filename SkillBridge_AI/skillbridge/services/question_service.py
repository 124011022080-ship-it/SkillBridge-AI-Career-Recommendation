import json, random, os
from pathlib import Path

BANK_PATH = Path(__file__).resolve().parents[1] / "data" / "question_bank.json"

def load_bank():
    with BANK_PATH.open(encoding="utf-8") as f:
        return json.load(f)

def get_questions(topic="All topics", difficulty="All levels", count=10, source="Predefined"):
    bank = load_bank()
    if topic != "All topics":
        bank = [q for q in bank if q["topic"] == topic]
    if difficulty != "All levels":
        bank = [q for q in bank if q["difficulty"] == difficulty]
    if source == "Predefined":
        pass
    random.shuffle(bank)
    selected = bank[:min(count, len(bank))]
    result = []
    for q in selected:
        q = dict(q)
        opts = list(q["options"])
        random.shuffle(opts)
        q["options"] = opts
        result.append(q)
    return result

def generate_with_ai(topic, difficulty, count):
    """Optional OpenAI-backed generation. Returns questions or raises a useful error."""
    api_key = os.getenv("OPENAI_API_KEY", "").strip()
    if not api_key:
        raise RuntimeError("OPENAI_API_KEY is not configured. Add it to your environment to enable AI-generated questions.")
    try:
        from openai import OpenAI
        client = OpenAI(api_key=api_key)
        prompt = f"""Create {count} original multiple-choice quiz questions about {topic} at {difficulty} difficulty.
Return ONLY valid JSON array. Each object must contain: question (string), options (array of exactly 4 strings),
answer (one option string exactly), explanation (string), topic (string), difficulty (string).
Avoid ambiguous questions and ensure one correct answer. Do not include markdown."""
        response = client.chat.completions.create(
            model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
            temperature=0.7,
            messages=[{"role":"system","content":"You create accurate educational MCQs. Follow the JSON schema requested."},
                     {"role":"user","content":prompt}]
        )
        raw = response.choices[0].message.content.strip()
        if raw.startswith("```"):
            raw = raw.split("\n",1)[1].rsplit("```",1)[0].strip()
        items = json.loads(raw)
        validated = []
        for i, q in enumerate(items[:count]):
            options = q.get("options", [])
            answer = q.get("answer")
            if len(options) != 4 or answer not in options or not q.get("question") or not q.get("explanation"):
                continue
            validated.append({"id":f"ai_{i}_{random.randint(1000,9999)}","topic":topic,
                "difficulty":difficulty,"question":q["question"],"options":options,
                "answer":answer,"explanation":q["explanation"],"source":"AI-generated"})
        if not validated:
            raise ValueError("The AI response did not contain valid questions. Try again.")
        for q in validated:
            random.shuffle(q["options"])
        return validated
    except RuntimeError:
        raise
    except Exception as exc:
        raise RuntimeError(f"AI question generation failed: {exc}") from exc

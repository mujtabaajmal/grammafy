from fastapi import FastAPI
from pydantic import BaseModel
import re, json, time, os
from datetime import datetime

app = FastAPI()

class TextIn(BaseModel):
    text: str

RULES_PATH = os.path.join(os.path.dirname(__file__), "rules.json")

try:
    with open(RULES_PATH, "r") as f:
        rule_data = json.load(f)
        RULES = rule_data.get("rules", [])
    print(f"[{datetime.now().strftime('%H:%M:%S')}] Loaded {len(RULES)} fluency rules.")
except Exception as e:
    print(f"[{datetime.now().strftime('%H:%M:%S')}] Failed to load rules: {e}")
    RULES = []

@app.post("/improve")
async def improve_text(data: TextIn):
    start = time.time()
    text = data.text
    hit_count = 0

    text = text.replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"')
    text = re.sub(r"\s+", " ", text.strip())
    new_text = text

    for rule in RULES:
        try:
            pattern = rule.get("pattern", "")
            replacement = rule.get("replacement", "")
            new_text, n = re.subn(pattern, replacement, new_text, flags=re.IGNORECASE)
            hit_count += n
        except Exception as e:
            print(f" Regex error in rule '{pattern}': {e}")

    new_text, n = re.subn(
        r"\b(are|is) (late|finished|done) yesterday\b",
        r"were \2 yesterday",
        new_text,
        flags=re.IGNORECASE
    )
    hit_count += n

    sentences = re.split(r'(?<=[.!?])\s+', new_text)
    sentences = [s.strip().capitalize() for s in sentences if s.strip()]
    new_text = ". ".join(sentences)
    new_text = re.sub(r'\s*\.\s*\.', '.', new_text)
    new_text = re.sub(r'\s+', ' ', new_text).strip()

    elapsed = round(time.time() - start, 3)
    print(f"[{datetime.now().strftime('%H:%M:%S')}] Fluency improved in {elapsed}s ({hit_count} rules applied).")
    return {"improved": new_text, "time": elapsed}
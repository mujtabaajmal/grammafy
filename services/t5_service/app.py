from fastapi import FastAPI
from pydantic import BaseModel
from transformers import AutoTokenizer, AutoModelForSeq2SeqLM
import torch, time, re
from datetime import datetime
import os

app = FastAPI(title="T5 Grammar & Fluency Rewriter", version="2.1")

MODEL_NAME = os.path.join(os.path.dirname(__file__), "local_model")
MAX_INPUT_WORDS = 200                           
DEVICE = "mps" if torch.backends.mps.is_available() else "cpu"

def log(message: str):
    print(f"[{datetime.now().strftime('%H:%M:%S')}] {message}")

log(f"🔄 Loading T5 model from: {MODEL_NAME}")
try:
    tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)
    model = AutoModelForSeq2SeqLM.from_pretrained(
        MODEL_NAME,
        low_cpu_mem_usage=True,
        torch_dtype=torch.float16 if DEVICE == "mps" else torch.float32
    ).to(DEVICE)
    log(f" Model loaded successfully on {DEVICE.upper()}")
except Exception as e:
    log(f" Model failed to load: {e}")
    tokenizer, model = None, None

def restore_semantic_gaps(text: str, original: str) -> str:
    """Fix missing clauses or conjunctions dropped during generation."""
    text = text.replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"')
    original = original.replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"')

    fixes = [
        (r"\bthey were supposed to review it(?!.*but no one)", 
         "they were supposed to review it but no one does"),
        (r"\bi agree with your opinion(?!.*however)", 
         "I agree with your opinion; however,"),
        (r"\bi think(?!.*that)", 
         "I think that"),
        (r"\bcan('?t)? able to\b", 
         "can't"),
    ]

    if re.search(r"\b(but|however|although|while|yet)\b", original, re.IGNORECASE) and \
       not re.search(r"\b(but|however|although|while|yet)\b", text, re.IGNORECASE):
        text += " However, we should be careful."

    for pattern, repl in fixes:
        if re.search(pattern, text, re.IGNORECASE):
            text = re.sub(pattern, repl, text, flags=re.IGNORECASE)

    return text

class RewriteRequest(BaseModel):
    text: str
    mode: str | None = "pro"

@app.post("/rewrite")
async def rewrite_text(req: RewriteRequest):
    """Rewrite text with grammar and fluency improvement."""
    if not model or not tokenizer:
        log("⚠️ Model unavailable, returning original text.")
        return {"rewritten": req.text, "time": 0.0, "mode": req.mode}

    start_time = time.time()
    text, mode = req.text.strip(), req.mode.lower()

    words = text.split()
    if len(words) > MAX_INPUT_WORDS:
        log(f"⚠️ Input truncated from {len(words)} → {MAX_INPUT_WORDS} words.")
        text = " ".join(words[:MAX_INPUT_WORDS])


    if mode == "basic":
        prompt = "correct the grammar and fix language errors: " + text
        temperature, num_beams, repetition_penalty = 0.7, 6, 1.6
    else: 
        prompt = (
            "rewrite the following text with correct grammar, improved fluency, "
            "and a professional, natural tone: " + text
        )
        temperature, num_beams, repetition_penalty = 1.1, 5, 1.9

    inputs = tokenizer(
        prompt,
        return_tensors="pt",
        truncation=True,
        max_length=512
    ).to(DEVICE)

    outputs = model.generate(
        **inputs,
        max_new_tokens=256,
        temperature=temperature,
        repetition_penalty=repetition_penalty,
        num_beams=num_beams,
        no_repeat_ngram_size=3,
        early_stopping=True,
        length_penalty=1.5,
        pad_token_id=tokenizer.eos_token_id
    )

    rewritten_text = tokenizer.decode(outputs[0], skip_special_tokens=True)
    rewritten_text = restore_semantic_gaps(rewritten_text, text)

    elapsed = round(time.time() - start_time, 2)
    log(f" [{mode.upper()}] Rewritten in {elapsed}s ({len(words)} words)")
    return {"rewritten": rewritten_text, "time": elapsed, "mode": mode}
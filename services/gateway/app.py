from fastapi import FastAPI
import requests
import time
from datetime import datetime

app = FastAPI(title="Grammafy Gateway", version="2.1")

LANGUAGETOOL_URL = "http://localhost:8081/v2/check"
FLUENCY_URL = "http://localhost:8002/improve"
T5_URL = "http://localhost:8001/rewrite"

def log(msg: str):
    print(f"[{datetime.now().strftime('%H:%M:%S')}] {msg}")

@app.post("/grammafy")
async def grammafy_text(text: str, mode: str = "pro"):
    start_total = time.time()
    result = {"lt": text, "fluency": text, "final": text}

    try:
        lt_payload = {"text": text, "language": "en-US"}
        lt_resp = requests.post(LANGUAGETOOL_URL, data=lt_payload, timeout=30).json()

        corrected = text
        for match in sorted(lt_resp.get("matches", []), key=lambda m: m["offset"], reverse=True):
            replacements = match.get("replacements", [])
            if replacements:
                replacement = replacements[0]["value"]
                start, end = match["offset"], match["offset"] + match["length"]
                corrected = corrected[:start] + replacement + corrected[end:]
        result["lt"] = corrected
        log(f" LanguageTool OK ({round(time.time()-start_total, 2)}s)")
    except Exception as e:
        log(f" LanguageTool failed: {e}")

    try:
        flu_req = requests.post(FLUENCY_URL, json={"text": result["lt"]}, timeout=60)
        flu_req.raise_for_status()
        flu_resp = flu_req.json()
        result["fluency"] = flu_resp.get("improved", result["lt"])
        log(f" Fluency Fixer OK ({flu_resp.get('time', 0)}s)")
    except Exception as e:
        log(f" Fluency Fixer failed: {e}")

    try:
        t5_req = requests.post(
            T5_URL,
            json={"text": result["fluency"], "mode": mode},
            timeout=120
        )
        t5_req.raise_for_status()
        t5_resp = t5_req.json()
        result["final"] = t5_resp.get("rewritten", result["fluency"])
        log(f" T5 Rewriter OK ({t5_resp.get('time', 0)}s, mode={mode})")
    except Exception as e:
        log(f" T5 Rewriter failed: {e}")
        result["final"] = result["fluency"]

    elapsed_total = round(time.time() - start_total, 2)
    log(f" Pipeline completed in {elapsed_total}s")

    return {
        "lt": result["lt"],
        "fluency": result["fluency"],
        "final": result["final"],
        "time_total": elapsed_total,
        "mode": mode
    }
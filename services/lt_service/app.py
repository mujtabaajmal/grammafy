from fastapi import FastAPI
from language_tool_python import LanguageTool
import requests
from datetime import datetime

app = FastAPI()

LT_SERVER = "http://localhost:8081"


try:
    test = requests.get(f"{LT_SERVER}/v2/languages", timeout=5)
    if test.status_code == 200:
        tool = LanguageTool('en-US', remote_server=LT_SERVER)
        print(f"[{datetime.now().strftime('%H:%M:%S')}]  Connected to LanguageTool server at {LT_SERVER}")
    else:
        raise ConnectionError("LanguageTool server returned non-200 status.")
except Exception as e:
    print(f"[{datetime.now().strftime('%H:%M:%S')}]  Could not connect to LanguageTool: {e}")
    tool = None


@app.post("/check")
async def check_text(text: str):
    """
    Receives raw text and returns grammar-corrected version.
    Adds basic logging and gracefully handles LT failures.
    """
    if tool is None:
        print(f"[{datetime.now().strftime('%H:%M:%S')}]  LanguageTool unavailable. Returning original text.")
        return {"corrected": text, "matches": 0}

    try:
        matches = tool.check(text)
        corrected = tool.correct(text)
        print(f"[{datetime.now().strftime('%H:%M:%S')}] Grammar check done – {len(matches)} issue(s) detected.")
        return {"corrected": corrected, "matches": len(matches)}
    except Exception as e:
        print(f"[{datetime.now().strftime('%H:%M:%S')}] [ERROR] LT check failed: {e}")
        return {"corrected": text, "matches": 0}
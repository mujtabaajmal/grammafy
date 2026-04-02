# Grammafy 🪄

An offline, privacy-first AI grammar and fluency correction tool. Paste any text and Grammafy runs it through a three-stage pipeline — rule-based grammar correction, fluency smoothing, and neural rewriting — entirely on your local machine, no internet required.


---

## How It Works

Text passes through three services in sequence:

1. **LanguageTool** — catches grammar, spelling, and punctuation errors using rule-based checking
2. **Fluency Fixer** — applies regex-based fluency rules to smooth awkward phrasing
3. **T5 Rewriter** — rewrites the text using a locally-hosted T5 model for natural, fluent output

A **FastAPI gateway** orchestrates the pipeline and a **Gradio web UI** provides the interface.

---

## Project Structure
```
grammafy/
├── clients/
│   └── web/
│       ├── app.py              # Gradio UI
│       └── style.css
├── services/
│   ├── gateway/
│   │   └── app.py              # FastAPI pipeline orchestrator
│   ├── fluency_service/
│   │   ├── app.py              # Regex-based fluency fixer
│   │   └── rules.json          # Fluency rules
│   ├── lt_service/
│   │   └── app.py              # LanguageTool wrapper
│   └── t5_service/
│       └── app.py              # T5 neural rewriter
├── assets/
│   └── screenshot.png
├── requirements.txt
├── run_all.sh                  # Start the full stack
└── stop_all.sh                 # Stop all services
```

---

## Services & Ports

| Service         | Port  | Description                        |
|-----------------|-------|------------------------------------|
| Gateway API     | 8000  | Main pipeline endpoint             |
| T5 Rewriter     | 8001  | Neural grammar & fluency rewriter  |
| Fluency Fixer   | 8002  | Regex-based fluency correction     |
| LanguageTool    | 8081  | Rule-based grammar checker         |
| Gradio UI       | 7860  | Web interface                      |

---

## Requirements

- Python 3.9+
- Java 11+ (for LanguageTool)
- ~2GB disk space (T5 model weights)
- MacOS/Linux

---

## Setup

### 1. Clone the repository
```bash
git clone https://github.com/mujtabaajmal/grammafy.git
cd grammafy
```

### 2. Create and activate virtual environment
```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Download LanguageTool

Download [LanguageTool 6.6](https://languagetool.org/download/) and place the extracted folder at:
```
services/lt_service/LanguageTool-6.6/
```

### 5. Add T5 model weights

Download the T5 model and place it at:
```
services/t5_service/local_model/
```

The folder should contain: `config.json`, `generation_config.json`, `model.safetensors`, `tokenizer.json`, `tokenizer_config.json`, `special_tokens_map.json`

---

## Run
```bash
bash run_all.sh
```

Then open **http://127.0.0.1:7860** in your browser.

> The T5 model takes ~10–15 seconds to load on first start. Check `logs/t5.log` if the UI is unresponsive.

## Stop
```bash
bash stop_all.sh
```

---

## Rewrite Modes

| Mode  | Description |
|-------|-------------|
| Pro   | Full stylistic rewrite — improves grammar, fluency, and tone |
| Basic | Grammar correction only — minimal changes to original wording |

---

## Logs

All service logs are written to the `logs/` directory:
```
logs/languagetool.log
logs/fluency.log
logs/t5.log
logs/gateway.log
logs/gradio.log
```

---

## Tech Stack

- [FastAPI](https://fastapi.tiangolo.com/) — microservice backend
- [Gradio](https://gradio.app/) — web UI
- [Hugging Face Transformers](https://huggingface.co/transformers/) — T5 model inference
- [LanguageTool](https://languagetool.org/) — rule-based grammar engine
- PyTorch with MPS acceleration (Apple Silicon)

---

## License

This project is for educational and portfolio purposes.
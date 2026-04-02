#!/bin/bash
BASE_DIR=$(dirname "$0")
cd "$BASE_DIR" || exit 1

source venv/bin/activate
mkdir -p logs

echo "Starting LanguageTool..."
nohup java -cp services/lt_service/LanguageTool-6.6/languagetool-server.jar \
  org.languagetool.server.HTTPServer --port 8081 --allow-origin "*" \
  > logs/languagetool.log 2>&1 &
sleep 5

echo "Starting Fluency Fixer..."
nohup uvicorn services.fluency_service.app:app --port 8002 --host 127.0.0.1 \
  > logs/fluency.log 2>&1 &
sleep 3

echo "Starting T5 Rewriter..."
nohup uvicorn services.t5_service.app:app --port 8001 --host 127.0.0.1 \
  > logs/t5.log 2>&1 &
sleep 12

echo "Starting Gateway..."
nohup uvicorn services.gateway.app:app --port 8000 --host 127.0.0.1 \
  > logs/gateway.log 2>&1 &
sleep 3

echo "Starting Gradio UI..."
nohup python3 clients/web/app.py > logs/gradio.log 2>&1 &

echo " Stack running — open http://127.0.0.1:7860"
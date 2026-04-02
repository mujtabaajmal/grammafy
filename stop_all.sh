#!/bin/bash
echo "Stopping Grammafy stack..."

pkill -f "languagetool-server.jar" && echo "LanguageTool stopped." || echo "LanguageTool not running."
pkill -f "uvicorn services" && echo "FastAPI services stopped." || echo "No FastAPI services running."
pkill -f "clients/web/app.py" && echo "Gradio stopped." || echo "Gradio not running."

echo " Done."
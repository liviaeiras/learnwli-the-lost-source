@echo off
echo 🚀 Iniciando backend CodeQuest...
cd /d "%~dp0backend"
pip install -r requirements.txt
uvicorn main:app --reload --port 8000

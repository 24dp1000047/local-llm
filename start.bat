@echo off
title Qwen3 4B Scientific Glass UI
cd /d "%~dp0"
echo Starting Qwen3 4B Scientific Visual Glass UI on http://127.0.0.1:8000 ...
start "" http://127.0.0.1:8000
python -m uvicorn app:app --host 127.0.0.1 --port 8000

@echo off
SETLOCAL
cd /d %~dp0
if not exist .venv (
    python -m venv .venv
)
.venv\Scripts\python -m pip install --upgrade pip setuptools wheel
.venv\Scripts\python -m pip install -r requirements-min.txt
echo Virtual environment is ready. To activate:
echo    .venv\Scripts\activate
echo To run server:
echo    .venv\Scripts\python -m uvicorn app:app --reload --port 8000
ENDLOCAL

@echo off
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
    echo See the README for the one-time setup.
    exit /b 1
)
".venv\Scripts\python.exe" "app.py"

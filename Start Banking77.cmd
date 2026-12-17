@echo off
setlocal
cd /d "%~dp0"
set "DEMO_PYTHON=python"
if exist ".venv\Scripts\python.exe" set "DEMO_PYTHON=.venv\Scripts\python.exe"
set "HF_HUB_OFFLINE=1"
set "TRANSFORMERS_OFFLINE=1"
echo Open http://127.0.0.1:8000 after the six models start.
echo Swagger UI: http://127.0.0.1:8000/docs
echo Keep this window open while using the demo.
"%DEMO_PYTHON%" -m uvicorn api.app:app --host 127.0.0.1 --port 8000
set "DEMO_STATUS=%ERRORLEVEL%"
if not "%DEMO_STATUS%"=="0" pause
exit /b %DEMO_STATUS%

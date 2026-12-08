@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  echo Python environment missing. Follow README.md to set up .venv.
  pause
  exit /b 1
)
if not exist "artifacts\evaluation.json" (
  echo Demo artifacts missing. Follow README.md to run the data pipeline.
  pause
  exit /b 1
)
".venv\Scripts\python.exe" -c "import urllib.request; r=urllib.request.urlopen('http://127.0.0.1:8501/_stcore/health', timeout=2); assert r.status == 200" >nul 2>&1
if not errorlevel 1 (
  start "" "http://127.0.0.1:8501"
  exit /b 0
)
".venv\Scripts\python.exe" -m streamlit run app\dashboard.py --server.address=127.0.0.1 --server.port=8501 --server.headless=false
if errorlevel 1 pause

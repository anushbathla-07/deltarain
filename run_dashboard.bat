@echo off
setlocal
cd /d "%~dp0dashboard"
echo Starting DeltaRain dashboard at http://localhost:8000
echo Keep this window open while using the dashboard. Press Ctrl+C to stop.
start "" http://localhost:8000
where python >nul 2>nul
if errorlevel 1 (
  echo Python was not found in PATH. Install Python 3 first.
  pause
  exit /b 1
)
python -m http.server 8000
pause

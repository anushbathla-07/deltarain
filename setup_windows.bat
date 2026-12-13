@echo off
setlocal
cd /d "%~dp0"
echo ========================================
echo DeltaRain - Python environment setup
echo ========================================
where python >nul 2>nul
if errorlevel 1 (
  echo ERROR: Python was not found. Install Python 3 from https://www.python.org/downloads/ and enable Add Python to PATH.
  pause
  exit /b 1
)
python --version
if not exist ".venv\Scripts\python.exe" (
  echo Creating virtual environment...
  python -m venv .venv
  if errorlevel 1 goto error
)
echo Installing dependencies...
.venv\Scripts\python.exe -m pip install --upgrade pip
.venv\Scripts\python.exe -m pip install -r requirements.txt
if errorlevel 1 goto error
echo.
echo Setup complete. Next run run_tests.bat and run_dashboard.bat.
pause
exit /b 0
:error
echo Setup failed. Check the error above.
pause
exit /b 1

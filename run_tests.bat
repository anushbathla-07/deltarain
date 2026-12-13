@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  echo Run setup_windows.bat first.
  pause
  exit /b 1
)
.venv\Scripts\python.exe -m unittest -v test_parser.py
if errorlevel 1 (
  echo Tests failed. Review the error above.
) else (
  echo Parser tests completed successfully.
)
pause

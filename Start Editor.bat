@echo off
setlocal
cd /d "%~dp0"
where pythonw >nul 2>nul
if errorlevel 1 (
  echo.
  echo Python 3.11+ wurde nicht gefunden.
  echo Bitte Python von https://www.python.org/downloads/ installieren
  echo und beim Setup "Add python.exe to PATH" aktivieren.
  echo.
  pause
  exit /b 1
)
start "" pythonw.exe "%~dp0OutlastTrialsSaveEditor.py"

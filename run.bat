@echo off
cd /d "%~dp0"
if exist "dist\VoltGuard.exe" (
  start "" "dist\VoltGuard.exe"
) else (
  python app.py
)

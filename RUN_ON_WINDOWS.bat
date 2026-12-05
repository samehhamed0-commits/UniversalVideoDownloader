@echo off
title Universal Video Downloader
cd /d "%~dp0"
where py >nul 2>nul
if errorlevel 1 (
  echo Python was not found.
  echo For the EXE build, use the GitHub Actions instructions in README.md.
  pause
  exit /b 1
)
if not exist ".venv\Scripts\python.exe" (
  py -m venv .venv
)
call .venv\Scripts\activate
python -m pip install --upgrade pip
pip install -r requirements.txt
python main.py
pause

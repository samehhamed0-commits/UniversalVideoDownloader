@echo off
setlocal
py -m pip install -r requirements.txt
py -m PyInstaller --noconfirm --clean --windowed --name UniversalVideoDownloader --collect-all yt_dlp main.py
if errorlevel 1 (
  echo Build failed. Review the output above.
  pause
  exit /b 1
)
echo Build complete: dist\UniversalVideoDownloader.exe
echo FFmpeg must be installed separately and available on PATH.
pause

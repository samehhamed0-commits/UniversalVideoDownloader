# Universal Video Downloader

A Windows desktop video downloader built with Python, PySide6, yt-dlp, SQLite and FFmpeg.

## Features
- Analyze URLs supported by yt-dlp and list available formats.
- Download best available video, selected resolution, or audio-only.
- Background workers keep the interface responsive.
- Progress, speed and ETA when supplied by yt-dlp.
- Download history stored in SQLite.
- Select and persist a download folder.
- Cancel active downloads.
- Logs and readable error messages.
- PyInstaller build script for Windows.

## Important limitations
No downloader works with every website. Support depends on yt-dlp extractors and each site's current behavior.
This application does not bypass DRM, paywalls, login requirements, access controls, or other restrictions.
Only download content you own or are authorized to download. Respect copyright and site terms.
Some sites may require FFmpeg for merging separate audio/video streams or converting audio.
Pause/resume depends on the source and yt-dlp support; this starter version supports cancellation, not guaranteed pause/resume.

## Setup (Windows)
1. Install Python 3.11+ from https://www.python.org/downloads/
2. Install FFmpeg and make sure `ffmpeg` and `ffprobe` are available on PATH.
   One option: `winget install --id Gyan.FFmpeg.Shared -e`
3. Open this folder in Terminal:
   ```powershell
   py -m venv .venv
   .venv\Scripts\activate
   python -m pip install --upgrade pip
   pip install -r requirements.txt
   ```
4. Run:
   ```powershell
   python main.py
   ```

## Build EXE (run on Windows)
```powershell
build_windows.bat
```
The executable is created at `dist\UniversalVideoDownloader.exe`.
FFmpeg is an external dependency unless you deliberately bundle a compatible FFmpeg distribution.
Do not distribute FFmpeg without reviewing its license and obligations.

## Project structure
- `app/core`: yt-dlp extraction and download logic
- `app/workers`: background Qt threads
- `app/ui`: desktop interface
- `app/database.py`: SQLite history
- `app/config.py`: persistent settings
- `app/utils`: logging and FFmpeg detection

## Troubleshooting
- **No formats found:** the URL may be unsupported, private, unavailable, or restricted.
- **Audio/video merge failed:** install FFmpeg and restart the app.
- **HTTP 403 / expired URL:** the site may have changed its access mechanism. Update yt-dlp:
  `python -m pip install -U yt-dlp`
- **EXE does not launch:** run the Python version first and inspect `app_data/app.log`.


## Build the Windows EXE without installing Python on your PC

This repository includes a GitHub Actions workflow that builds the Windows executable on a hosted Windows runner.

1. Create a GitHub account at https://github.com/ if you do not already have one.
2. Create a new repository and upload the contents of this project ZIP.
3. Open the repository's **Actions** tab.
4. Select **Build Windows EXE** and click **Run workflow**.
5. Wait for the workflow to finish successfully.
6. Open the completed workflow run and download the artifact named `UniversalVideoDownloader-Windows`.
7. Extract the downloaded artifact ZIP. It contains `UniversalVideoDownloader.exe`.

This workflow bundles FFmpeg binaries into the executable build. Review FFmpeg's licensing terms before redistributing the executable. GitHub Actions availability and usage limits depend on your GitHub account and repository settings.

If the build fails, open the workflow run and share the error log so it can be diagnosed.

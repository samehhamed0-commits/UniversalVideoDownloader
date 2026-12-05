import yt_dlp
from pathlib import Path

def build_options(output_dir, quality, audio_only=False, audio_format="mp3", progress_hook=None):
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    opts = {
        "outtmpl": str(output_dir / "%(title).180B [%(id)s].%(ext)s"),
        "noplaylist": True,
        "continuedl": True,
        "overwrites": False,
        "windowsfilenames": True,
        "quiet": True,
        "no_warnings": True,
        "ignoreerrors": False,
    }
    if progress_hook:
        opts["progress_hooks"] = [progress_hook]
    if audio_only:
        opts.update({
            "format": "bestaudio/best",
            "postprocessors": [{
                "key": "FFmpegExtractAudio",
                "preferredcodec": audio_format,
            }],
        })
    else:
        if quality == "best":
            opts["format"] = "bestvideo*+bestaudio/best"
        else:
            # Select the best format at or below the requested height when available.
            opts["format"] = f"bestvideo[height<={quality}]+bestaudio/best[height<={quality}]/best"
        opts["merge_output_format"] = "mp4"
    return opts

def download_url(url, output_dir, quality="best", audio_only=False,
                 audio_format="mp3", progress_hook=None, cancel_check=None):
    opts = build_options(output_dir, quality, audio_only, audio_format, progress_hook)
    if cancel_check:
        def check_cancelled():
            if cancel_check():
                raise yt_dlp.utils.DownloadCancelled("Download cancelled by user")
        opts["progress_hooks"] = list(opts.get("progress_hooks", [])) + [lambda _: check_cancelled()]
    with yt_dlp.YoutubeDL(opts) as ydl:
        return ydl.download([url])

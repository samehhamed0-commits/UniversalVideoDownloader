import yt_dlp

def analyze_url(url):
    opts = {
        "quiet": True,
        "no_warnings": True,
        "skip_download": True,
        "noplaylist": True,
    }
    with yt_dlp.YoutubeDL(opts) as ydl:
        info = ydl.extract_info(url, download=False)
    if not info:
        raise ValueError("The site did not return video information.")
    formats = []
    for item in info.get("formats", []):
        if not item.get("url"):
            continue
        height = item.get("height")
        ext = item.get("ext") or "unknown"
        vcodec = item.get("vcodec") or "none"
        acodec = item.get("acodec") or "none"
        size = item.get("filesize") or item.get("filesize_approx")
        formats.append({
            "format_id": item.get("format_id", ""),
            "height": height,
            "ext": ext,
            "vcodec": vcodec,
            "acodec": acodec,
            "filesize": size,
            "note": item.get("format_note", ""),
        })
    return {
        "title": info.get("title") or "Untitled video",
        "duration": info.get("duration"),
        "uploader": info.get("uploader") or "",
        "webpage_url": info.get("webpage_url") or url,
        "formats": formats,
    }

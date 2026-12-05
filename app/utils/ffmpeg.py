import shutil

def ffmpeg_available():
    return shutil.which("ffmpeg") is not None

def ffprobe_available():
    return shutil.which("ffprobe") is not None

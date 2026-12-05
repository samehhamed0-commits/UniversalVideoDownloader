from pathlib import Path
from app.core.downloader import build_options

def test_build_options_best(tmp_path):
    options = build_options(tmp_path, "best")
    assert options["format"] == "bestvideo*+bestaudio/best"
    assert options["noplaylist"] is True

def test_build_options_audio(tmp_path):
    options = build_options(tmp_path, "best", audio_only=True, audio_format="mp3")
    assert options["format"] == "bestaudio/best"
    assert options["postprocessors"][0]["preferredcodec"] == "mp3"

def test_build_options_height(tmp_path):
    options = build_options(tmp_path, "720")
    assert "height<=720" in options["format"]

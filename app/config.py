import json
from pathlib import Path
from PySide6.QtCore import QStandardPaths

APP_DIR = Path(QStandardPaths.writableLocation(QStandardPaths.AppDataLocation)) / "UniversalVideoDownloader"
APP_DIR.mkdir(parents=True, exist_ok=True)
CONFIG_FILE = APP_DIR / "settings.json"
DB_FILE = APP_DIR / "history.sqlite3"
LOG_FILE = APP_DIR / "app.log"
DEFAULT_DOWNLOAD_DIR = Path.home() / "Downloads" / "UniversalVideoDownloader"

DEFAULTS = {
    "download_dir": str(DEFAULT_DOWNLOAD_DIR),
    "quality": "best",
    "audio_format": "mp3",
    "max_downloads": 2,
    "theme": "dark",
}

def load_settings():
    data = DEFAULTS.copy()
    try:
        if CONFIG_FILE.exists():
            data.update(json.loads(CONFIG_FILE.read_text(encoding="utf-8")))
    except Exception:
        pass
    Path(data["download_dir"]).mkdir(parents=True, exist_ok=True)
    return data

def save_settings(settings):
    CONFIG_FILE.write_text(json.dumps(settings, indent=2), encoding="utf-8")

import threading
from pathlib import Path
from PySide6.QtCore import QThread, Signal
from app.core.downloader import download_url

class DownloadWorker(QThread):
    progress = Signal(dict)
    succeeded = Signal(str)
    failed = Signal(str)
    cancelled = Signal()

    def __init__(self, url, output_dir, quality="best", audio_only=False, audio_format="mp3"):
        super().__init__()
        self.url = url
        self.output_dir = output_dir
        self.quality = quality
        self.audio_only = audio_only
        self.audio_format = audio_format
        self._cancel = threading.Event()

    def cancel(self):
        self._cancel.set()

    def _hook(self, data):
        if self._cancel.is_set():
            raise Exception("Download cancelled by user")
        status = data.get("status")
        if status == "downloading":
            total = data.get("total_bytes") or data.get("total_bytes_estimate") or 0
            downloaded = data.get("downloaded_bytes") or 0
            percent = int(downloaded * 100 / total) if total else 0
            self.progress.emit({
                "percent": max(0, min(percent, 100)),
                "speed": data.get("_speed_str") or "",
                "eta": data.get("_eta_str") or "",
                "filename": data.get("filename") or "",
                "status": "Downloading"
            })
        elif status == "finished":
            self.progress.emit({"percent": 100, "speed": "", "eta": "", "filename": data.get("filename", ""), "status": "Processing"})

    def run(self):
        try:
            if self._cancel.is_set():
                self.cancelled.emit()
                return
            download_url(
                self.url, self.output_dir, self.quality, self.audio_only,
                self.audio_format, self._hook, self._cancel.is_set
            )
            if self._cancel.is_set():
                self.cancelled.emit()
            else:
                self.succeeded.emit(str(Path(self.output_dir)))
        except Exception as exc:
            if self._cancel.is_set() or "cancel" in str(exc).lower():
                self.cancelled.emit()
            else:
                self.failed.emit(str(exc))

from PySide6.QtCore import QThread, Signal
from app.core.extractor import analyze_url

class AnalysisWorker(QThread):
    succeeded = Signal(object)
    failed = Signal(str)

    def __init__(self, url):
        super().__init__()
        self.url = url

    def run(self):
        try:
            self.succeeded.emit(analyze_url(self.url))
        except Exception as exc:
            self.failed.emit(str(exc))

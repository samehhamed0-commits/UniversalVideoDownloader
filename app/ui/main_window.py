import logging
import os
from pathlib import Path
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QPushButton, QComboBox, QFileDialog, QMessageBox, QProgressBar,
    QTabWidget, QTableWidget, QTableWidgetItem, QHeaderView, QCheckBox,
    QFormLayout, QGroupBox
)
from app.config import load_settings, save_settings
from app.database import add_record, get_records, update_record, delete_record, clear_records
from app.utils.logger import setup_logging
from app.utils.ffmpeg import ffmpeg_available
from app.workers.analysis_worker import AnalysisWorker
from app.workers.download_worker import DownloadWorker
from app.ui.styles import DARK_STYLE

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        setup_logging()
        self.log = logging.getLogger("app.ui")
        self.settings = load_settings()
        self.analysis = None
        self.worker = None
        self.current_info = None
        self.current_record_id = None
        self.setWindowTitle("Universal Video Downloader")
        self.resize(1000, 720)
        self.setMinimumSize(780, 560)
        self.setStyleSheet(DARK_STYLE)
        self._build_ui()
        self.refresh_history()
        if not ffmpeg_available():
            self.statusBar().showMessage("FFmpeg not detected. Some merging/conversion features may not work.")

    def _build_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        root = QVBoxLayout(central)
        header = QHBoxLayout()
        title = QLabel("Universal Video Downloader")
        title.setStyleSheet("font-size: 22pt; font-weight: 700;")
        subtitle = QLabel("Download content from supported public sources")
        subtitle.setObjectName("muted")
        header.addWidget(title)
        header.addStretch()
        root.addLayout(header)
        root.addWidget(subtitle)

        self.tabs = QTabWidget()
        root.addWidget(self.tabs, 1)
        self.home_tab = QWidget()
        self.history_tab = QWidget()
        self.settings_tab = QWidget()
        self.tabs.addTab(self.home_tab, "Home")
        self.tabs.addTab(self.history_tab, "History")
        self.tabs.addTab(self.settings_tab, "Settings")
        self._build_home()
        self._build_history()
        self._build_settings()

    def _build_home(self):
        layout = QVBoxLayout(self.home_tab)
        group = QGroupBox("Video source")
        g = QVBoxLayout(group)
        row = QHBoxLayout()
        self.url_edit = QLineEdit()
        self.url_edit.setPlaceholderText("Paste a video URL here...")
        self.analyze_btn = QPushButton("Analyze")
        self.analyze_btn.setObjectName("primary")
        self.analyze_btn.clicked.connect(self.analyze)
        self.url_edit.returnPressed.connect(self.analyze)
        row.addWidget(self.url_edit, 1)
        row.addWidget(self.analyze_btn)
        g.addLayout(row)
        layout.addWidget(group)

        self.info_label = QLabel("Paste a URL and select Analyze to inspect available formats.")
        self.info_label.setWordWrap(True)
        self.info_label.setObjectName("muted")
        layout.addWidget(self.info_label)

        options = QHBoxLayout()
        self.quality_combo = QComboBox()
        self.quality_combo.addItem("Best available", "best")
        for q in ("2160", "1440", "1080", "720", "480", "360"):
            self.quality_combo.addItem(f"Up to {q}p", q)
        self.audio_check = QCheckBox("Audio only")
        self.audio_format = QComboBox()
        self.audio_format.addItems(["mp3", "m4a", "wav"])
        options.addWidget(QLabel("Quality:"))
        options.addWidget(self.quality_combo, 1)
        options.addWidget(self.audio_check)
        options.addWidget(self.audio_format)
        layout.addLayout(options)

        dest_row = QHBoxLayout()
        self.dest_label = QLabel(self.settings["download_dir"])
        self.dest_label.setWordWrap(True)
        self.dest_label.setObjectName("muted")
        browse = QPushButton("Choose folder")
        browse.clicked.connect(self.choose_folder)
        dest_row.addWidget(QLabel("Save to:"))
        dest_row.addWidget(self.dest_label, 1)
        dest_row.addWidget(browse)
        layout.addLayout(dest_row)

        actions = QHBoxLayout()
        self.download_btn = QPushButton("Download")
        self.download_btn.setObjectName("primary")
        self.download_btn.setEnabled(False)
        self.download_btn.clicked.connect(self.start_download)
        self.cancel_btn = QPushButton("Cancel")
        self.cancel_btn.setEnabled(False)
        self.cancel_btn.clicked.connect(self.cancel_download)
        actions.addWidget(self.download_btn)
        actions.addWidget(self.cancel_btn)
        layout.addLayout(actions)

        self.progress = QProgressBar()
        self.progress.setValue(0)
        layout.addWidget(self.progress)
        self.progress_label = QLabel("Ready")
        self.progress_label.setObjectName("muted")
        layout.addWidget(self.progress_label)
        layout.addStretch()

    def _build_history(self):
        layout = QVBoxLayout(self.history_tab)
        self.history_table = QTableWidget(0, 6)
        self.history_table.setHorizontalHeaderLabels(["Title", "Quality", "Status", "Date", "File", "URL"])
        self.history_table.horizontalHeader().setSectionResizeMode(0, QHeaderView.Stretch)
        self.history_table.horizontalHeader().setSectionResizeMode(4, QHeaderView.Stretch)
        self.history_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.history_table.setEditTriggers(QTableWidget.NoEditTriggers)
        layout.addWidget(self.history_table)
        row = QHBoxLayout()
        refresh = QPushButton("Refresh")
        refresh.clicked.connect(self.refresh_history)
        delete = QPushButton("Delete selected record")
        delete.clicked.connect(self.delete_selected)
        clear = QPushButton("Clear history")
        clear.clicked.connect(self.clear_history)
        open_file = QPushButton("Open selected file")
        open_file.clicked.connect(self.open_selected_file)
        for b in (refresh, open_file, delete, clear):
            row.addWidget(b)
        layout.addLayout(row)

    def _build_settings(self):
        layout = QVBoxLayout(self.settings_tab)
        form = QFormLayout()
        self.settings_dir = QLineEdit(self.settings["download_dir"])
        folder_btn = QPushButton("Browse")
        folder_btn.clicked.connect(self.choose_settings_folder)
        dir_row = QHBoxLayout()
        dir_row.addWidget(self.settings_dir, 1)
        dir_row.addWidget(folder_btn)
        dir_widget = QWidget()
        dir_widget.setLayout(dir_row)
        form.addRow("Default download folder:", dir_widget)
        self.max_combo = QComboBox()
        for n in (1, 2, 3, 4, 5):
            self.max_combo.addItem(str(n), n)
        idx = self.max_combo.findData(int(self.settings.get("max_downloads", 2)))
        self.max_combo.setCurrentIndex(max(0, idx))
        form.addRow("Maximum simultaneous downloads (reserved):", self.max_combo)
        layout.addLayout(form)
        save = QPushButton("Save settings")
        save.setObjectName("primary")
        save.clicked.connect(self.save_settings_clicked)
        layout.addWidget(save)
        ffmpeg_text = "Detected" if ffmpeg_available() else "Not detected — install FFmpeg and add it to PATH."
        layout.addWidget(QLabel(f"FFmpeg: {ffmpeg_text}"))
        layout.addWidget(QLabel("Engine: yt-dlp"))
        layout.addStretch()

    def analyze(self):
        url = self.url_edit.text().strip()
        if not url.startswith(("http://", "https://")):
            QMessageBox.warning(self, "Invalid URL", "Enter a valid URL beginning with http:// or https://.")
            return
        self.analyze_btn.setEnabled(False)
        self.download_btn.setEnabled(False)
        self.info_label.setText("Analyzing URL...")
        self.analysis = AnalysisWorker(url)
        self.analysis.succeeded.connect(self.analysis_succeeded)
        self.analysis.failed.connect(self.analysis_failed)
        self.analysis.finished.connect(lambda: self.analyze_btn.setEnabled(True))
        self.analysis.start()

    def analysis_succeeded(self, info):
        self.current_info = info
        self.info_label.setText(
            f"Title: {info['title']}   |   Uploader: {info['uploader'] or 'Unknown'}   |   "
            f"Available formats: {len(info['formats'])}"
        )
        self.download_btn.setEnabled(True)
        self.progress_label.setText("Analysis complete. Select options and download.")

    def analysis_failed(self, message):
        self.current_info = None
        self.info_label.setText("Could not analyze this URL.")
        QMessageBox.critical(self, "Analysis failed", message)

    def choose_folder(self):
        folder = QFileDialog.getExistingDirectory(self, "Choose download folder", self.settings["download_dir"])
        if folder:
            self.settings["download_dir"] = folder
            self.dest_label.setText(folder)
            self.save_settings()

    def choose_settings_folder(self):
        folder = QFileDialog.getExistingDirectory(self, "Choose download folder", self.settings_dir.text())
        if folder:
            self.settings_dir.setText(folder)

    def save_settings(self):
        save_settings(self.settings)

    def save_settings_clicked(self):
        folder = self.settings_dir.text().strip()
        if not folder:
            QMessageBox.warning(self, "Settings", "Choose a valid download folder.")
            return
        self.settings["download_dir"] = folder
        self.settings["max_downloads"] = self.max_combo.currentData()
        Path(folder).mkdir(parents=True, exist_ok=True)
        self.dest_label.setText(folder)
        self.save_settings()
        QMessageBox.information(self, "Settings", "Settings saved.")

    def start_download(self):
        if not self.current_info:
            return
        if self.worker and self.worker.isRunning():
            QMessageBox.information(self, "Download", "A download is already running in this starter version.")
            return
        url = self.url_edit.text().strip()
        quality = self.quality_combo.currentData()
        audio_only = self.audio_check.isChecked()
        audio_format = self.audio_format.currentText()
        title = self.current_info["title"]
        record_id = add_record(title, url, "", "Audio" if audio_only else quality, "Queued")
        self.current_record_id = record_id
        self.worker = DownloadWorker(url, self.settings["download_dir"], quality, audio_only, audio_format)
        self.worker.progress.connect(self.update_progress)
        self.worker.succeeded.connect(self.download_succeeded)
        self.worker.failed.connect(self.download_failed)
        self.worker.cancelled.connect(self.download_cancelled)
        self.worker.finished.connect(self.worker_finished)
        self.download_btn.setEnabled(False)
        self.cancel_btn.setEnabled(True)
        self.progress.setValue(0)
        self.progress_label.setText("Starting download...")
        self.worker.start()

    def update_progress(self, data):
        self.progress.setValue(data.get("percent", 0))
        label = data.get("status", "Downloading")
        if data.get("speed"):
            label += f" | {data['speed']}"
        if data.get("eta"):
            label += f" | ETA {data['eta']}"
        self.progress_label.setText(label)

    def download_succeeded(self, folder):
        update_record(self.current_record_id, "Completed", folder)
        self.progress.setValue(100)
        self.progress_label.setText("Download completed.")
        QMessageBox.information(self, "Download complete", f"Saved in:\n{folder}")
        self.refresh_history()

    def download_failed(self, message):
        update_record(self.current_record_id, "Failed")
        self.log.exception("Download failed: %s", message)
        self.progress_label.setText("Download failed.")
        QMessageBox.critical(self, "Download failed", message)
        self.refresh_history()

    def download_cancelled(self):
        update_record(self.current_record_id, "Cancelled")
        self.progress_label.setText("Download cancelled.")
        self.refresh_history()

    def cancel_download(self):
        if self.worker and self.worker.isRunning():
            self.worker.cancel()
            self.cancel_btn.setEnabled(False)
            self.progress_label.setText("Cancelling...")

    def worker_finished(self):
        self.download_btn.setEnabled(self.current_info is not None)
        self.cancel_btn.setEnabled(False)
        self.refresh_history()

    def refresh_history(self):
        if not hasattr(self, "history_table"):
            return
        rows = get_records()
        self.history_table.setRowCount(len(rows))
        for r, record in enumerate(rows):
            # id, title, url, filepath, quality, status, created_at
            values = [record[1], record[4], record[5], record[6][:19].replace("T", " "), record[3] or "", record[2]]
            for c, value in enumerate(values):
                item = QTableWidgetItem(str(value))
                item.setToolTip(str(value))
                self.history_table.setItem(r, c, item)
            self.history_table.item(r, 0).setData(Qt.UserRole, record[0])

    def selected_record(self):
        row = self.history_table.currentRow()
        if row < 0:
            return None
        return self.history_table.item(row, 0).data(Qt.UserRole)

    def delete_selected(self):
        record_id = self.selected_record()
        if record_id is None:
            return
        delete_record(record_id)
        self.refresh_history()

    def clear_history(self):
        answer = QMessageBox.question(self, "Clear history", "Delete all history records? Downloaded files will remain.")
        if answer == QMessageBox.Yes:
            clear_records()
            self.refresh_history()

    def open_selected_file(self):
        row = self.history_table.currentRow()
        if row < 0:
            return
        path = self.history_table.item(row, 4).text()
        if path and Path(path).exists():
            os.startfile(path)
        elif path and Path(path).is_dir():
            os.startfile(path)
        else:
            QMessageBox.information(self, "File unavailable", "The saved file or folder could not be found.")

    def closeEvent(self, event):
        if self.worker and self.worker.isRunning():
            self.worker.cancel()
            self.worker.wait(3000)
        event.accept()

DARK_STYLE = """
QWidget { background: #151922; color: #edf1f7; font-family: Segoe UI; font-size: 10pt; }
QMainWindow { background: #151922; }
QLineEdit, QComboBox, QTableWidget {
    background: #202735; border: 1px solid #354154; border-radius: 8px;
    padding: 9px; color: #f4f6fa; selection-background-color: #3978d4;
}
QPushButton {
    background: #2b3749; border: 0; border-radius: 8px;
    padding: 10px 16px; color: white; font-weight: 600;
}
QPushButton:hover { background: #3a4a62; }
QPushButton#primary { background: #3478df; }
QPushButton#primary:hover { background: #4689ef; }
QPushButton:disabled { background: #343b47; color: #9299a5; }
QProgressBar { background: #252e3c; border: 0; border-radius: 6px; height: 12px; text-align: center; }
QProgressBar::chunk { background: #3c91e6; border-radius: 6px; }
QHeaderView::section { background: #202735; padding: 8px; border: 0; }
QTabWidget::pane { border: 1px solid #303b4d; border-radius: 8px; }
QTabBar::tab { background: #202735; padding: 10px 18px; margin: 3px; border-radius: 6px; }
QTabBar::tab:selected { background: #3478df; }
QLabel#muted { color: #9ca8ba; }
"""

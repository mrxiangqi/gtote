from __future__ import annotations

from PySide6.QtWidgets import QComboBox, QHBoxLayout, QLineEdit, QPushButton, QTextEdit, QVBoxLayout, QWidget


class LogsView(QWidget):
    def __init__(self) -> None:
        super().__init__()
        layout = QVBoxLayout(self)

        row = QHBoxLayout()
        self.level_filter = QComboBox()
        self.level_filter.addItems(["ALL", "INFO", "WARNING", "ERROR"])
        self.keyword = QLineEdit()
        self.keyword.setPlaceholderText("Tìm theo từ khóa")
        self.btn_export = QPushButton("Export Logs")
        row.addWidget(self.level_filter)
        row.addWidget(self.keyword)
        row.addWidget(self.btn_export)
        layout.addLayout(row)

        self.text = QTextEdit()
        self.text.setReadOnly(True)
        layout.addWidget(self.text)

    def append(self, level: str, msg: str) -> None:
        want = self.level_filter.currentText()
        kw = self.keyword.text().strip().lower()
        if want != "ALL" and level != want:
            return
        if kw and kw not in msg.lower():
            return
        self.text.append(msg)

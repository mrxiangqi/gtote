from __future__ import annotations

from PySide6.QtWidgets import QHBoxLayout, QLabel, QLineEdit, QPushButton, QRadioButton, QVBoxLayout, QWidget


class TelegramView(QWidget):
    def __init__(self) -> None:
        super().__init__()
        layout = QVBoxLayout(self)

        self.input_token = QLineEdit()
        self.input_token.setEchoMode(QLineEdit.Password)
        self.input_chat = QLineEdit()
        self.input_caption = QLineEdit("{filename} | {modified_time}")

        for label, widget in [
            ("Bot token", self.input_token),
            ("Chat ID / @channel", self.input_chat),
            ("Mẫu caption", self.input_caption),
        ]:
            row = QHBoxLayout()
            row.addWidget(QLabel(label))
            row.addWidget(widget)
            layout.addLayout(row)

        mode_row = QHBoxLayout()
        self.radio_document = QRadioButton("Gửi dạng tài liệu")
        self.radio_media = QRadioButton("Gửi dạng media")
        self.radio_document.setChecked(True)
        mode_row.addWidget(self.radio_document)
        mode_row.addWidget(self.radio_media)
        layout.addLayout(mode_row)

        self.btn_test = QPushButton("Test Connection")
        self.btn_send_test = QPushButton("Gửi test message")
        layout.addWidget(self.btn_test)
        layout.addWidget(self.btn_send_test)

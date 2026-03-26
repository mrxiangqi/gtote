from __future__ import annotations

from PySide6.QtWidgets import QGridLayout, QLabel, QPushButton, QVBoxLayout, QWidget


class DashboardView(QWidget):
    def __init__(self) -> None:
        super().__init__()
        layout = QVBoxLayout(self)

        self.drive_status = QLabel("Drive: Chưa kết nối")
        self.tg_status = QLabel("Telegram: Chưa kết nối")
        self.folder_label = QLabel("Thư mục tải: -")
        self.last_sync = QLabel("Lần sync cuối: -")
        self.counter_label = QLabel("Pending: 0 | Success: 0 | Failed: 0")

        for w in [self.drive_status, self.tg_status, self.folder_label, self.last_sync, self.counter_label]:
            layout.addWidget(w)

        grid = QGridLayout()
        self.btn_connect_drive = QPushButton("Kết nối Drive")
        self.btn_test_tg = QPushButton("Test Telegram")
        self.btn_download = QPushButton("Tải ngay")
        self.btn_upload = QPushButton("Upload ngay")
        self.btn_full_sync = QPushButton("Full Sync ngay")
        self.btn_auto = QPushButton("Bật Auto Sync")
        buttons = [
            self.btn_connect_drive,
            self.btn_test_tg,
            self.btn_download,
            self.btn_upload,
            self.btn_full_sync,
            self.btn_auto,
        ]
        for i, b in enumerate(buttons):
            grid.addWidget(b, i // 2, i % 2)
        layout.addLayout(grid)

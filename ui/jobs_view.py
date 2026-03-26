from __future__ import annotations

from PySide6.QtWidgets import QHBoxLayout, QLabel, QPushButton, QTableWidget, QTableWidgetItem, QVBoxLayout, QWidget


class JobsView(QWidget):
    def __init__(self) -> None:
        super().__init__()
        layout = QVBoxLayout(self)

        self.next_run_label = QLabel("Lần chạy kế tiếp: -")
        layout.addWidget(self.next_run_label)

        self.table = QTableWidget(0, 7)
        self.table.setHorizontalHeaderLabels(["ID", "Mode", "Start", "Files", "Download", "Upload", "Status"])
        layout.addWidget(self.table)

        row = QHBoxLayout()
        self.btn_retry_failed = QPushButton("Retry Failed")
        self.btn_cancel_job = QPushButton("Hủy job đang chạy")
        self.btn_start_scheduler = QPushButton("Start Scheduler")
        self.btn_stop_scheduler = QPushButton("Stop Scheduler")
        for b in [self.btn_retry_failed, self.btn_cancel_job, self.btn_start_scheduler, self.btn_stop_scheduler]:
            row.addWidget(b)
        layout.addLayout(row)

    def set_jobs(self, jobs: list[dict]) -> None:
        self.table.setRowCount(0)
        for j in jobs:
            row = self.table.rowCount()
            self.table.insertRow(row)
            self.table.setItem(row, 0, QTableWidgetItem(str(j["id"])))
            self.table.setItem(row, 1, QTableWidgetItem(j["mode"]))
            self.table.setItem(row, 2, QTableWidgetItem(j["start"]))
            self.table.setItem(row, 3, QTableWidgetItem(str(j["files"])))
            self.table.setItem(row, 4, QTableWidgetItem(str(j["download"])))
            self.table.setItem(row, 5, QTableWidgetItem(str(j["upload"])))
            self.table.setItem(row, 6, QTableWidgetItem(j["status"]))

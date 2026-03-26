from __future__ import annotations

from PySide6.QtWidgets import (
    QCheckBox,
    QDateTimeEdit,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)


class DriveView(QWidget):
    def __init__(self) -> None:
        super().__init__()
        layout = QVBoxLayout(self)

        top = QHBoxLayout()
        self.input_link = QLineEdit()
        self.input_link.setPlaceholderText("Dán link hoặc ID Drive")
        self.btn_parse = QPushButton("Parse ID")
        self.btn_load = QPushButton("Load Files")
        top.addWidget(QLabel("Nguồn Drive:"))
        top.addWidget(self.input_link)
        top.addWidget(self.btn_parse)
        top.addWidget(self.btn_load)
        layout.addLayout(top)

        filters = QHBoxLayout()
        self.chk_recursive = QCheckBox("Quét thư mục con")
        self.input_ext = QLineEdit()
        self.input_ext.setPlaceholderText("Lọc đuôi, vd pdf")
        self.input_keyword = QLineEdit()
        self.input_keyword.setPlaceholderText("Từ khóa tên file")
        self.modified_after = QDateTimeEdit()
        self.modified_after.setCalendarPopup(True)
        self.modified_after.setSpecialValueText("Không lọc thời gian")
        filters.addWidget(self.chk_recursive)
        filters.addWidget(self.input_ext)
        filters.addWidget(self.input_keyword)
        filters.addWidget(QLabel("Sửa đổi sau:"))
        filters.addWidget(self.modified_after)
        layout.addLayout(filters)

        self.table = QTableWidget(0, 6)
        self.table.setHorizontalHeaderLabels(["Chọn", "Tên", "MIME", "Kích thước", "Sửa đổi", "Trạng thái"])
        layout.addWidget(self.table)

        self.btn_download_selected = QPushButton("Tải file đã chọn")
        layout.addWidget(self.btn_download_selected)

    def set_rows(self, items: list[dict]) -> None:
        self.table.setRowCount(0)
        for item in items:
            row = self.table.rowCount()
            self.table.insertRow(row)
            self.table.setItem(row, 0, QTableWidgetItem("✓" if item.get("checked", True) else ""))
            self.table.setItem(row, 1, QTableWidgetItem(item["name"]))
            self.table.setItem(row, 2, QTableWidgetItem(item["mime_type"]))
            self.table.setItem(row, 3, QTableWidgetItem(str(item["size"])))
            self.table.setItem(row, 4, QTableWidgetItem(item["modified_time"]))
            self.table.setItem(row, 5, QTableWidgetItem(item.get("status", "pending")))

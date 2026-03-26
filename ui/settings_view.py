from __future__ import annotations

from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QFileDialog,
    QFormLayout,
    QHBoxLayout,
    QLineEdit,
    QPushButton,
    QSpinBox,
    QVBoxLayout,
    QWidget,
)


class SettingsView(QWidget):
    def __init__(self) -> None:
        super().__init__()
        layout = QVBoxLayout(self)
        form = QFormLayout()

        folder_row = QHBoxLayout()
        self.input_folder = QLineEdit()
        self.btn_browse = QPushButton("Browse")
        folder_row.addWidget(self.input_folder)
        folder_row.addWidget(self.btn_browse)
        folder_container = QWidget()
        folder_container.setLayout(folder_row)

        self.spin_interval = QSpinBox()
        self.spin_interval.setRange(1, 1440)
        self.combo_duplicate = QComboBox()
        self.combo_duplicate.addItems(["skip", "rename", "overwrite"])
        self.combo_docs = QComboBox(); self.combo_docs.addItems(["pdf", "docx"])
        self.combo_sheets = QComboBox(); self.combo_sheets.addItems(["xlsx", "csv"])
        self.combo_slides = QComboBox(); self.combo_slides.addItems(["pptx", "pdf"])
        self.spin_workers = QSpinBox(); self.spin_workers.setRange(1, 8)
        self.spin_timeout = QSpinBox(); self.spin_timeout.setRange(5, 600)
        self.spin_retry = QSpinBox(); self.spin_retry.setRange(0, 10)
        self.chk_auto_upload = QCheckBox("Auto upload sau khi tải")
        self.chk_new_only = QCheckBox("Chỉ xử lý file mới/changed")

        form.addRow("Thư mục tải", folder_container)
        form.addRow("Chu kỳ sync (phút)", self.spin_interval)
        form.addRow("Xử lý trùng tên", self.combo_duplicate)
        form.addRow("Export Docs", self.combo_docs)
        form.addRow("Export Sheets", self.combo_sheets)
        form.addRow("Export Slides", self.combo_slides)
        form.addRow("Số task đồng thời", self.spin_workers)
        form.addRow("Timeout (giây)", self.spin_timeout)
        form.addRow("Số lần retry", self.spin_retry)
        form.addRow(self.chk_auto_upload)
        form.addRow(self.chk_new_only)
        layout.addLayout(form)

        self.btn_save = QPushButton("Lưu cài đặt")
        layout.addWidget(self.btn_save)

        self.btn_browse.clicked.connect(self.pick_folder)

    def pick_folder(self) -> None:
        folder = QFileDialog.getExistingDirectory(self, "Chọn thư mục tải")
        if folder:
            self.input_folder.setText(folder)

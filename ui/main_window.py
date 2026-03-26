from __future__ import annotations

from datetime import datetime

from PySide6.QtCore import QObject, QRunnable, QThreadPool, Signal
from PySide6.QtWidgets import (
    QHBoxLayout,
    QListWidget,
    QMainWindow,
    QMessageBox,
    QStackedWidget,
    QWidget,
)

from config.settings import ConfigManager
from services.scheduler_service import SchedulerService
from ui.dashboard_view import DashboardView
from ui.drive_view import DriveView
from ui.jobs_view import JobsView
from ui.logs_view import LogsView
from ui.settings_view import SettingsView
from ui.telegram_view import TelegramView
from utils.helpers import format_dt
from utils.link_parser import parse_drive_input
from utils.validators import validate_bot_token


class WorkerSignals(QObject):
    finished = Signal(object)
    error = Signal(str)


class Worker(QRunnable):
    def __init__(self, fn, *args, **kwargs) -> None:
        super().__init__()
        self.fn = fn
        self.args = args
        self.kwargs = kwargs
        self.signals = WorkerSignals()

    def run(self) -> None:
        try:
            result = self.fn(*self.args, **self.kwargs)
            self.signals.finished.emit(result)
        except Exception as exc:  # noqa: BLE001
            self.signals.error.emit(str(exc))


class MainWindow(QMainWindow):
    def __init__(
        self,
        logger,
        log_emitter,
        config_manager: ConfigManager,
        settings,
        drive_service,
        telegram_service,
        sync_service,
        job_repo,
    ) -> None:
        super().__init__()
        self.logger = logger
        self.config_manager = config_manager
        self.settings = settings
        self.drive_service = drive_service
        self.telegram_service = telegram_service
        self.sync_service = sync_service
        self.job_repo = job_repo
        self.pool = QThreadPool.globalInstance()
        self.current_drive_items = []
        self.current_folder_id = ""

        self.setWindowTitle("Drive -> Telegram Sync")
        self.resize(1300, 760)

        root = QWidget()
        self.setCentralWidget(root)
        layout = QHBoxLayout(root)

        self.sidebar = QListWidget()
        self.sidebar.addItems(["Dashboard", "Google Drive", "Telegram", "Sync Jobs", "Logs", "Settings"])
        self.stack = QStackedWidget()

        self.dashboard = DashboardView()
        self.drive = DriveView()
        self.telegram = TelegramView()
        self.jobs = JobsView()
        self.logs = LogsView()
        self.settings_view = SettingsView()

        for w in [self.dashboard, self.drive, self.telegram, self.jobs, self.logs, self.settings_view]:
            self.stack.addWidget(w)

        layout.addWidget(self.sidebar, 1)
        layout.addWidget(self.stack, 5)

        self.sidebar.currentRowChanged.connect(self.stack.setCurrentIndex)
        self.sidebar.setCurrentRow(0)
        log_emitter.message.connect(self.logs.append)

        self.scheduler = SchedulerService()
        self.scheduler.tick.connect(self.jobs.next_run_label.setText)
        self.scheduler.trigger.connect(self.on_full_sync)

        self._bind_events()
        self._load_settings_to_ui()
        self.refresh_jobs()

    def _bind_events(self) -> None:
        self.dashboard.btn_connect_drive.clicked.connect(self.on_connect_drive)
        self.dashboard.btn_test_tg.clicked.connect(self.on_test_telegram)
        self.dashboard.btn_full_sync.clicked.connect(self.on_full_sync)
        self.dashboard.btn_auto.clicked.connect(self.on_start_scheduler)

        self.drive.btn_parse.clicked.connect(self.on_parse_drive)
        self.drive.btn_load.clicked.connect(self.on_load_files)
        self.drive.btn_download_selected.clicked.connect(self.on_download_selected)

        self.telegram.btn_test.clicked.connect(self.on_test_telegram)
        self.telegram.btn_send_test.clicked.connect(self.on_send_test_message)

        self.jobs.btn_start_scheduler.clicked.connect(self.on_start_scheduler)
        self.jobs.btn_stop_scheduler.clicked.connect(self.on_stop_scheduler)
        self.jobs.btn_cancel_job.clicked.connect(self.sync_service.cancel)
        self.jobs.btn_retry_failed.clicked.connect(self.on_full_sync)

        self.settings_view.btn_save.clicked.connect(self.on_save_settings)

    def _load_settings_to_ui(self) -> None:
        s = self.settings
        self.settings_view.input_folder.setText(s.download_folder)
        self.settings_view.spin_interval.setValue(s.sync_interval_minutes)
        self.settings_view.combo_duplicate.setCurrentText(s.duplicate_mode)
        self.settings_view.combo_docs.setCurrentText(s.docs_export)
        self.settings_view.combo_sheets.setCurrentText(s.sheets_export)
        self.settings_view.combo_slides.setCurrentText(s.slides_export)
        self.settings_view.spin_workers.setValue(s.max_concurrent_tasks)
        self.settings_view.spin_timeout.setValue(s.timeout_seconds)
        self.settings_view.spin_retry.setValue(s.retry_count)
        self.settings_view.chk_auto_upload.setChecked(s.auto_upload_after_download)
        self.settings_view.chk_new_only.setChecked(s.process_new_only)
        self.dashboard.folder_label.setText(f"Thư mục tải: {s.download_folder}")

    def on_save_settings(self) -> None:
        s = self.settings
        s.download_folder = self.settings_view.input_folder.text().strip()
        s.sync_interval_minutes = self.settings_view.spin_interval.value()
        s.duplicate_mode = self.settings_view.combo_duplicate.currentText()
        s.docs_export = self.settings_view.combo_docs.currentText()
        s.sheets_export = self.settings_view.combo_sheets.currentText()
        s.slides_export = self.settings_view.combo_slides.currentText()
        s.max_concurrent_tasks = self.settings_view.spin_workers.value()
        s.timeout_seconds = self.settings_view.spin_timeout.value()
        s.retry_count = self.settings_view.spin_retry.value()
        s.auto_upload_after_download = self.settings_view.chk_auto_upload.isChecked()
        s.process_new_only = self.settings_view.chk_new_only.isChecked()
        self.config_manager.save_settings(s)
        self.dashboard.folder_label.setText(f"Thư mục tải: {s.download_folder}")
        QMessageBox.information(self, "OK", "Đã lưu cài đặt")

    def on_connect_drive(self) -> None:
        worker = Worker(self.drive_service.connect)
        worker.signals.finished.connect(lambda _: self.dashboard.drive_status.setText("Drive: Đã kết nối"))
        worker.signals.error.connect(self._show_error)
        self.pool.start(worker)

    def on_parse_drive(self) -> None:
        try:
            parsed = parse_drive_input(self.drive.input_link.text())
            self.current_folder_id = parsed.item_id
            QMessageBox.information(self, "Parse thành công", f"ID: {parsed.item_id} | Loại: {parsed.kind}")
        except Exception as exc:  # noqa: BLE001
            self._show_error(str(exc))

    def on_load_files(self) -> None:
        if not self.current_folder_id:
            self.on_parse_drive()
        worker = Worker(
            self.drive_service.list_folder_files,
            self.current_folder_id,
            self.drive.chk_recursive.isChecked(),
        )
        worker.signals.finished.connect(self._on_files_loaded)
        worker.signals.error.connect(self._show_error)
        self.pool.start(worker)

    def _on_files_loaded(self, items) -> None:
        self.current_drive_items = items
        filtered = self.drive_service.filter_files(
            items,
            self.drive.input_ext.text(),
            self.drive.input_keyword.text(),
            None,
        )
        self.drive.set_rows(
            [
                {
                    "name": x.name,
                    "mime_type": x.mime_type,
                    "size": x.size,
                    "modified_time": format_dt(x.modified_time),
                    "status": x.status,
                    "checked": x.is_checked,
                }
                for x in filtered
            ]
        )

    def on_test_telegram(self) -> None:
        token = self.telegram.input_token.text().strip()
        if not validate_bot_token(token):
            self._show_error("Bot token không hợp lệ")
            return
        self.telegram_service.configure(token)
        worker = Worker(self.telegram_service.test_connection)
        worker.signals.finished.connect(lambda _: self.dashboard.tg_status.setText("Telegram: Đã kết nối"))
        worker.signals.error.connect(self._show_error)
        self.pool.start(worker)

    def on_send_test_message(self) -> None:
        chat_id = self.telegram.input_chat.text().strip()
        worker = Worker(self.telegram_service.send_test_message, chat_id)
        worker.signals.finished.connect(lambda _: QMessageBox.information(self, "OK", "Đã gửi tin nhắn test"))
        worker.signals.error.connect(self._show_error)
        self.pool.start(worker)

    def on_download_selected(self) -> None:
        QMessageBox.information(self, "Thông báo", "MVP: dùng Full Sync để tải + upload tự động")

    def on_full_sync(self) -> None:
        if not self.current_folder_id:
            self._show_error("Vui lòng nhập link/ID thư mục Drive trước")
            return
        chat_id = self.telegram.input_chat.text().strip()
        caption = self.telegram.input_caption.text().strip() or "{filename}"
        as_document = self.telegram.radio_document.isChecked()

        worker = Worker(
            self.sync_service.run_full_sync,
            self.current_folder_id,
            self.drive.chk_recursive.isChecked(),
            self.settings,
            chat_id,
            caption,
            as_document,
            None,
        )
        worker.signals.finished.connect(self._on_sync_finished)
        worker.signals.error.connect(self._show_error)
        self.pool.start(worker)

    def _on_sync_finished(self, result: dict) -> None:
        self.dashboard.last_sync.setText(f"Lần sync cuối: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        self.dashboard.counter_label.setText(
            f"Pending: 0 | Success: {result['upload_success']} | Failed: {result['failed']}"
        )
        self.refresh_jobs()
        QMessageBox.information(self, "Full Sync", f"Kết quả: {result}")

    def refresh_jobs(self) -> None:
        jobs = self.job_repo.list_recent(100)
        self.jobs.set_jobs(
            [
                {
                    "id": j.id,
                    "mode": j.run_mode,
                    "start": format_dt(j.started_at),
                    "files": j.files_detected,
                    "download": j.download_success,
                    "upload": j.upload_success,
                    "status": j.status,
                }
                for j in jobs
            ]
        )

    def on_start_scheduler(self) -> None:
        self.scheduler.start(self.settings.sync_interval_minutes)
        QMessageBox.information(self, "Scheduler", "Đã bật scheduler")

    def on_stop_scheduler(self) -> None:
        self.scheduler.stop()
        QMessageBox.information(self, "Scheduler", "Đã dừng scheduler")

    def _show_error(self, message: str) -> None:
        self.logger.error(message)
        QMessageBox.critical(self, "Lỗi", message)

from __future__ import annotations

from pathlib import Path

from config.settings import ConfigManager
from services.google_drive_service import GoogleDriveService
from services.sync_service import SyncService
from services.telegram_service import TelegramService
from storage.database import Database
from storage.repositories import JobHistoryRepository, ProcessedFileRepository
from utils.logger import setup_logger


class AppContext:
    def __init__(self, base_dir: Path | None = None) -> None:
        self.base_dir = base_dir or Path(__file__).resolve().parent

        self.config_manager = ConfigManager(self.base_dir)
        self.settings = self.config_manager.load_settings()

        self.logger, self.log_emitter = setup_logger(self.base_dir)

        self.db = Database(self.base_dir / "data" / "app.db")
        self.processed_repo = ProcessedFileRepository(self.db)
        self.job_repo = JobHistoryRepository(self.db)

        self.drive_service = GoogleDriveService(
            logger=self.logger,
            creds_file=self.base_dir / "config" / "credentials.json",
            token_file=self.base_dir / "config" / "token.json",
        )
        self.telegram_service = TelegramService(self.logger)

        self.sync_service = SyncService(
            logger=self.logger,
            drive_service=self.drive_service,
            telegram_service=self.telegram_service,
            processed_repo=self.processed_repo,
            job_repo=self.job_repo,
        )

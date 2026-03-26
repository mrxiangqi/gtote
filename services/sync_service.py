from __future__ import annotations

import threading
from datetime import datetime
from pathlib import Path

from models.file_item import FileItem
from storage.repositories import JobHistoryRepository, ProcessedFileRepository
from utils.helpers import format_dt


class SyncService:
    def __init__(
        self,
        logger,
        drive_service,
        telegram_service,
        processed_repo: ProcessedFileRepository,
        job_repo: JobHistoryRepository,
    ) -> None:
        self.logger = logger
        self.drive_service = drive_service
        self.telegram_service = telegram_service
        self.processed_repo = processed_repo
        self.job_repo = job_repo
        self._cancel_event = threading.Event()

    def cancel(self) -> None:
        self._cancel_event.set()

    def reset_cancel(self) -> None:
        self._cancel_event.clear()

    def decide_sync_candidates(self, files: list[FileItem], process_new_only: bool) -> list[FileItem]:
        if not process_new_only:
            return files
        candidates: list[FileItem] = []
        for item in files:
            mod = item.modified_time.isoformat() if item.modified_time else None
            if not self.processed_repo.exists(item.drive_id, mod):
                candidates.append(item)
        return candidates

    def run_full_sync(
        self,
        folder_id: str,
        recursive: bool,
        settings,
        chat_id: str,
        caption_template: str,
        as_document: bool,
        progress_cb=None,
    ) -> dict:
        self.reset_cancel()
        job_id = self.job_repo.create("full_sync")
        download_ok = upload_ok = failed = 0
        try:
            files = self.drive_service.list_folder_files(folder_id, recursive=recursive)
            candidates = self.decide_sync_candidates(files, settings.process_new_only)
            for idx, item in enumerate(candidates, start=1):
                if self._cancel_event.is_set():
                    raise RuntimeError("Job đã bị hủy")
                try:
                    item.status = "downloading"
                    path = self.drive_service.download_file(
                        item,
                        settings.download_folder,
                        settings.duplicate_mode,
                        {
                            "application/vnd.google-apps.document": settings.docs_export,
                            "application/vnd.google-apps.spreadsheet": settings.sheets_export,
                            "application/vnd.google-apps.presentation": settings.slides_export,
                        },
                    )
                    item.local_path = path
                    item.status = "success"
                    download_ok += 1

                    caption = caption_template.format(
                        filename=item.name,
                        modified_time=format_dt(item.modified_time),
                    )
                    result = self.telegram_service.upload_file(chat_id, path, caption, as_document=as_document)
                    msg_id = str(result.get("message_id")) if isinstance(result, dict) else None
                    upload_ok += 1
                    self.processed_repo.save(
                        drive_file_id=item.drive_id,
                        file_name=item.name,
                        mime_type=item.mime_type,
                        modified_time=item.modified_time.isoformat() if item.modified_time else None,
                        checksum=item.checksum,
                        local_path=str(path),
                        telegram_target=chat_id,
                        telegram_message_id=msg_id,
                    )
                except Exception as exc:  # noqa: BLE001
                    failed += 1
                    item.status = "failed"
                    item.error_message = str(exc)
                    self.logger.error("Xử lý file thất bại %s: %s", item.name, exc)
                if progress_cb:
                    progress_cb(idx, len(candidates), item)

            status = "success" if failed == 0 else "partial"
            self.job_repo.complete(job_id, len(files), download_ok, upload_ok, failed, status)
            return {
                "status": status,
                "files_detected": len(files),
                "processed": len(candidates),
                "download_success": download_ok,
                "upload_success": upload_ok,
                "failed": failed,
            }
        except Exception as exc:  # noqa: BLE001
            self.job_repo.complete(job_id, 0, download_ok, upload_ok, failed + 1, "failed", str(exc))
            raise

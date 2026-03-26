from __future__ import annotations

from datetime import datetime

from models.job_record import JobRecord
from storage.database import Database


class ProcessedFileRepository:
    def __init__(self, db: Database) -> None:
        self.db = db

    def exists(self, drive_file_id: str, modified_time: str | None) -> bool:
        with self.db.connect() as conn:
            row = conn.execute(
                "SELECT 1 FROM processed_files WHERE drive_file_id=? AND modified_time=?",
                (drive_file_id, modified_time),
            ).fetchone()
        return row is not None

    def save(
        self,
        drive_file_id: str,
        file_name: str,
        mime_type: str,
        modified_time: str | None,
        checksum: str | None,
        local_path: str,
        telegram_target: str,
        telegram_message_id: str | None,
    ) -> None:
        with self.db.connect() as conn:
            conn.execute(
                """
                INSERT OR IGNORE INTO processed_files (
                    drive_file_id, file_name, mime_type, modified_time, checksum,
                    local_path, telegram_target, telegram_message_id, uploaded_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    drive_file_id,
                    file_name,
                    mime_type,
                    modified_time,
                    checksum,
                    local_path,
                    telegram_target,
                    telegram_message_id,
                    datetime.utcnow().isoformat(),
                ),
            )


class JobHistoryRepository:
    def __init__(self, db: Database) -> None:
        self.db = db

    def create(self, run_mode: str) -> int:
        now = datetime.utcnow().isoformat()
        with self.db.connect() as conn:
            cur = conn.execute(
                "INSERT INTO job_history (run_mode, started_at, status) VALUES (?, ?, ?)",
                (run_mode, now, "running"),
            )
            return int(cur.lastrowid)

    def complete(
        self,
        job_id: int,
        files_detected: int,
        download_success: int,
        upload_success: int,
        failed_count: int,
        status: str,
        error_message: str | None = None,
    ) -> None:
        with self.db.connect() as conn:
            conn.execute(
                """
                UPDATE job_history
                SET ended_at=?, files_detected=?, download_success=?, upload_success=?,
                    failed_count=?, status=?, error_message=?
                WHERE id=?
                """,
                (
                    datetime.utcnow().isoformat(),
                    files_detected,
                    download_success,
                    upload_success,
                    failed_count,
                    status,
                    error_message,
                    job_id,
                ),
            )

    def list_recent(self, limit: int = 100) -> list[JobRecord]:
        with self.db.connect() as conn:
            rows = conn.execute(
                "SELECT * FROM job_history ORDER BY id DESC LIMIT ?", (limit,)
            ).fetchall()
        return [
            JobRecord(
                id=r["id"],
                run_mode=r["run_mode"],
                started_at=datetime.fromisoformat(r["started_at"]),
                ended_at=datetime.fromisoformat(r["ended_at"]) if r["ended_at"] else None,
                files_detected=r["files_detected"],
                download_success=r["download_success"],
                upload_success=r["upload_success"],
                failed_count=r["failed_count"],
                status=r["status"],
                error_message=r["error_message"],
            )
            for r in rows
        ]

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass(slots=True)
class JobRecord:
    id: Optional[int]
    run_mode: str
    started_at: datetime
    ended_at: Optional[datetime] = None
    files_detected: int = 0
    download_success: int = 0
    upload_success: int = 0
    failed_count: int = 0
    status: str = "running"
    error_message: Optional[str] = None

    @property
    def duration_seconds(self) -> float:
        if not self.ended_at:
            return 0.0
        return (self.ended_at - self.started_at).total_seconds()

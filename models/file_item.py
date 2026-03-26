from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Optional


@dataclass(slots=True)
class FileItem:
    drive_id: str
    name: str
    mime_type: str
    size: int = 0
    modified_time: Optional[datetime] = None
    status: str = "pending"
    local_path: Optional[Path] = None
    is_checked: bool = True
    parent_id: Optional[str] = None
    checksum: Optional[str] = None
    telegram_message_id: Optional[str] = None
    error_message: Optional[str] = None
    metadata: dict = field(default_factory=dict)

    @property
    def ext(self) -> str:
        if "." not in self.name:
            return ""
        return self.name.rsplit(".", 1)[-1].lower()

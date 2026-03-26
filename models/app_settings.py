from __future__ import annotations

from dataclasses import asdict, dataclass
from pathlib import Path


@dataclass(slots=True)
class AppSettings:
    download_folder: str = "downloads"
    sync_interval_minutes: int = 30
    duplicate_mode: str = "rename"
    docs_export: str = "pdf"
    sheets_export: str = "xlsx"
    slides_export: str = "pptx"
    max_concurrent_tasks: int = 2
    timeout_seconds: int = 60
    retry_count: int = 2
    auto_upload_after_download: bool = True
    process_new_only: bool = True
    recursive_scan: bool = False

    def normalize(self, base_dir: Path) -> None:
        path = Path(self.download_folder)
        if not path.is_absolute():
            path = base_dir / path
        self.download_folder = str(path.resolve())

    def to_dict(self) -> dict:
        return asdict(self)

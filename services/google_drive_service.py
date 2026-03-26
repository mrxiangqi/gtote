from __future__ import annotations

import io
from datetime import datetime
from pathlib import Path
from typing import Iterable

from models.file_item import FileItem
from utils.helpers import ensure_folder

GOOGLE_EXPORT_MAP = {
    "application/vnd.google-apps.document": {
        "pdf": "application/pdf",
        "docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    },
    "application/vnd.google-apps.spreadsheet": {
        "xlsx": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        "csv": "text/csv",
    },
    "application/vnd.google-apps.presentation": {
        "pptx": "application/vnd.openxmlformats-officedocument.presentationml.presentation",
        "pdf": "application/pdf",
    },
}


class GoogleDriveService:
    def __init__(self, logger, creds_file: Path, token_file: Path) -> None:
        self.logger = logger
        self.creds_file = creds_file
        self.token_file = token_file
        self.service = None

    def connect(self) -> None:
        try:
            from google.auth.transport.requests import Request
            from google.oauth2.credentials import Credentials
            from google_auth_oauthlib.flow import InstalledAppFlow
            from googleapiclient.discovery import build
        except ImportError as exc:
            raise RuntimeError("Thiếu package Google API. Cài từ requirements.txt") from exc

        scopes = ["https://www.googleapis.com/auth/drive.readonly"]
        creds = None
        if self.token_file.exists():
            creds = Credentials.from_authorized_user_file(str(self.token_file), scopes)
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                creds.refresh(Request())
            else:
                flow = InstalledAppFlow.from_client_secrets_file(str(self.creds_file), scopes)
                creds = flow.run_local_server(port=0)
            self.token_file.write_text(creds.to_json(), encoding="utf-8")
        self.service = build("drive", "v3", credentials=creds)
        self.logger.info("Đã kết nối Google Drive")

    def is_connected(self) -> bool:
        return self.service is not None

    def test_connection(self) -> bool:
        if not self.service:
            return False
        self.service.about().get(fields="user").execute()
        return True

    def list_folder_files(self, folder_id: str, recursive: bool = False) -> list[FileItem]:
        if not self.service:
            raise RuntimeError("Chưa kết nối Google Drive")
        collected: list[FileItem] = []
        self._list_recursive(folder_id, recursive, collected)
        return collected

    def _list_recursive(self, folder_id: str, recursive: bool, collected: list[FileItem]) -> None:
        q = f"'{folder_id}' in parents and trashed=false"
        page_token = None
        while True:
            response = self.service.files().list(
                q=q,
                fields="nextPageToken, files(id,name,mimeType,size,modifiedTime,parents,md5Checksum)",
                pageToken=page_token,
            ).execute()
            for f in response.get("files", []):
                if f["mimeType"] == "application/vnd.google-apps.folder":
                    if recursive:
                        self._list_recursive(f["id"], recursive, collected)
                    continue
                modified = datetime.fromisoformat(f["modifiedTime"].replace("Z", "+00:00"))
                collected.append(
                    FileItem(
                        drive_id=f["id"],
                        name=f["name"],
                        mime_type=f["mimeType"],
                        size=int(f.get("size", 0)),
                        modified_time=modified,
                        parent_id=(f.get("parents") or [None])[0],
                        checksum=f.get("md5Checksum"),
                    )
                )
            page_token = response.get("nextPageToken")
            if not page_token:
                break

    def download_file(
        self,
        file_item: FileItem,
        download_dir: str,
        duplicate_mode: str,
        export_choices: dict[str, str],
    ) -> Path:
        if not self.service:
            raise RuntimeError("Chưa kết nối Google Drive")
        folder = ensure_folder(download_dir)
        target = folder / file_item.name
        target = self._resolve_duplicate(target, duplicate_mode)

        if file_item.mime_type in GOOGLE_EXPORT_MAP:
            export_format = export_choices.get(file_item.mime_type, "pdf")
            export_mime = GOOGLE_EXPORT_MAP[file_item.mime_type][export_format]
            request = self.service.files().export_media(fileId=file_item.drive_id, mimeType=export_mime)
            suffix = {
                "pdf": ".pdf",
                "docx": ".docx",
                "xlsx": ".xlsx",
                "csv": ".csv",
                "pptx": ".pptx",
            }.get(export_format, "")
            target = target.with_suffix(suffix)
        else:
            request = self.service.files().get_media(fileId=file_item.drive_id)

        from googleapiclient.http import MediaIoBaseDownload

        buffer = io.BytesIO()
        downloader = MediaIoBaseDownload(buffer, request)
        done = False
        while not done:
            _, done = downloader.next_chunk()
        target.write_bytes(buffer.getvalue())
        return target

    def _resolve_duplicate(self, path: Path, mode: str) -> Path:
        if not path.exists():
            return path
        if mode == "skip":
            raise FileExistsError(f"File đã tồn tại: {path.name}")
        if mode == "overwrite":
            return path
        stem, suffix = path.stem, path.suffix
        idx = 1
        while True:
            new_path = path.with_name(f"{stem}_{idx}{suffix}")
            if not new_path.exists():
                return new_path
            idx += 1

    @staticmethod
    def filter_files(
        files: Iterable[FileItem],
        ext_filter: str = "",
        keyword: str = "",
        modified_after: datetime | None = None,
    ) -> list[FileItem]:
        ext_filter = ext_filter.strip().lower().lstrip(".")
        keyword = keyword.strip().lower()
        filtered: list[FileItem] = []
        for item in files:
            if ext_filter and item.ext != ext_filter:
                continue
            if keyword and keyword not in item.name.lower():
                continue
            if modified_after and item.modified_time and item.modified_time < modified_after:
                continue
            filtered.append(item)
        return filtered

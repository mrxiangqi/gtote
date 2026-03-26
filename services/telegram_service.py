from __future__ import annotations

from pathlib import Path

import requests

MEDIA_EXTENSIONS = {".jpg", ".jpeg", ".png", ".gif", ".mp4", ".mov", ".mkv"}
BOT_MAX_FILE_BYTES = 50 * 1024 * 1024


class TelegramService:
    def __init__(self, logger) -> None:
        self.logger = logger
        self.bot_token = ""

    def configure(self, bot_token: str) -> None:
        self.bot_token = bot_token.strip()

    def _url(self, method: str) -> str:
        return f"https://api.telegram.org/bot{self.bot_token}/{method}"

    def test_connection(self) -> bool:
        resp = requests.get(self._url("getMe"), timeout=15)
        resp.raise_for_status()
        payload = resp.json()
        if not payload.get("ok"):
            raise RuntimeError(payload)
        return True

    def send_test_message(self, chat_id: str, text: str = "Kết nối Telegram thành công") -> dict:
        return self._post("sendMessage", data={"chat_id": chat_id, "text": text})

    def upload_file(
        self,
        chat_id: str,
        file_path: Path,
        caption: str,
        as_document: bool = True,
    ) -> dict:
        size = file_path.stat().st_size
        if size > BOT_MAX_FILE_BYTES:
            raise ValueError(f"File {file_path.name} vượt giới hạn bot 50MB")

        if as_document or file_path.suffix.lower() not in MEDIA_EXTENSIONS:
            method = "sendDocument"
            field = "document"
        else:
            if file_path.suffix.lower() in {".mp4", ".mov", ".mkv"}:
                method = "sendVideo"
                field = "video"
            else:
                method = "sendPhoto"
                field = "photo"

        with file_path.open("rb") as f:
            result = self._post(method, data={"chat_id": chat_id, "caption": caption}, files={field: f})
        return result

    def _post(self, method: str, data: dict, files=None) -> dict:
        resp = requests.post(self._url(method), data=data, files=files, timeout=60)
        resp.raise_for_status()
        payload = resp.json()
        if not payload.get("ok"):
            raise RuntimeError(payload)
        return payload["result"]

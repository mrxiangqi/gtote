from __future__ import annotations

import re
from dataclasses import dataclass


@dataclass(slots=True)
class ParsedDriveInput:
    item_id: str
    kind: str


FILE_PATTERNS = [
    re.compile(r"/file/d/([a-zA-Z0-9_-]+)"),
    re.compile(r"id=([a-zA-Z0-9_-]+)"),
]
FOLDER_PATTERNS = [
    re.compile(r"/folders/([a-zA-Z0-9_-]+)"),
]
RAW_ID_PATTERN = re.compile(r"^[a-zA-Z0-9_-]{10,}$")


def parse_drive_input(text: str) -> ParsedDriveInput:
    value = text.strip()
    for pattern in FOLDER_PATTERNS:
        m = pattern.search(value)
        if m:
            return ParsedDriveInput(item_id=m.group(1), kind="folder")
    for pattern in FILE_PATTERNS:
        m = pattern.search(value)
        if m:
            return ParsedDriveInput(item_id=m.group(1), kind="file")
    if RAW_ID_PATTERN.match(value):
        return ParsedDriveInput(item_id=value, kind="unknown")
    raise ValueError("Không thể phân tích link hoặc ID Google Drive")

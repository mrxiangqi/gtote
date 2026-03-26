from __future__ import annotations

import re
from pathlib import Path

from models.app_settings import AppSettings


class ValidationError(ValueError):
    pass


def validate_settings(settings: AppSettings) -> None:
    if settings.sync_interval_minutes <= 0:
        raise ValidationError("sync_interval_minutes must be > 0")
    if settings.duplicate_mode not in {"skip", "rename", "overwrite"}:
        raise ValidationError("duplicate_mode invalid")
    if settings.max_concurrent_tasks <= 0:
        raise ValidationError("max_concurrent_tasks must be > 0")
    if settings.timeout_seconds <= 0:
        raise ValidationError("timeout_seconds must be > 0")
    if settings.retry_count < 0:
        raise ValidationError("retry_count must be >= 0")


def validate_bot_token(token: str) -> bool:
    return bool(re.match(r"^\d+:[\w-]{20,}$", token.strip()))


def validate_download_path(path: str) -> bool:
    return bool(path and Path(path).expanduser())

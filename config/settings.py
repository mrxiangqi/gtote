from __future__ import annotations

import json
from dataclasses import asdict
from pathlib import Path
from typing import Any

from dotenv import load_dotenv

from models.app_settings import AppSettings
from utils.validators import validate_settings


class ConfigManager:
    def __init__(self, base_dir: Path | None = None) -> None:
        self.base_dir = base_dir or Path(__file__).resolve().parent.parent
        self.config_dir = self.base_dir / "config"
        self.config_dir.mkdir(parents=True, exist_ok=True)
        self.settings_file = self.config_dir / "app_settings.json"
        load_dotenv(self.base_dir / ".env")

    def load_settings(self) -> AppSettings:
        if not self.settings_file.exists():
            settings = AppSettings()
            settings.normalize(self.base_dir)
            self.save_settings(settings)
            return settings
        raw = json.loads(self.settings_file.read_text(encoding="utf-8"))
        settings = AppSettings(**raw)
        settings.normalize(self.base_dir)
        validate_settings(settings)
        return settings

    def save_settings(self, settings: AppSettings) -> None:
        validate_settings(settings)
        settings.normalize(self.base_dir)
        payload: dict[str, Any] = asdict(settings)
        self.settings_file.write_text(json.dumps(payload, indent=2), encoding="utf-8")

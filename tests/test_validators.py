import pytest

from models.app_settings import AppSettings
from utils.validators import ValidationError, validate_settings


def test_validate_settings_ok() -> None:
    validate_settings(AppSettings())


def test_validate_settings_invalid_duplicate() -> None:
    with pytest.raises(ValidationError):
        validate_settings(AppSettings(duplicate_mode="bad"))

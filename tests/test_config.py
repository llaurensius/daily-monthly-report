import os
import pytest
from pydantic import ValidationError

def test_settings_loading_success():
    # Because conftest.py sets env vars, importing settings should work
    from app.core.config import Settings
    settings = Settings()
    assert settings.PRTG_HOST == "https://mock.prtg.local"
    assert settings.PRTG_PASSHASH == "testhash"

def test_settings_loading_failure(monkeypatch):
    monkeypatch.delenv("PRTG_HOST", raising=False)
    from app.core.config import Settings
    with pytest.raises(ValidationError) as exc_info:
        Settings()
    assert "PRTG_HOST" in str(exc_info.value)

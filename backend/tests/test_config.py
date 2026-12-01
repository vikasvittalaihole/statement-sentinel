import pytest
from pydantic import ValidationError

from app.config import Settings

REQUIRED = {
    "APP_ENV": "test",
    "DATABASE_URL": "postgresql://user:pass@localhost:5432/db",
    "REDIS_URL": "redis://localhost:6379/0",
    "S3_ENDPOINT_URL": "http://localhost:9000",
    "S3_BUCKET": "statements",
    "S3_ACCESS_KEY": "access",
    "S3_SECRET_KEY": "secret",
    "SECRET_KEY": "test-secret",
}


def set_env(monkeypatch):
    for name, value in REQUIRED.items():
        monkeypatch.setenv(name, value)


def test_settings_load_when_all_variables_set(monkeypatch):
    set_env(monkeypatch)
    settings = Settings(_env_file=None)
    assert settings.app_env == "test"
    assert settings.s3_bucket == "statements"


def test_missing_variable_raises_clear_error(monkeypatch):
    set_env(monkeypatch)
    monkeypatch.delenv("SECRET_KEY")
    with pytest.raises(ValidationError) as error:
        Settings(_env_file=None)
    assert "secret_key" in str(error.value)
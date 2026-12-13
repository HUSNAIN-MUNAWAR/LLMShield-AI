from __future__ import annotations

import pytest

from app.core.config import Settings


def test_production_rejects_demo_defaults() -> None:
    settings = Settings(app_env="production")
    with pytest.raises(ValueError, match="JWT_SECRET"):
        settings.validate_runtime_security()


def test_production_accepts_explicit_non_demo_configuration(monkeypatch) -> None:
    monkeypatch.setenv("CORS_ORIGINS", "https://shield.example.com")
    settings = Settings(
        app_env="production",
        jwt_secret="a" * 48,
        access_token_minutes=30,
        llm_provider="openai",
        enable_demo_targets=False,
        enable_demo_users=False,
    )
    settings.validate_runtime_security()


def test_production_rejects_long_access_tokens() -> None:
    settings = Settings(
        app_env="production",
        jwt_secret="a" * 48,
        access_token_minutes=61,
        llm_provider="openai",
        enable_demo_targets=False,
        enable_demo_users=False,
    )
    with pytest.raises(ValueError, match="ACCESS_TOKEN_MINUTES"):
        settings.validate_runtime_security()

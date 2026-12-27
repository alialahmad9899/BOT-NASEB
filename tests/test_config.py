from app.config import Settings


def test_settings_requires_token_and_at_least_one_admin(monkeypatch):
    monkeypatch.setenv("TELEGRAM_BOT_TOKEN", "token")
    monkeypatch.setenv("ADMIN_USER_IDS", "123")

    settings = Settings.from_env()

    assert settings.telegram_bot_token == "token"
    assert settings.admin_user_ids == frozenset({123})
    assert settings.ai_model == "gemini-3.5-flash-lite"


def test_settings_migrates_legacy_gemini_model(monkeypatch):
    monkeypatch.setenv("TELEGRAM_BOT_TOKEN", "token")
    monkeypatch.setenv("ADMIN_USER_IDS", "123")
    monkeypatch.setenv("AI_MODEL", "gemini-2.5-flash-lite")

    settings = Settings.from_env()

    assert settings.ai_model == "gemini-3.5-flash-lite"



def test_settings_requires_webhook_secret_when_public_url_is_configured(monkeypatch):
    from app.config import SettingsError

    monkeypatch.setenv("TELEGRAM_BOT_TOKEN", "token")
    monkeypatch.setenv("ADMIN_USER_IDS", "123")
    monkeypatch.setenv("RENDER_EXTERNAL_URL", "https://bot.example.com")
    monkeypatch.delenv("PUBLIC_BASE_URL", raising=False)
    monkeypatch.delenv("WEBHOOK_SECRET", raising=False)

    try:
        Settings.from_env()
    except SettingsError as exc:
        assert "WEBHOOK_SECRET" in str(exc)
    else:
        raise AssertionError("webhook mode must require WEBHOOK_SECRET")


def test_settings_accepts_valid_webhook_secret(monkeypatch):
    monkeypatch.setenv("TELEGRAM_BOT_TOKEN", "token")
    monkeypatch.setenv("ADMIN_USER_IDS", "123")
    monkeypatch.setenv("RENDER_EXTERNAL_URL", "https://bot.example.com")
    monkeypatch.setenv("WEBHOOK_SECRET", "valid_secret-123")

    settings = Settings.from_env()

    assert settings.webhook_secret == "valid_secret-123"


def test_settings_rejects_invalid_webhook_secret_characters(monkeypatch):
    from app.config import SettingsError

    monkeypatch.setenv("TELEGRAM_BOT_TOKEN", "token")
    monkeypatch.setenv("ADMIN_USER_IDS", "123")
    monkeypatch.setenv("RENDER_EXTERNAL_URL", "https://bot.example.com")
    monkeypatch.setenv("WEBHOOK_SECRET", "invalid secret")

    try:
        Settings.from_env()
    except SettingsError as exc:
        assert "WEBHOOK_SECRET" in str(exc)
    else:
        raise AssertionError("invalid WEBHOOK_SECRET must be rejected")

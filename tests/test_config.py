from app.config import Settings


def test_settings_have_deepseek_defaults():
    settings = Settings(
        DEEPSEEK_API_KEY="test-key",
        DEEPSEEK_BASE_URL="https://api.deepseek.com",
    )

    assert settings.DEEPSEEK_MODEL == "deepseek-chat"
    assert str(settings.DATABASE_URL).startswith("sqlite")

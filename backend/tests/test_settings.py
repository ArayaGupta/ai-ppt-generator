from app.core.config import Settings


def test_gemini_model_is_configurable() -> None:
    settings = Settings(database_url="sqlite+aiosqlite://", database_url_sync="sqlite://", jwt_secret_key="a" * 32, gemini_model="gemini-future-model")
    assert settings.gemini_model == "gemini-future-model"


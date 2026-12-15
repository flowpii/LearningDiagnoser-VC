# tests/test_config.py
from backend.config import Settings, get_settings


def test_settings_reads_env_local():
    s = get_settings()
    assert s.db_port == 5433
    assert s.db_name == "learningdiagnoser"
    assert s.milvus_port == 19531
    assert s.deepseek_model_chat == "deepseek-chat"


def test_settings_singleton():
    assert get_settings() is get_settings()


def test_database_url_format():
    s = Settings(
        db_host="h",
        db_port=5433,
        db_name="d",
        db_user="u",
        db_password="p",
        deepseek_api_key="sk-test",
        jwt_secret_key="k",
    )
    assert s.database_url == "postgresql+asyncpg://u:p@h:5433/d"

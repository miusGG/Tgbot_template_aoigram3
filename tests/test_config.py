import json

import pytest

from tests.conftest import TEST_TOKEN
from tgbot import config as config_module


@pytest.fixture
def config_path(tmp_path, monkeypatch):
    monkeypatch.setattr(config_module, "BASE_DIR", tmp_path)
    path = tmp_path / "cfg.json"
    path.write_text(json.dumps({"main": {"BOT_TOKEN": TEST_TOKEN, "ADMINS": [42]}}))
    return path


def test_original_json_format_starts_only_bot(config_path):
    config = config_module.load_config()
    assert config.tg_bot.token == TEST_TOKEN
    assert config.tg_bot.admins_ids == [42]
    assert config.web_on is False


def test_only_json_is_used(config_path, monkeypatch):
    monkeypatch.setenv("BOT_TOKEN", "invalid-environment-token")
    monkeypatch.setenv("ADMINS", "99")
    (config_path.parent / ".env").write_text("BOT_TOKEN=invalid-dotenv-token")
    config = config_module.load_config()
    assert config.tg_bot.token == TEST_TOKEN
    assert config.tg_bot.admins_ids == [42]


def test_web_settings(config_path):
    data = json.loads(config_path.read_text())
    data.update(
        WebOn=True,
        webapp={
            "HOST": "0.0.0.0",
            "PORT": 8080,
            "URL": "https://example.com",
            "CORS_ORIGINS": ["http://localhost:3000"],
        },
    )
    config_path.write_text(json.dumps(data))
    config = config_module.load_config()
    assert config.web_on is True
    assert config.webapp.host == "0.0.0.0"
    assert config.webapp.port == 8080
    assert config.webapp.url == "https://example.com"
    assert config.webapp.cors_origins == ["http://localhost:3000"]


def test_disabled_web_does_not_require_web_settings(config_path):
    data = json.loads(config_path.read_text())
    data.update(WebOn=False, webapp={"PORT": "unused", "URL": "unused"})
    config_path.write_text(json.dumps(data))
    assert config_module.load_config().web_on is False


def test_token_is_required_for_bot(config_path):
    config_path.write_text('{"main": {"BOT_TOKEN": ""}}')
    with pytest.raises(ValueError, match="BOT_TOKEN"):
        config_module.load_config()


@pytest.mark.parametrize("value", ["true", 1, None])
def test_web_on_requires_json_boolean(config_path, value):
    data = json.loads(config_path.read_text())
    data["WebOn"] = value
    config_path.write_text(json.dumps(data))
    with pytest.raises(ValueError, match="WebOn"):
        config_module.load_config()


@pytest.mark.parametrize(
    ("key", "value"),
    [
        ("HOST", ""),
        ("PORT", 0),
        ("PORT", 65536),
        ("PORT", True),
        ("URL", "http://example.com"),
        ("CORS_ORIGINS", ["https://example.com/path"]),
        ("CORS_ORIGINS", "*"),
    ],
)
def test_invalid_web_settings(config_path, key, value):
    data = json.loads(config_path.read_text())
    data.update(WebOn=True, webapp={key: value})
    config_path.write_text(json.dumps(data))
    with pytest.raises(ValueError, match=key):
        config_module.load_config()


def test_json_syntax_errors_explained(config_path):
    config_path.write_text('{"WebOn": True}')
    with pytest.raises(ValueError, match="синтаксис JSON"):
        config_module.load_config()


def test_missing_file_explained(tmp_path):
    with pytest.raises(ValueError, match="Не найден файл"):
        config_module.load_config(tmp_path / "missing.json")

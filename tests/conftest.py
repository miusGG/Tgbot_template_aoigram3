import pytest
from fastapi.testclient import TestClient

from tgbot.config import Config, TgBot, WebApp
from webapp.main import create_app

TEST_TOKEN = "123456789:test-token-for-offline-tests"


@pytest.fixture
def config():
    return Config(
        TgBot(TEST_TOKEN, [42]),
        web_on=True,
        webapp=WebApp(
            url="https://example.com", cors_origins=["http://localhost:5173"]
        ),
    )


@pytest.fixture
def client(config):
    with TestClient(create_app(config)) as client:
        yield client

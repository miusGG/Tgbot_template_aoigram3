import json
from dataclasses import dataclass, field
from pathlib import Path
from urllib.parse import urlsplit

from aiogram.utils.token import validate_token

BASE_DIR = Path(__file__).resolve().parent.parent


@dataclass
class TgBot:
    token: str
    admins_ids: list[int]


@dataclass
class WebApp:
    host: str = "127.0.0.1"
    port: int = 8000
    url: str = ""
    cors_origins: list[str] = field(default_factory=list)


@dataclass
class Config:
    tg_bot: TgBot
    web_on: bool = False
    webapp: WebApp = field(default_factory=WebApp)


def load_config(
    path: str | Path | None = None, *, require_token: bool = True
) -> Config:
    config_path = Path(path) if path is not None else BASE_DIR / "cfg.json"
    try:
        cfg = json.loads(config_path.read_text(encoding="utf-8"))
    except FileNotFoundError as exc:
        raise ValueError(f"Не найден файл настроек: {config_path}") from exc
    except json.JSONDecodeError as exc:
        raise ValueError("Некорректный cfg.json: проверь синтаксис JSON.") from exc
    if not isinstance(cfg, dict) or not isinstance(cfg.get("main"), dict):
        raise ValueError("cfg.json должен содержать объект main.")

    main = cfg["main"]
    token = main.get("BOT_TOKEN", "")
    if not isinstance(token, str):
        raise ValueError("BOT_TOKEN должен быть строкой.")
    token = token.strip()
    if require_token and not token:
        raise ValueError("Укажи BOT_TOKEN в cfg.json перед запуском бота.")
    if token:
        validate_token(token)

    admin_ids = main.get("ADMINS", [])
    if not isinstance(admin_ids, list) or any(
        type(value) is not int for value in admin_ids
    ):
        raise ValueError("ADMINS должен быть массивом числовых Telegram ID.")

    web_on = cfg.get("WebOn", False)
    if type(web_on) is not bool:
        raise ValueError("WebOn должен быть true или false без кавычек.")
    if not web_on:
        return Config(tg_bot=TgBot(token, admin_ids))

    web = cfg.get("webapp", {})
    if not isinstance(web, dict):
        raise ValueError("webapp должен быть объектом JSON.")
    host = web.get("HOST", "127.0.0.1")
    port = web.get("PORT", 8000)
    url = web.get("URL", "")
    origins = web.get("CORS_ORIGINS", [])
    if not isinstance(host, str) or not host.strip():
        raise ValueError("webapp.HOST должен быть непустой строкой.")
    if type(port) is not int or not 1 <= port <= 65535:
        raise ValueError("webapp.PORT должен быть целым числом от 1 до 65535.")
    if not isinstance(url, str):
        raise ValueError("webapp.URL должен быть строкой.")
    url = url.strip()
    if url:
        address = urlsplit(url)
        if address.scheme != "https" or not address.hostname or address.username:
            raise ValueError("webapp.URL должен быть HTTPS-адресом фронтенда Mini App.")
    if not isinstance(origins, list) or not all(
        isinstance(item, str) for item in origins
    ):
        raise ValueError("webapp.CORS_ORIGINS должен быть массивом адресов фронтенда.")
    for origin in origins:
        address = urlsplit(origin)
        if (
            address.scheme not in {"http", "https"}
            or not address.hostname
            or address.username
            or address.path
            or address.query
            or address.fragment
        ):
            raise ValueError(
                "CORS_ORIGINS: укажи адреса без пути, например http://localhost:5173."
            )

    return Config(
        TgBot(token, admin_ids), web_on, WebApp(host.strip(), port, url, origins)
    )

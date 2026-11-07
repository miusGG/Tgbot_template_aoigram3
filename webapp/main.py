from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from tgbot.config import Config
from webapp.routes import router


def create_app(config: Config) -> FastAPI:
    app = FastAPI(title="Telegram Bot API", version="0.1.0")
    app.state.config = config
    if config.webapp.cors_origins:
        app.add_middleware(
            CORSMiddleware,
            allow_origins=config.webapp.cors_origins,
            allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
            allow_headers=["Authorization", "Content-Type"],
        )
    app.include_router(router, prefix="/api")
    return app

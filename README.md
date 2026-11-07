<div align="center">

# Telegram Bot + FastAPI

**Шаблон бота на aiogram 3 с подключаемым API для своего фронтенда.**

Один файл настроек. Одна команда запуска. Веб-часть включается по необходимости.

![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white)
![aiogram](https://img.shields.io/badge/aiogram-3-26A5E4?logo=telegram&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-API-009688?logo=fastapi&logoColor=white)

[Запуск](#быстрый-старт) · [Настройки](#настройки-cfgjson) · [Фронтенд](frontend/README.md) · [Структура](#структура-проекта)

</div>

## Что внутри

- Бот: `/start`, админский фильтр, middleware конфигурации и сервис рассылки.
- Необязательный FastAPI: проверка доступности `/api/health` и документация `/docs`.
- Папка `frontend/` для собственного HTML/JS, React, Vue или другого интерфейса.
- Команда `/app` и кнопка открытия Telegram Mini App после настройки адреса.
- Все настройки в `cfg.json`; бот и веб-сервер запускаются через `bot.py`.

API намеренно минимальный: без демонстрационного профиля, базы данных, авторизации и прикладных маршрутов. Их можно добавлять под свою задачу.

## Быстрый старт

Нужен **Python 3.11+**.

```bash
git clone https://github.com/miusGG/Tgbot_template_aoigram3.git
cd Tgbot_template_aoigram3
python -m venv .venv
```

Активируй окружение:

```bash
# Linux / macOS
source .venv/bin/activate

# Windows PowerShell
.venv\Scripts\Activate.ps1
```

Установи зависимости:

```bash
python -m pip install -r requirements.txt
```

Открой `cfg.json`, вставь токен из [@BotFather](https://t.me/BotFather) в `main.BOT_TOKEN` и запусти:

```bash
python bot.py
```

Отправь `/start` своему боту. По умолчанию `WebOn` выключен — бот работает без сайта, домена и открытого HTTP-порта.

## Настройки `cfg.json`

```json
{
  "main": {
    "BOT_TOKEN": "",
    "ADMINS": []
  },
  "WebOn": false,
  "webapp": {
    "HOST": "127.0.0.1",
    "PORT": 8000,
    "URL": "",
    "CORS_ORIGINS": [
      "http://localhost:5173",
      "http://127.0.0.1:5173"
    ]
  }
}
```

| Поле | Назначение |
| --- | --- |
| `main.BOT_TOKEN` | Токен Telegram-бота. Нужен для запуска в обоих режимах. |
| `main.ADMINS` | Массив числовых Telegram ID: например, `[123456789, 987654321]`. Можно оставить пустым. |
| `WebOn` | `false` — только бот; `true` — бот и FastAPI одновременно. |
| `webapp.HOST` | На каком сетевом интерфейсе слушает API. `127.0.0.1` — только локально; `0.0.0.0` — на всех интерфейсах. |
| `webapp.PORT` | Порт API, по умолчанию `8000`. |
| `webapp.URL` | Публичный HTTPS-адрес **фронтенда**, который откроет кнопка Mini App. Пустая строка отключает кнопку. |
| `webapp.CORS_ORIGINS` | Адреса фронтендов, которым браузер разрешает обращаться к API. Указываются схема, хост и порт, без пути и завершающего `/`. |

В JSON используются **`true` и `false` без кавычек**, с маленькой буквы. Комментарии внутри JSON недопустимы. После изменения настроек перезапусти `bot.py`.

При `WebOn: false` секция `webapp` не используется. Старый конфиг только с секцией `main` тоже запускает бота без веб-сервера.

`cfg.json` находится в Git с пустым токеном. Перед коммитом убирай реальный токен из изменений этого файла.

## Как включить API

Поставь `"WebOn": true` и запусти ту же команду:

```bash
python bot.py
```

При стандартных настройках:

| Адрес | Что доступно |
| --- | --- |
| <http://127.0.0.1:8000/api/health> | `{"status":"ok"}` — веб-сервер отвечает |
| <http://127.0.0.1:8000/docs> | Swagger UI для просмотра и проверки маршрутов |
| <http://127.0.0.1:8000/openapi.json> | Машиночитаемое описание API |

Страницы сайта на `/` нет: фронтенд разрабатывается и размещается отдельно. Проверка `/api/health` подтверждает работу API, а не соединение с Telegram.

Бот и API работают в одном процессе, в общем цикле `asyncio`. Остановка polling завершает веб-сервер; ошибка запуска веб-сервера останавливает polling. Для обычной остановки используй `Ctrl+C`; на сервере поддерживается `SIGTERM`.

## Как подключить фронтенд и Mini App

1. Включи `WebOn` и запусти `bot.py`.
2. Создай интерфейс в `frontend/` и запусти его своим dev-сервером.
3. Направляй запросы интерфейса на API и добавь origin фронтенда в `CORS_ORIGINS`.
4. Для запуска внутри Telegram размести фронтенд и API за HTTPS. Укажи адрес фронтенда в `webapp.URL`.
5. Перезапусти бота и отправь `/app` в личном чате.

Пошаговая инструкция, пример `fetch` и варианты размещения: **[frontend/README.md](frontend/README.md)**.

### Что такое URL и initData

**URL** — адрес ресурса. Например, `https://app.example.com` может открывать интерфейс, а `https://api.example.com/api/health` — возвращать данные API. Поле `webapp.URL` используется только для кнопки в Telegram: оно не размещает сайт и не настраивает домен.

**`initData`** — строка с данными пользователя и подписью, которую Telegram передаёт открытому Mini App. Это не настройка, которую нужно вписывать в `cfg.json`. Если позже добавишь личные данные или действия от имени пользователя, фронтенд будет передавать `initData` серверу, а сервер — проверять подпись и срок действия. В текущем минимальном API такой авторизации нет.

**`init_data_ttl`** из прежнего варианта означал допустимый возраст этих данных в секундах. В текущем шаблоне это поле удалено вместе с демонстрационной авторизацией.

## Структура проекта

```text
.
├── bot.py                  # Единая точка запуска
├── cfg.json                # Все настройки
├── texts.py                # Тексты сообщений
├── tgbot/
│   ├── config.py           # Чтение и проверка JSON
│   ├── handlers/           # /start, /app, админские команды
│   ├── filters/            # Проверка администратора
│   ├── keyboards/          # Кнопка Mini App и другие клавиатуры
│   ├── middlewares/        # Передача Config обработчикам
│   └── services/           # Рассылка и общая бизнес-логика
├── webapp/
│   ├── main.py             # Создание FastAPI и настройка CORS
│   ├── routes.py           # Маршруты API
│   └── server.py           # Совместный запуск и остановка API и бота
├── frontend/
│   └── README.md           # Инструкция подключения своего фронтенда
├── tests/                  # Проверки конфигурации, запуска и API
├── requirements.txt        # Зависимости приложения
├── requirements-dev.txt    # Зависимости для разработки
└── pyproject.toml          # Настройки pytest и Ruff
```

## Разработка

**Команды бота:** создай `Router` в `tgbot/handlers/` и добавь его в `routers_list` в `tgbot/handlers/__init__.py`. Обработчики получают `config: Config` через middleware.

**API:** добавляй маршруты к `router` в `webapp/routes.py`. Префикс `/api` задаётся в `webapp/main.py`. Когда API вырастет, вынеси группы маршрутов в отдельные `APIRouter`.

**Общая логика:** размещай операции в `tgbot/services/` и вызывай их из обработчиков бота и API. Для постоянного хранения подключи базу данных. Сейчас FSM бота использует `MemoryStorage` и очищается при перезапуске.

**Проверки:**

```bash
python -m pip install -r requirements-dev.txt
python -m pytest -q
python -m ruff check .
python -m ruff format --check .
```

Тесты не обращаются к Telegram и не требуют настоящего токена. Для разработки после изменения Python-кода перезапускай `bot.py`.

**Git:** из Markdown-файлов включаются корневой `README.md` и документация в `frontend/`. Остальные Markdown, включая локальный отчёт об изменениях, игнорируются.

## Размещение на сервере

Для режима «только бот» достаточно процесса `python bot.py` с исходящим доступом к Telegram. Для веб-режима поставь перед FastAPI reverse proxy с HTTPS и подключи свой фронтенд. При размещении фронтенда отдельно API тоже должен иметь доступный HTTPS-адрес: браузер не отправит запрос с HTTPS-страницы на HTTP API.

Запускай **один экземпляр `bot.py` на токен**: каждый экземпляр запускает polling. Не используй несколько Uvicorn workers для этой точки входа. Если у бота раньше был webhook, отключи его перед переходом на polling.

## Документация

- [aiogram](https://docs.aiogram.dev/en/latest/)
- [FastAPI](https://fastapi.tiangolo.com/)
- [CORS в FastAPI](https://fastapi.tiangolo.com/tutorial/cors/)
- [Telegram Mini Apps](https://core.telegram.org/bots/webapps)

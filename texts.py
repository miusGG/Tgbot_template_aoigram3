from html import escape


def hello_text(name: str) -> str:
    return f"Привет, {escape(name)}!"

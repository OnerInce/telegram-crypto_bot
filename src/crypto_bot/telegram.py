from . import config
from .http_client import HttpError, post_json


class TelegramError(Exception):
    """Sending failed. The message never contains the request URL, which holds the token."""


def send_message(text: str, chat_id: int) -> None:
    """Send an HTML message with the Bot API. The token is only in the URL path."""
    url = f"https://api.telegram.org/bot{config.bot_token()}/sendMessage"
    try:
        post_json(url, {"chat_id": chat_id, "text": text, "parse_mode": "HTML"})
    except HttpError as e:
        raise TelegramError(f"sendMessage failed: {e}") from None

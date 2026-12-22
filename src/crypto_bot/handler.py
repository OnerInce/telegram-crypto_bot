import hmac
import json
import logging
import os
from typing import Any

from .config import webhook_secret
from .message import create_message
from .telegram import send_message

# Lambda's root logger already has a handler. Only the level needs to be set.
logging.getLogger().setLevel(os.environ.get("LOG_LEVEL", "INFO").upper())
logger = logging.getLogger(__name__)

SECRET_HEADER = "x-telegram-bot-api-secret-token"  # noqa: S105 (a header name, not a secret)
HELP_TEXT = "Simply just type a coin name e.g. btc, eth, dot. Bot is case-insensitive"
START_TEXT = "Hi! Welcome to Bot. You can use /help"


def validate_webhook_secret(event: dict[str, Any]) -> bool:
    """True only if the request carries the configured webhook secret. No secret configured: reject all."""
    expected = webhook_secret()
    if not expected:
        logger.error("No webhook secret configured, rejecting the request")
        return False

    headers = {k.lower(): v for k, v in (event.get("headers") or {}).items()}
    received = headers.get(SECRET_HEADER) or ""
    return hmac.compare_digest(received.encode(), expected.encode())


def lambda_handler(event: dict[str, Any], context: object) -> dict[str, Any]:
    if not validate_webhook_secret(event):
        logger.warning("Rejected a request with a missing or wrong webhook secret")
        return {"statusCode": 401, "body": json.dumps({"error": "Unauthorized"})}

    try:
        message = json.loads(event.get("body") or "{}").get("message") or {}
        chat_id = (message.get("chat") or {}).get("id")
        text = message.get("text")

        # Other update types (edited messages, stickers, joins) need no answer.
        # Telegram retries non-2xx answers, so acknowledge them.
        if chat_id is None or not isinstance(text, str):
            return {"statusCode": 200}

        if text == "/start":
            send_message(START_TEXT, chat_id)
        elif text == "/help":
            send_message(HELP_TEXT, chat_id)
        else:
            sender = message.get("from") or {}
            reply = create_message(text, sender.get("language_code") or "en", sender.get("first_name") or "")
            send_message(reply, chat_id)
            logger.info("Answered a price request")
        return {"statusCode": 200}

    except Exception:
        logger.exception("Error while processing the update")
        return {"statusCode": 500, "body": json.dumps({"error": "Internal server error"})}

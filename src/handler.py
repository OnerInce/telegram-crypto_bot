import hmac
import json
import logging

from config import webhook_secret
from utils import create_message, send_message

logger = logging.getLogger(__name__)

SECRET_HEADER = "x-telegram-bot-api-secret-token"


def validate_webhook_secret(event):
    """
    Return True only if the request carries the configured webhook secret.
    Without a configured secret, every request is rejected.
    """
    expected = webhook_secret()
    if not expected:
        logger.error("No webhook secret configured, rejecting the request")
        return False

    headers = {k.lower(): v for k, v in (event.get("headers") or {}).items()}
    received = headers.get(SECRET_HEADER) or ""

    return hmac.compare_digest(received.encode(), expected.encode())


def lambda_handler(event, context):
    if not validate_webhook_secret(event):
        logger.warning("Rejected a request with a missing or wrong webhook secret")
        return {"statusCode": 401, "body": json.dumps({"error": "Unauthorized"})}

    try:
        update = json.loads(event.get("body") or "{}")
        message = update.get("message") or {}
        chat_id = (message.get("chat") or {}).get("id")
        user_text = message.get("text")

        # Other update types (edited messages, stickers, joins) need no answer.
        # Telegram retries non-2xx answers, so acknowledge them.
        if chat_id is None or not isinstance(user_text, str):
            return {"statusCode": 200}

        if user_text == "/start":
            send_message("Hi! Welcome to Bot. You can use /help", chat_id)
            return {"statusCode": 200}

        if user_text == "/help":
            send_message("Simply just type a coin name e.g. btc, eth, dot. Bot is case-insensitive", chat_id)
            return {"statusCode": 200}

        name = message.get("from", {}).get("first_name") or ""
        language = message.get("from", {}).get("language_code") or "en"

        send_message(create_message(user_text, language, name), chat_id)
        logger.info("Answered a price request")
        return {"statusCode": 200}

    except Exception:
        logger.exception("Error while processing the update")
        return {"statusCode": 500, "body": json.dumps({"error": "Internal server error"})}

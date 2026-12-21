import json
import os
from unittest.mock import patch

from src.handler import lambda_handler, validate_webhook_secret

SECRET = "test-secret-token"


def env(**values):
    return patch.dict(os.environ, values, clear=True)


def test_rejects_when_no_secret_is_configured():
    with env():
        assert validate_webhook_secret({"headers": {"x-telegram-bot-api-secret-token": "anything"}}) is False


def test_accepts_the_right_secret():
    with env(TELEGRAM_WEBHOOK_SECRET=SECRET):
        assert validate_webhook_secret({"headers": {"x-telegram-bot-api-secret-token": SECRET}}) is True


def test_header_name_is_case_insensitive():
    with env(TELEGRAM_WEBHOOK_SECRET=SECRET):
        assert validate_webhook_secret({"headers": {"X-Telegram-Bot-Api-Secret-Token": SECRET}}) is True


def test_rejects_a_wrong_secret():
    with env(TELEGRAM_WEBHOOK_SECRET=SECRET):
        assert validate_webhook_secret({"headers": {"x-telegram-bot-api-secret-token": "wrong"}}) is False


def test_rejects_a_missing_header():
    with env(TELEGRAM_WEBHOOK_SECRET=SECRET):
        assert validate_webhook_secret({"headers": {}}) is False
        assert validate_webhook_secret({}) is False


def test_handler_returns_401_for_a_wrong_secret():
    with env(TELEGRAM_WEBHOOK_SECRET=SECRET):
        event = {
            "headers": {"x-telegram-bot-api-secret-token": "wrong"},
            "body": json.dumps({"message": {"chat": {"id": 1}, "text": "btc"}}),
        }
        response = lambda_handler(event, {})
    assert response["statusCode"] == 401


def test_handler_acknowledges_updates_without_text():
    with env(TELEGRAM_WEBHOOK_SECRET=SECRET), patch("src.handler.send_message") as send:
        event = {
            "headers": {"x-telegram-bot-api-secret-token": SECRET},
            "body": json.dumps({"message": {"chat": {"id": 1}, "sticker": {}}}),
        }
        response = lambda_handler(event, {})
    assert response["statusCode"] == 200
    send.assert_not_called()


def test_handler_answers_help():
    with env(TELEGRAM_WEBHOOK_SECRET=SECRET), patch("src.handler.send_message") as send:
        event = {
            "headers": {"x-telegram-bot-api-secret-token": SECRET},
            "body": json.dumps({"message": {"chat": {"id": 1}, "text": "/help"}}),
        }
        response = lambda_handler(event, {})
    assert response["statusCode"] == 200
    send.assert_called_once()

import json
from unittest.mock import patch

import pytest

from crypto_bot.exchanges import Quote
from crypto_bot.handler import lambda_handler

QUOTES = [Quote("Paribu", "TRY", "100.5", 1.2), Quote("BTCTürk", "USDT", "3.1", -0.5)]


def call(event):
    with (
        patch("crypto_bot.handler.send_message") as send,
        patch("crypto_bot.message.fetch_quotes", return_value=(QUOTES, "Bitcoin")),
    ):
        return lambda_handler(event, None), send


def test_sample_event_gets_a_price_answer(secrets, event):
    response, send = call(event)
    assert response == {"statusCode": 200}
    text, chat_id = send.call_args.args
    assert chat_id == 123456789
    assert "BTC (Bitcoin)" in text
    assert "<code>Paribu</code>" in text


@pytest.mark.parametrize("header", [None, "wrong", ""])
def test_wrong_or_missing_secret_is_rejected(secrets, event, header):
    event["headers"].pop("x-telegram-bot-api-secret-token")
    if header is not None:
        event["headers"]["X-Telegram-Bot-Api-Secret-Token"] = header
    response, send = call(event)
    assert response["statusCode"] == 401
    send.assert_not_called()


def test_no_configured_secret_rejects_everything(monkeypatch, event):
    monkeypatch.delenv("TELEGRAM_WEBHOOK_SECRET", raising=False)
    monkeypatch.delenv("WEBHOOK_SECRET_PARAM", raising=False)
    response, _ = call(event)
    assert response["statusCode"] == 401


def test_header_name_is_case_insensitive(secrets, event):
    event["headers"] = {"X-Telegram-Bot-Api-Secret-Token": event["headers"]["x-telegram-bot-api-secret-token"]}
    response, _ = call(event)
    assert response["statusCode"] == 200


@pytest.mark.parametrize("command", ["/start", "/help"])
def test_commands(secrets, event, command):
    body = json.loads(event["body"])
    body["message"]["text"] = command
    event["body"] = json.dumps(body)
    response, send = call(event)
    assert response["statusCode"] == 200
    send.assert_called_once()


def test_updates_without_text_are_acknowledged(secrets, event):
    body = json.loads(event["body"])
    del body["message"]["text"]
    event["body"] = json.dumps(body)
    response, send = call(event)
    assert response["statusCode"] == 200
    send.assert_not_called()


def test_errors_return_500(secrets, event):
    with patch("crypto_bot.handler.create_message", side_effect=RuntimeError("boom")):
        response, _ = call(event)
    assert response["statusCode"] == 500

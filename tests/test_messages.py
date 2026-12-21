import os
from datetime import datetime
from unittest.mock import MagicMock, patch

import pytest
import requests

from src import config
from src.style_message import style_message
from src.utils import TelegramError, create_message, send_message

TOKEN = "123456:TEST-TOKEN"


def test_user_text_is_escaped():
    message = style_message(
        lang_code="en",
        coin_sym="BTC",
        coin_name="<b>Bit</b>",
        fetch_time=datetime(2026, 1, 1),
        all_prices=["Paribu", "USDT", "1", 1.0],
        user='<a href="x">me</a>',
    )
    assert "<a href" not in message
    assert "&lt;a href=&quot;x&quot;&gt;me&lt;/a&gt;" in message
    assert "&lt;b&gt;Bit&lt;/b&gt;" in message


@pytest.mark.parametrize("text", ["", "a" * 16, "btc&chat_id=1", "<b>", "btc eth", "../x"])
def test_invalid_symbols_do_not_reach_the_exchanges(text):
    with patch("src.utils.get_coin_price") as fetch:
        reply = create_message(text, "en", "user")
    fetch.assert_not_called()
    assert reply == "You have entered an invalid symbol"


def test_send_message_posts_json():
    response = MagicMock(ok=True)
    with patch.dict(os.environ, {"BOT_TOKEN": TOKEN}, clear=True), patch(
        "requests.post", return_value=response
    ) as post:
        send_message("a & b <c>", 42)
    url = post.call_args.args[0]
    assert url == f"https://api.telegram.org/bot{TOKEN}/sendMessage"
    assert post.call_args.kwargs["json"] == {"chat_id": 42, "text": "a & b <c>", "parse_mode": "HTML"}
    assert post.call_args.kwargs["timeout"] > 0


def test_send_message_errors_do_not_contain_the_token():
    failing = MagicMock(ok=False, status_code=400)
    with patch.dict(os.environ, {"BOT_TOKEN": TOKEN}, clear=True), patch("requests.post", return_value=failing):
        with pytest.raises(TelegramError) as error:
            send_message("x", 1)
    assert TOKEN not in str(error.value)

    with patch.dict(os.environ, {"BOT_TOKEN": TOKEN}, clear=True), patch(
        "requests.post", side_effect=requests.exceptions.ConnectionError(f"https://api.telegram.org/bot{TOKEN}/x")
    ):
        with pytest.raises(TelegramError) as error:
            send_message("x", 1)
    assert TOKEN not in str(error.value)
    assert error.value.__cause__ is None


def test_secrets_come_from_ssm_parameter_names():
    config._ssm_value.cache_clear()
    client = MagicMock()
    client.get_parameter.return_value = {"Parameter": {"Value": "from-ssm"}}
    with patch.dict(os.environ, {"BOT_TOKEN_PARAM": "/bot/token"}, clear=True), patch(
        "boto3.client", return_value=client
    ):
        assert config.bot_token() == "from-ssm"
        assert config.bot_token() == "from-ssm"
    client.get_parameter.assert_called_once_with(Name="/bot/token", WithDecryption=True)
    config._ssm_value.cache_clear()


def test_missing_secret_is_empty():
    with patch.dict(os.environ, {}, clear=True):
        assert config.webhook_secret() == ""

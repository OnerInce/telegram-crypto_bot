import io
from email.message import Message
from unittest.mock import patch
from urllib.error import HTTPError, URLError

import pytest

from crypto_bot.http_client import HttpError, get_json
from crypto_bot.telegram import TelegramError, send_message

TOKEN = "123456:TEST-TOKEN"
URL = f"https://api.telegram.org/bot{TOKEN}/sendMessage"


def test_only_https():
    with pytest.raises(ValueError):
        get_json("http://example.com")


def test_send_message_posts_json(secrets):
    with patch("crypto_bot.telegram.post_json") as post:
        send_message("a & b <c>", 42)
    post.assert_called_once_with(URL, {"chat_id": 42, "text": "a & b <c>", "parse_mode": "HTML"})


@pytest.mark.parametrize(
    "error",
    [HTTPError(URL, 401, "Unauthorized", Message(), io.BytesIO()), URLError(f"cannot reach {URL}"), TimeoutError(URL)],
)
def test_errors_never_contain_the_token(secrets, error):
    with patch("crypto_bot.http_client.urlopen", side_effect=error), pytest.raises(TelegramError) as raised:
        send_message("x", 1)
    assert TOKEN not in str(raised.value)
    assert raised.value.__cause__ is None
    assert raised.value.__context__ is None or TOKEN not in str(raised.value.__context__)


def test_http_errors_keep_the_status_code():
    error = HTTPError("https://example.com", 503, "x", Message(), io.BytesIO())
    with patch("crypto_bot.http_client.urlopen", side_effect=error), pytest.raises(HttpError, match="HTTP 503"):
        get_json("https://example.com")

from datetime import datetime
from unittest.mock import patch

import pytest

from crypto_bot.exchanges import Quote
from crypto_bot.message import create_message, format_price, style_message

TIME = datetime(2022, 11, 16, 12, 30, 0)


def test_message_format():
    text = style_message("en", "BTC", "Bitcoin", TIME, [Quote("Paribu", "USDT", "50000", 3.1)], "Oner")
    assert text == (
        "11/16/2022, <b>12:30:00 GMT</b>\n"
        "Hello <i>Oner</i>\n"
        "BTC (Bitcoin) Price: \n"
        "<code>Paribu</code>   > <b>50000.0</b> <i>USDT</i>      %3.1\n"
    )


def test_turkish_and_negative_change():
    text = style_message("tr", "BTC", "Bitcoin", TIME, [Quote("BTCTürk", "TRY", 100, -2.5)], "Öner")
    assert "Merhaba" in text
    assert " Fiyat: " in text
    assert "<code>BTCTürk</code> > <b>100.0</b> <i>TRY</i>     -%2.5" in text


def test_outside_values_are_escaped():
    text = style_message("en", "BTC", "<b>Bit</b>", TIME, [Quote("Paribu", "<i>", "1", 0.0)], '<a href="x">me</a>')
    assert "<a href" not in text
    assert "&lt;a href=&quot;x&quot;&gt;me&lt;/a&gt;" in text
    assert "&lt;b&gt;Bit&lt;/b&gt;" in text
    assert "<i>&lt;i&gt;</i>" in text


@pytest.mark.parametrize(
    ("price", "expected"),
    [("2500000", "2500000.0"), ("123.456", "123.0"), (0.5432, "0.543"), ("1.234e-05", "0.0000123")],
)
def test_format_price(price, expected):
    assert format_price(price) == expected


@pytest.mark.parametrize("text", ["", "a" * 16, "btc&chat_id=1", "<b>", "btc eth", "../x"])
def test_invalid_symbols_do_not_reach_the_exchanges(text):
    with patch("crypto_bot.message.fetch_quotes") as fetch:
        assert create_message(text, "en", "user") == "You have entered an invalid symbol"
    fetch.assert_not_called()


def test_unknown_coin():
    with patch("crypto_bot.message.fetch_quotes", return_value=([], None)):
        assert create_message("NOPE", "tr", "user") == "Gecersiz kisaltma girdiniz"

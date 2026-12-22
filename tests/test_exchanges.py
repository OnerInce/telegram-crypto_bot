from unittest.mock import patch

from crypto_bot import exchanges
from crypto_bot.exchanges import Quote, fetch_quotes
from crypto_bot.http_client import HttpError

RESPONSES = {
    exchanges.PARIBU_TICKER: {
        "payload": {
            "btc_tl": {"last": "2500000", "percentage": "1.5"},
            "btc_usdt": {"last": "60000", "percentage": "-0.2"},
            "eth_tl": {"last": "100000", "percentage": "0.1"},
        }
    },
    exchanges.PARIBU_CONFIG: {"payload": {"currencies": {"btc": {"name": "Bitcoin"}}}},
    exchanges.BTCTURK_TICKER: {
        "data": [
            {"numeratorSymbol": "BTC", "denominatorSymbol": "TRY", "last": 2499000, "dailyPercent": 1.4},
            {"numeratorSymbol": "ETH", "denominatorSymbol": "TRY", "last": 99000, "dailyPercent": 0.2},
        ]
    },
    exchanges.BTCTURK_INFO: {"data": {"currencies": [{"symbol": "BTC", "name": "Bitcoin (BTCTurk)"}]}},
}


def fake_get_json(url):
    return RESPONSES[url]


def test_quotes_from_both_exchanges():
    with patch("crypto_bot.exchanges.get_json", side_effect=fake_get_json):
        quotes, name = fetch_quotes("BTC")
    assert name == "Bitcoin"
    assert quotes == [
        Quote("Paribu", "TRY", "2500000", 1.5),
        Quote("Paribu", "USDT", "60000", -0.2),
        Quote("BTCTürk", "TRY", 2499000, 1.4),
    ]


def test_btcturk_name_is_used_when_paribu_has_none():
    with patch("crypto_bot.exchanges.get_json", side_effect=fake_get_json):
        _, name = fetch_quotes("ETH")
    assert name is None  # neither exchange lists ETH's name in the sample data

    responses = RESPONSES | {exchanges.PARIBU_CONFIG: {"payload": {"currencies": {}}}}
    with patch("crypto_bot.exchanges.get_json", side_effect=responses.__getitem__):
        _, name = fetch_quotes("BTC")
    assert name == "Bitcoin (BTCTurk)"


def test_one_exchange_down_still_gives_the_other():
    def paribu_down(url):
        if "paribu" in url:
            raise HttpError("HTTP 503")
        return RESPONSES[url]

    with patch("crypto_bot.exchanges.get_json", side_effect=paribu_down):
        quotes, name = fetch_quotes("BTC")
    assert [q.exchange for q in quotes] == ["BTCTürk"]
    assert name == "Bitcoin (BTCTurk)"

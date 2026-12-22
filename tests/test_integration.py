import pytest

from crypto_bot.exchanges import fetch_quotes

pytestmark = pytest.mark.integration


def test_real_exchanges_return_bitcoin():
    quotes, name = fetch_quotes("BTC")
    assert {q.exchange for q in quotes} == {"Paribu", "BTCTürk"}
    assert name

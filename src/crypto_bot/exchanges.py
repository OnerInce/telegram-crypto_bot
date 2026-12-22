"""Prices and coin names from Paribu and BTCTurk."""

import logging
from dataclasses import dataclass

from .http_client import HttpError, get_json

logger = logging.getLogger(__name__)

PARIBU_TICKER = "https://web.paribu.com/initials/ticker/extended"
PARIBU_CONFIG = "https://web.paribu.com/initials/config"
BTCTURK_TICKER = "https://api.btcturk.com/api/v2/ticker"
BTCTURK_INFO = "https://api.btcturk.com/api/v2/server/exchangeinfo"

# Errors that mean "this exchange gave no usable answer".
FETCH_ERRORS = (HttpError, KeyError, TypeError, ValueError)


@dataclass(frozen=True)
class Quote:
    exchange: str
    counter: str
    price: str | float
    change: float


def paribu(symbol: str) -> tuple[list[Quote], str | None]:
    data = get_json(PARIBU_TICKER)["payload"]
    quotes = []
    for pair, value in data.items():
        base, counter = pair.split("_", 1)
        if base == symbol.lower():
            counter = "TRY" if counter.upper() == "TL" else counter.upper()
            quotes.append(Quote("Paribu", counter, value["last"], float(value["percentage"])))
    return quotes, paribu_name(symbol)


def paribu_name(symbol: str) -> str | None:
    try:
        coin = get_json(PARIBU_CONFIG)["payload"]["currencies"].get(symbol.lower())
        return coin["name"] if coin else None
    except FETCH_ERRORS as e:
        logger.warning("No coin name from Paribu for %s: %s", symbol, e)
        return None


def btcturk(symbol: str, want_name: bool) -> tuple[list[Quote], str | None]:
    quotes = [
        Quote("BTCTürk", item["denominatorSymbol"], item["last"], item["dailyPercent"])
        for item in get_json(BTCTURK_TICKER)["data"]
        if item["numeratorSymbol"] == symbol
    ]
    return quotes, btcturk_name(symbol) if want_name else None


def btcturk_name(symbol: str) -> str | None:
    try:
        coins = get_json(BTCTURK_INFO)["data"]["currencies"]
    except FETCH_ERRORS as e:
        logger.warning("No coin name from BTCTurk for %s: %s", symbol, e)
        return None
    return next((coin["name"] for coin in coins if coin["symbol"] == symbol), None)


def fetch_quotes(symbol: str) -> tuple[list[Quote], str | None]:
    """All quotes for an upper-case symbol, and the coin's name if an exchange knows it."""
    quotes: list[Quote] = []
    name = None

    try:
        found, name = paribu(symbol)
        quotes += found
    except FETCH_ERRORS as e:
        logger.warning("No prices from Paribu for %s: %s", symbol, e)

    try:
        found, btcturk_coin = btcturk(symbol, want_name=name is None)
        quotes += found
        name = name or btcturk_coin
    except FETCH_ERRORS as e:
        logger.warning("No prices from BTCTurk for %s: %s", symbol, e)

    logger.info("Fetched %d pairs for %s", len(quotes), symbol)
    return quotes, name

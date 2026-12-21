import datetime
import decimal
import logging
import re
from json.decoder import JSONDecodeError

import requests

from config import bot_token
from get_data import get_coin_price
from http_client import HTTP_TIMEOUT
from settings import API_URLS
from style_message import style_message
from translate import translate

logger = logging.getLogger(__name__)

# Coin symbols are short and alphanumeric. Anything else gets the "invalid symbol" answer
# without a call to the exchanges.
COIN_SYMBOL = re.compile(r"^[A-Za-z0-9]{1,15}$")


class TelegramError(Exception):
    """Sending failed. The message never contains the request URL, which holds the token."""


def send_message(text, chat_id):
    """Send an HTML message with the Bot API. The token is only in the URL path."""
    try:
        response = requests.post(
            f"https://api.telegram.org/bot{bot_token()}/sendMessage",
            json={"chat_id": chat_id, "text": text, "parse_mode": "HTML"},
            timeout=HTTP_TIMEOUT,
        )
    except requests.exceptions.RequestException as e:
        raise TelegramError(f"sendMessage failed: {type(e).__name__}") from None

    if not response.ok:
        raise TelegramError(f"sendMessage failed: HTTP {response.status_code}")


def create_message(coin_input, lang, user_name):
    coin_input = coin_input.strip()
    if not COIN_SYMBOL.match(coin_input):
        return translate("You have entered an invalid symbol", lang)

    coin_symbol = coin_input.upper()

    all_parse_results = []
    total_fetched_pair = 0
    name_of_coin = None
    is_coin_name_required = True

    for url in API_URLS:
        try:
            parse_result, coin_name_from_exchange = get_coin_price(url, coin_symbol, is_coin_name_required)
            logger.debug(f"Successfully fetched data from {url} for {coin_symbol}")
        except (
            requests.exceptions.RequestException,
            KeyError,
            JSONDecodeError,
        ) as e:
            logger.warning(f"Failed to fetch data from {url} for {coin_symbol}: {str(e)}")
            continue

        # get name of the coin
        if name_of_coin is None and coin_name_from_exchange is not None:
            name_of_coin = coin_name_from_exchange
            is_coin_name_required = False

        all_parse_results.append(parse_result)
        total_fetched_pair += len(parse_result)

    logger.info(f"Total fetched pairs for {coin_symbol}: {total_fetched_pair}")

    if total_fetched_pair < 1:
        logger.warning(f"No price data found for coin: {coin_symbol}")
        return translate("You have entered an invalid symbol", lang)

    prices = []
    now = datetime.datetime.now()

    for exchange_result in all_parse_results:  # get each exchange's and pair's data
        for r in exchange_result:
            exchange_name = r["exchange"]
            counter = r["counter"]
            price = r["price"]
            change = r["change"]

            decimal.getcontext().prec = 3
            price_fixed_float = str(decimal.getcontext().create_decimal(price))

            if "e" not in str(price):  # if not scientific notation
                price_fixed_float = str(float(price_fixed_float))

            price = price_fixed_float
            prices.extend((exchange_name, counter, price, change))

    logger.info(f"Successfully created message for {coin_symbol} with {len(prices)//4} price entries")
    return style_message(lang, coin_symbol, name_of_coin, now, prices, user_name)

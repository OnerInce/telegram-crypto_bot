import datetime
import decimal
import re
from html import escape

from .exchanges import Quote, fetch_quotes
from .translate import translate

# Coin symbols are short and alphanumeric. Anything else gets the "invalid symbol"
# answer without a call to the exchanges.
COIN_SYMBOL = re.compile(r"^[A-Za-z0-9]{1,15}$")


def create_message(text: str, lang: str, user: str) -> str:
    text = text.strip()
    if not COIN_SYMBOL.match(text):
        return translate("You have entered an invalid symbol", lang)

    symbol = text.upper()
    quotes, name = fetch_quotes(symbol)
    if not quotes:
        return translate("You have entered an invalid symbol", lang)

    return style_message(lang, symbol, name, datetime.datetime.now(), quotes, user)


def format_price(price: str | float) -> str:
    """Three significant digits. Small prices keep the scientific notation."""
    rounded = str(decimal.Context(prec=3).create_decimal(price))
    return rounded if "e" in str(price) else str(float(rounded))


def style_message(
    lang: str, symbol: str, name: str | None, fetch_time: datetime.datetime, quotes: list[Quote], user: str
) -> str:
    # Every value is escaped: the user's name and the coin data come from outside.
    def bold(value: object) -> str:
        return f"<b>{escape(str(value))}</b>"

    def italic(value: object) -> str:
        return f"<i>{escape(str(value))}</i>"

    def code(value: object) -> str:
        return f"<code>{escape(str(value))}</code>"

    lines = [
        f"{fetch_time:%m/%d/%Y}, {bold(f'{fetch_time:%H:%M:%S} GMT')}",
        translate("Hello " + italic(user), lang),
        f"{escape(symbol)} ({escape(str(name))}){translate(' Price: ', lang)}",
    ]
    for quote in quotes:
        sign = "-" if quote.change < 0 else " "
        padding = 3 * " " if quote.exchange == "Paribu" else " "
        lines.append(
            f"{code(quote.exchange)}{padding}> {bold(format_price(quote.price))} {italic(quote.counter)}"
            f"{' ' * 5}{sign}%{abs(quote.change)}"
        )
    return "\n".join(lines) + "\n"

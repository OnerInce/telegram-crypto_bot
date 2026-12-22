"""HTTPS calls with the standard library, so the Lambda package needs no third-party code."""

import json
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

# Seconds for one call. The function times out after 10 seconds in total.
TIMEOUT = 3
HEADERS = {"User-Agent": "Mozilla/5.0"}


class HttpError(Exception):
    """A call failed. The message never contains the URL, which can hold the bot token."""


def get_json(url: str) -> Any:
    return _send(Request(url, headers=HEADERS))  # noqa: S310 (_send allows https only)


def post_json(url: str, payload: dict[str, Any]) -> Any:
    body = json.dumps(payload).encode()
    headers = HEADERS | {"Content-Type": "application/json"}
    return _send(Request(url, data=body, headers=headers, method="POST"))  # noqa: S310 (_send allows https only)


def _send(request: Request) -> Any:
    if not request.full_url.startswith("https://"):
        raise ValueError("only https URLs are allowed")
    try:
        with urlopen(request, timeout=TIMEOUT) as response:  # noqa: S310 (https only, checked above)
            return json.load(response)
    except HTTPError as e:
        raise HttpError(f"HTTP {e.code}") from None
    except (URLError, TimeoutError, json.JSONDecodeError) as e:
        raise HttpError(type(e).__name__) from None

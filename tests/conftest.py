import json
from pathlib import Path

import pytest

EVENT = Path(__file__).parent.parent / "events" / "event.json"
SECRET = "example-webhook-secret"  # the secret header value in events/event.json


@pytest.fixture
def event():
    return json.loads(EVENT.read_text())


@pytest.fixture
def secrets(monkeypatch):
    """Configure the bot as in a local run, without SSM."""
    monkeypatch.setenv("BOT_TOKEN", "123456:TEST-TOKEN")
    monkeypatch.setenv("TELEGRAM_WEBHOOK_SECRET", SECRET)
    for name in ("BOT_TOKEN_PARAM", "WEBHOOK_SECRET_PARAM"):
        monkeypatch.delenv(name, raising=False)

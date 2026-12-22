from unittest.mock import MagicMock, patch

from crypto_bot import config


def test_secrets_come_from_ssm_by_name(monkeypatch):
    for name in ("BOT_TOKEN", "TELEGRAM_WEBHOOK_SECRET"):
        monkeypatch.delenv(name, raising=False)
    monkeypatch.setenv("BOT_TOKEN_PARAM", "/bot/token")
    config._ssm_value.cache_clear()
    client = MagicMock()
    client.get_parameter.return_value = {"Parameter": {"Value": "from-ssm"}}

    with patch("boto3.client", return_value=client):
        assert config.bot_token() == "from-ssm"
        assert config.bot_token() == "from-ssm"

    client.get_parameter.assert_called_once_with(Name="/bot/token", WithDecryption=True)
    config._ssm_value.cache_clear()


def test_missing_secret_is_empty(monkeypatch):
    for name in ("TELEGRAM_WEBHOOK_SECRET", "WEBHOOK_SECRET_PARAM"):
        monkeypatch.delenv(name, raising=False)
    assert config.webhook_secret() == ""

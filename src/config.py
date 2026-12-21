"""
Secrets of the bot.

In AWS, the function gets only the names of two SSM SecureString parameters and reads
the values at runtime. The values are cached for the life of the Lambda instance.
For local runs, BOT_TOKEN and TELEGRAM_WEBHOOK_SECRET can be set directly instead.
"""

import os
from functools import lru_cache


@lru_cache(maxsize=None)
def _ssm_value(name: str) -> str:
    import boto3  # part of the Lambda runtime; imported here so tests and local runs do not need AWS

    response = boto3.client("ssm").get_parameter(Name=name, WithDecryption=True)
    return response["Parameter"]["Value"]


def _secret(value_env: str, param_env: str) -> str:
    """Return the secret, or an empty string if it is not configured."""
    direct = os.environ.get(value_env)
    if direct:
        return direct
    param = os.environ.get(param_env)
    if param:
        return _ssm_value(param)
    return ""


def bot_token() -> str:
    return _secret("BOT_TOKEN", "BOT_TOKEN_PARAM")


def webhook_secret() -> str:
    return _secret("TELEGRAM_WEBHOOK_SECRET", "WEBHOOK_SECRET_PARAM")

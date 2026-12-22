<p align="center">
  <img width=200px height=200px src="https://i.imgur.com/FxL5qM0.jpg" alt="Bot logo">
</p>

<h3 align="center">Turkish Crypto Exchange Bot</h3>

<div align="center">

![Status](https://img.shields.io/badge/status-active-success.svg)
[![License](https://img.shields.io/badge/license-MIT-blue.svg)](/LICENSE)
[![Deploy](https://github.com/OnerInce/telegram-crypto_bot/actions/workflows/deploy.yml/badge.svg)](https://github.com/OnerInce/telegram-crypto_bot/actions/workflows/deploy.yml)

</div>

---

The goal of this Telegram bot is to give the user current price of the cryptocurrencies from Turkish exchanges.
Bot currently supports 2 biggest Turkish exchanges: _Paribu and BTCTurk._  
**Prices are given as Turkish Lira (TRY), Tether (USDT) and BTC pairs (BTC)**

**Medium article:** https://onerince.medium.com/aws-lambda-for-telegram-bots-d02517e1e2f2

## 📝 Table of Contents

- [Demo / Working](#demo)
- [What's New](#new)
- [How it works](#working)
- [Usage](#usage)
- [Development](#development)
- [Acknowledgments](#acknowledgement)

## 🎥 Demo / Working <a name = "demo"></a>

<img align="center" src="/pics/demo.gif">

## :new: What's New <a name = "new"></a>

- July 2019
  - Project creation
- March 2021
  - Switched to python-telegram-bot library for more optimized performance
  - Removed small and closed exchanges
  - Added USDT and BTC pairs
  - Re-organized response message
  - Changed database structure for faster response times
- August 2021
  - Deployed to AWS Lambda
  - Getting coin names directly from exchange APIs (no external CMC dependency)
- January 2022
  - Now using AWS SAM to deploy Lambda, instead of manually uploading zip file :-)
  - Created GitHub Actions Workflows to automatic deployment and tests
- December 2026
  - Moved deployment from AWS SAM to Terraform
  - Python 3.15 runtime on arm64
  - Secrets in AWS SSM Parameter Store

## 💭 How it works <a name = "working"></a>

Telegram sends every message for the bot to a webhook. The webhook is an AWS Lambda Function URL: the function checks
the webhook secret, gets the prices from the exchanges and replies through the Telegram Bot API.

<img width=800px height=480px align="center" src="diagram.png">

## 🎈 Usage <a name = "usage"></a>

Bot is active on **@python_koin_bot** on Telegram.

### Deploy your own

Requirements: [uv](https://docs.astral.sh/uv/), Terraform 1.10 or later, AWS credentials, a bot token from
[@BotFather](https://core.telegram.org/bots#creating-a-new-bot).

1. `infra/bootstrap`: state bucket, roles and repository settings. See its
   [README](infra/bootstrap/README.md). An admin applies it by hand.
2. `./scripts/put-secrets.sh <name>`: stores the token and a webhook secret in SSM.
3. Push to `master`. GitHub Actions builds the package and applies `infra/app`.
4. `./scripts/set-webhook.sh <name>`: points the bot's webhook at the function.

## :video_game: Development <a name = "development"></a>

Needs [uv](https://docs.astral.sh/uv/). It installs Python 3.15 and the dev tools (ruff, ty, pytest).

```
make install            # uv sync
make test               # unit tests
make test-integration   # calls the real exchange APIs
make lint               # ruff format check, ruff check, ty (no file changes)
make format             # ruff format and fixes
make build              # Lambda package in infra/app/build/package
```

The bot has no runtime dependencies. It uses only the Python standard library.

For a local run, set `BOT_TOKEN` and `TELEGRAM_WEBHOOK_SECRET` in the environment.
See [.env.dist](.env.dist).

## 🎉 Acknowledgements <a name = "acknowledgement"></a>

- [Telegram Bot Doc.](https://core.telegram.org/bots) - To understand basic bot commands and process
- [Terraform AWS Provider](https://registry.terraform.io/providers/hashicorp/aws/latest/docs) - Terraform documentation
- [AWS Lambda Deployment with Github Actions](https://www.sufle.io/blog/aws-lambda-deployment-with-github-actions) - Github Action Deployment

# CLAUDE.md

Guidance for Claude Code in this repository.

## Project

A Telegram bot that answers with crypto prices from Turkish exchanges (Paribu, BTCTurk).
It runs on AWS Lambda (Python 3.15, arm64) behind a Function URL that Telegram calls.
The runtime code uses only the standard library.

- `src/crypto_bot/handler.py`: Lambda entry point. Checks the webhook secret, answers the message.
- `src/crypto_bot/config.py`: reads the token and webhook secret from SSM (names in env vars).
- `src/crypto_bot/exchanges.py`: prices and coin names from the exchanges.
- `src/crypto_bot/message.py`, `translate.py`: reply text in Turkish or English.
- `src/crypto_bot/telegram.py`, `http_client.py`: HTTPS calls with `urllib`.
- `infra/bootstrap/`: state bucket, roles, GitHub settings. Admin applies it by hand.
- `infra/app/`: the Lambda, its URL and log group. CI applies it on push to `master`.
- `scripts/`: package build, secrets and webhook setup.

## Commands

```bash
make install   # uv sync
make lint      # ruff and ty, checks only
make test
make build     # Lambda package
```

## Rules

- This repository is public. Never commit account IDs, ARNs, bucket names, URLs, tokens
  or `terraform.tfvars`. Real values live in GitHub environment secrets and SSM.
- CI logs are public. Do not print plans, outputs or anything identifying.
- Keep the runtime free of third-party packages. Dev tools go in `[dependency-groups]`.
- Pin actions by full commit SHA. The repository rejects unpinned actions.

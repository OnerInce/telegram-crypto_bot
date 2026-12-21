# CLAUDE.md

Guidance for Claude Code in this repository.

## Project

A Telegram bot that answers with crypto prices from Turkish exchanges (Paribu, BTCTurk).
It runs on AWS Lambda (Python 3.15, arm64) behind a Function URL that Telegram calls.

- `src/handler.py`: Lambda entry point. Checks the webhook secret, answers the message.
- `src/config.py`: reads the token and webhook secret from SSM (names in env vars).
- `src/utils.py`, `src/get_data.py`, `src/http_client.py`: exchange data and Telegram calls.
- `src/style_message.py`, `src/translate.py`: message format and Turkish/English text.
- `infra/bootstrap/`: state bucket, roles, GitHub settings. Admin applies it by hand.
- `infra/app/`: the Lambda, its URL and log group. CI applies it on push to `master`.
- `scripts/`: package build, secrets and webhook setup.

## Commands

```bash
make install   # dev dependencies, pinned with hashes
make lint      # checks only
make test
make build     # Lambda package for arm64
```

## Rules

- This repository is public. Never commit account IDs, ARNs, bucket names, URLs, tokens
  or `terraform.tfvars`. Real values live in GitHub environment secrets and SSM.
- CI logs are public. Do not print plans, outputs or anything identifying.
- Pin dependencies with hashes (`uv pip compile --generate-hashes`) and actions by SHA.

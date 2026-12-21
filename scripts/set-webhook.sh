#!/usr/bin/env bash
# Point the bot's Telegram webhook at the function's URL, with the webhook secret.
# Run with admin credentials after the first deploy and after put-secrets.sh.
# It prints only Telegram's answer, never the URL, the token or the secret.
# Secrets go through the environment and stdin, not command-line arguments.
#
#   ./scripts/set-webhook.sh <function-name>
set -euo pipefail

NAME="${1:?usage: $0 <function-name>}"

param() {
  aws ssm get-parameter --name "$1" --with-decryption --query Parameter.Value --output text
}
URL="$(aws lambda get-function-url-config --function-name "$NAME" --query FunctionUrl --output text)"
TOKEN="$(param "/$NAME/bot-token")"
SECRET="$(param "/$NAME/webhook-secret")"

HOOK_URL="$URL" HOOK_SECRET="$SECRET" python3 - <<'PY' | curl -sS --fail-with-body -H 'Content-Type: application/json' \
  --data-binary @- -K <(printf 'url = "https://api.telegram.org/bot%s/setWebhook"\n' "$TOKEN") \
  | python3 -c 'import json,sys; r=json.load(sys.stdin); print("setWebhook:", r.get("ok"), r.get("description", ""))'
import json, os
print(json.dumps({
    "url": os.environ["HOOK_URL"],
    "secret_token": os.environ["HOOK_SECRET"],
    "allowed_updates": ["message"],
}))
PY
unset URL TOKEN SECRET

#!/usr/bin/env bash
# Store the bot token and the webhook secret in SSM Parameter Store (SecureString).
# Run with admin credentials. Nothing secret is printed.
#
#   ./scripts/put-secrets.sh <function-name>
#
# It asks for the bot token. A new random webhook secret is created each time, so run
# scripts/set-webhook.sh afterwards.
set -euo pipefail

NAME="${1:?usage: $0 <function-name>}"

read -r -s -p "Bot token from @BotFather: " TOKEN
echo
[[ -n "$TOKEN" ]] || { echo "empty token" >&2; exit 1; }
SECRET="$(openssl rand -hex 32)"

# Values go to the AWS CLI through a private temporary file, never as a
# command-line argument, so they do not show in the process list.
umask 077
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT

put() {
  printf '%s' "$2" > "$TMP/value"
  aws ssm put-parameter --name "$1" --type SecureString --overwrite --value "file://$TMP/value" >/dev/null
  rm -f "$TMP/value"
}
put "/$NAME/bot-token" "$TOKEN"
put "/$NAME/webhook-secret" "$SECRET"
unset TOKEN SECRET

echo "Stored /$NAME/bot-token and /$NAME/webhook-secret."

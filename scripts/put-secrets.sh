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

# The value goes to the AWS CLI on stdin, not as a command-line argument.
put() {
  PARAM_NAME="$1" PARAM_VALUE="$2" python3 -c 'import json, os
print(json.dumps({"Name": os.environ["PARAM_NAME"], "Value": os.environ["PARAM_VALUE"],
                  "Type": "SecureString", "Overwrite": True}))' \
    | aws ssm put-parameter --cli-input-json file:///dev/stdin >/dev/null
}
put "/$NAME/bot-token" "$TOKEN"
put "/$NAME/webhook-secret" "$SECRET"
unset TOKEN SECRET

echo "Stored /$NAME/bot-token and /$NAME/webhook-secret."

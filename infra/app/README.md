# infra/app

The bot itself: the Lambda function, its public Function URL, its log group and its
concurrency limit. GitHub Actions applies it on every push to `master`, in the
`production` environment, with the deploy role from `infra/bootstrap`.

The function reads its token and webhook secret from SSM at runtime. Terraform never
reads them, so they are not in the state.

## First deploy of a new bot

1. Apply `infra/bootstrap` (admin).
2. `./scripts/put-secrets.sh <name>` (admin): stores the token and a new webhook secret.
3. Push to `master`: CI builds and deploys the function.
4. `./scripts/set-webhook.sh <name>` (admin): points Telegram at the function.

## Local plan

```bash
make build
cd infra/app
terraform init \
  -backend-config="bucket=<state bucket>" \
  -backend-config="key=app/terraform.tfstate" \
  -backend-config="region=<aws_region>" \
  -backend-config="use_lockfile=true"
terraform plan
```

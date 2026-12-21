# infra/bootstrap

Admin-only stack. CI never applies it, and the deploy role has no permissions to.

It creates:

- the Terraform state bucket (random name)
- the function role: write its own logs, read its own SSM parameters
- the deploy role for GitHub Actions: only the `production` environment can assume it
- the repository's GitHub settings, the `production` environment and its secrets

Not managed here, because the GitHub provider has no resource for it: private
vulnerability reporting. Turn it on once in Settings > Security.

## Requirements

- Admin credentials for the AWS account.
- A GitHub fine-grained token for this repository only, in `GITHUB_TOKEN`, with these
  repository permissions: Administration (read and write), Environments (read and write),
  Secrets (read and write), Metadata (read).
- `terraform.tfvars`, copied from `terraform.tfvars.example`. Never commit it.

## First apply (local state)

The state bucket does not exist yet, so the first apply keeps its state on disk:

```bash
cat > backend_override.tf <<'EOF'
terraform {
  backend "local" {}
}
EOF
terraform init
terraform apply
```

Then move the state into the new bucket and delete the local copy:

```bash
BUCKET=$(terraform output -raw state_bucket)
rm backend_override.tf
terraform init -migrate-state \
  -backend-config="bucket=$BUCKET" \
  -backend-config="key=bootstrap/terraform.tfstate" \
  -backend-config="region=<aws_region>" \
  -backend-config="use_lockfile=true"
rm terraform.tfstate terraform.tfstate.backup
```

## Later applies

```bash
terraform init -backend-config=... # the same four values as above
terraform plan
terraform apply
```

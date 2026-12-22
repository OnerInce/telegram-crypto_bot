# GitHub settings of this repository. Applied with a fine-grained token in the
# GITHUB_TOKEN environment variable. See README.md for the token's permissions.

import {
  to = github_repository.this
  id = var.github_repo
}

resource "github_repository" "this" {
  name         = var.github_repo
  description  = "telegram bot to retrieve real-time Turkish exchange data"
  visibility   = "public"
  topics       = ["api", "aws", "aws-lambda", "bitcoin", "cryptocurrency", "python", "telegram", "terraform", "telegram-bot"]
  has_issues   = true
  has_wiki     = true
  has_projects = true

  allow_merge_commit     = true
  allow_squash_merge     = true
  allow_rebase_merge     = true
  delete_branch_on_merge = true


  security_and_analysis {
    secret_scanning {
      status = "enabled"
    }
    secret_scanning_push_protection {
      status = "enabled"
    }
  }

  archive_on_destroy = true

  lifecycle {
    prevent_destroy = true
  }
}

# Dependabot alerts and security update pull requests.
resource "github_repository_vulnerability_alerts" "this" {
  repository = github_repository.this.name
  enabled    = true
}

resource "github_repository_dependabot_security_updates" "this" {
  repository = github_repository.this.name
  enabled    = true
}

# GITHUB_TOKEN is read-only unless a workflow asks for more, and workflows cannot
# approve pull requests.
resource "github_workflow_repository_permissions" "this" {
  repository                       = github_repository.this.name
  default_workflow_permissions     = "read"
  can_approve_pull_request_reviews = false
}

# Only GitHub's own actions and the listed ones may run.
resource "github_actions_repository_permissions" "this" {
  repository      = github_repository.this.name
  allowed_actions = "selected"

  # Every action must be pinned to a full commit SHA, not a tag.
  sha_pinning_required = true

  allowed_actions_config {
    github_owned_allowed = true
    verified_allowed     = false
    patterns_allowed = [
      "astral-sh/setup-uv@*",
      "aws-actions/configure-aws-credentials@*",
      "hashicorp/setup-terraform@*",
    ]
  }
}

# The default branch: changes only through pull requests, no force pushes, no deletion.
resource "github_repository_ruleset" "default_branch" {
  name        = "default-branch"
  repository  = github_repository.this.name
  target      = "branch"
  enforcement = "active"

  conditions {
    ref_name {
      include = ["~DEFAULT_BRANCH"]
      exclude = []
    }
  }

  rules {
    deletion         = true
    non_fast_forward = true

    pull_request {
      required_approving_review_count = 0
    }
  }
}

# The deploy job runs in this environment. Only the deploy branch can use it, and
# the AWS deploy role trusts only jobs in it.
resource "github_repository_environment" "production" {
  repository  = github_repository.this.name
  environment = "production"

  deployment_branch_policy {
    protected_branches     = false
    custom_branch_policies = true
  }
}

resource "github_repository_environment_deployment_policy" "production" {
  repository     = github_repository.this.name
  environment    = github_repository_environment.production.environment
  branch_pattern = var.deploy_branch
}

# Values the deploy job needs. They are identifiers, not credentials, but they are
# kept as secrets so GitHub masks them in the public Actions logs.
locals {
  production_secrets = {
    AWS_REGION               = var.aws_region
    AWS_ROLE_ARN             = aws_iam_role.deploy.arn
    TF_STATE_BUCKET          = aws_s3_bucket.state.bucket
    TF_VAR_name              = var.name
    TF_VAR_function_role_arn = aws_iam_role.function.arn
  }
}

resource "github_actions_environment_secret" "production" {
  for_each        = local.production_secrets
  repository      = github_repository.this.name
  environment     = github_repository_environment.production.environment
  secret_name     = each.key
  plaintext_value = each.value
}

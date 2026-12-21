terraform {
  required_version = ">= 1.10"

  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 6.0"
    }
    github = {
      source  = "integrations/github"
      version = "~> 6.0"
    }
    random = {
      source  = "hashicorp/random"
      version = "~> 3.0"
    }
  }

  # Settings come from -backend-config at init. See README.md.
  backend "s3" {}
}

provider "aws" {
  region = var.aws_region

  default_tags {
    tags = {
      Project   = var.name
      Stack     = "bootstrap"
      Terraform = "true"
    }
  }
}

# Authenticates with the GITHUB_TOKEN environment variable. See README.md.
provider "github" {
  owner = var.github_owner
}

# Values come from a terraform.tfvars that is never committed.
# See terraform.tfvars.example.

variable "aws_region" {
  description = "AWS region for the bot and the state bucket"
  type        = string
}

variable "name" {
  description = "Name of the Lambda function. Also the prefix of its log group and SSM parameters."
  type        = string
  default     = "crypto-price-bot"
}

variable "github_owner" {
  description = "GitHub user or organization that owns the repository"
  type        = string
}

variable "github_repo" {
  description = "GitHub repository name, without the owner"
  type        = string
}

variable "deploy_branch" {
  description = "The only branch that may deploy"
  type        = string
  default     = "master"
}

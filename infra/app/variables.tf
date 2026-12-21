# In CI the values come from the secrets of the "production" environment.
# Locally they come from a terraform.tfvars that is never committed.

variable "aws_region" {
  description = "AWS region of the bot"
  type        = string
}

variable "name" {
  description = "Name of the Lambda function. Also the prefix of its log group and SSM parameters."
  type        = string
  default     = "crypto-price-bot"
}

variable "function_role_arn" {
  description = "ARN of the function role, created by infra/bootstrap"
  type        = string
  sensitive   = true
}

variable "log_retention_days" {
  description = "Days to keep the function's logs"
  type        = number
  default     = 7
}

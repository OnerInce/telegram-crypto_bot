# The bot: one Lambda function behind a public Function URL, which Telegram calls.
# The package is built by scripts/build.sh before plan and apply.
#
# The function gets only the names of its two SSM parameters. It reads the values at
# runtime, so the token and the webhook secret are never in Terraform state.
# Create the parameters with scripts/put-secrets.sh.

locals {
  ssm_prefix = "/${var.name}"
}

data "archive_file" "package" {
  type        = "zip"
  source_dir  = "${path.module}/build/package"
  output_path = "${path.module}/build/package.zip"
}

resource "aws_cloudwatch_log_group" "function" {
  name              = "/aws/lambda/${var.name}"
  retention_in_days = var.log_retention_days
}

resource "aws_lambda_function" "bot" {
  function_name    = var.name
  role             = var.function_role_arn
  runtime          = "python3.15"
  architectures    = ["arm64"]
  handler          = "crypto_bot.handler.lambda_handler"
  filename         = data.archive_file.package.output_path
  source_code_hash = data.archive_file.package.output_base64sha256
  memory_size      = 256
  timeout          = 10

  # One request at a time is enough for this bot, and it caps the cost of a flood.
  reserved_concurrent_executions = 1

  environment {
    variables = {
      BOT_TOKEN_PARAM      = "${local.ssm_prefix}/bot-token"
      WEBHOOK_SECRET_PARAM = "${local.ssm_prefix}/webhook-secret"
      LOG_LEVEL            = "INFO"
    }
  }

  logging_config {
    log_format = "Text"
    log_group  = aws_cloudwatch_log_group.function.name
  }
}

# Telegram cannot sign requests, so the URL is public. The handler rejects every
# request without the webhook secret header.
resource "aws_lambda_function_url" "bot" {
  function_name      = aws_lambda_function.bot.function_name
  authorization_type = "NONE"
}

resource "aws_lambda_permission" "url_invoke" {
  statement_id           = "FunctionUrlPublicAccess"
  action                 = "lambda:InvokeFunctionUrl"
  function_name          = aws_lambda_function.bot.function_name
  principal              = "*"
  function_url_auth_type = "NONE"
}

resource "aws_lambda_permission" "url_invoke_function" {
  statement_id             = "FunctionUrlInvokeFunction"
  action                   = "lambda:InvokeFunction"
  function_name            = aws_lambda_function.bot.function_name
  principal                = "*"
  invoked_via_function_url = true
}

# No outputs: the Function URL is set as the webhook with scripts/set-webhook.sh,
# which reads it from AWS. Nothing identifying is printed in CI logs.

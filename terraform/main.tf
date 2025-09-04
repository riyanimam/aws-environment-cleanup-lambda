# Lambda functions
module "cleanup_lambda" {
  for_each = toset(var.regions)
  source   = "./modules/lambda"

  providers = {
    aws = local.providers[each.value]
  }

  environment     = var.environment
  region         = each.value
  lambda_role_arn = aws_iam_role.cleanup_lambda_role.arn
}

# EventBridge rule to trigger cleanup
resource "aws_cloudwatch_event_rule" "cleanup_schedule" {
  for_each = toset(var.regions)
  provider = local.providers[each.value]

  name                = "aws-cleanup-schedule-${var.environment}"
  description         = "Trigger AWS cleanup functions"
  schedule_expression = "rate(1 day)"
}

resource "aws_cloudwatch_event_target" "cleanup_target" {
  for_each = toset(var.regions)
  provider = local.providers[each.value]

  rule      = aws_cloudwatch_event_rule.cleanup_schedule[each.key].name
  target_id = "CleanupLambda"
  arn       = module.cleanup_lambda[each.key].main_lambda_arn
}

# Allow EventBridge to invoke Lambda
resource "aws_lambda_permission" "allow_eventbridge" {
  for_each = toset(var.regions)
  provider = local.providers[each.value]

  statement_id  = "AllowEventBridgeInvoke"
  action        = "lambda:InvokeFunction"
  function_name = module.cleanup_lambda[each.key].main_lambda_name
  principal     = "events.amazonaws.com"
  source_arn    = aws_cloudwatch_event_rule.cleanup_schedule[each.key].arn
}

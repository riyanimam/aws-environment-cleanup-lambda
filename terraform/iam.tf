# IAM role for the Lambda functions
resource "aws_iam_role" "cleanup_lambda_role" {
  provider = aws.us_east_1  # IAM is global, so we use one region
  name     = "aws-cleanup-lambda-role"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Action = "sts:AssumeRole"
      Effect = "Allow"
      Principal = {
        Service = "lambda.amazonaws.com"
      }
    }]
  })
}

# Lambda execution policy
resource "aws_iam_role_policy" "cleanup_lambda_policy" {
  provider = aws.us_east_1
  name     = "aws-cleanup-lambda-policy"
  role     = aws_iam_role.cleanup_lambda_role.id

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect = "Allow"
        Action = [
          "lambda:ListFunctions",
          "lambda:GetFunction",
          "lambda:DeleteFunction",
          "lambda:GetFunctionConfiguration",
          "iam:ListRoles",
          "iam:GetRole",
          "iam:DeleteRole",
          "iam:ListRolePolicies",
          "iam:DeleteRolePolicy",
          "iam:ListAttachedRolePolicies",
          "iam:DetachRolePolicy",
          "quicksight:ListUsers",
          "quicksight:DescribeUser",
          "quicksight:DeleteUser",
          "logs:CreateLogGroup",
          "logs:CreateLogStream",
          "logs:PutLogEvents"
        ]
        Resource = "*"
      }
    ]
  })
}

# CloudWatch Log Group
resource "aws_cloudwatch_log_group" "cleanup_lambda_logs" {
  for_each = toset(var.regions)
  provider = local.providers[each.value]

  name              = "/aws/lambda/aws-cleanup-${var.environment}"
  retention_in_days = 14

  tags = {
    Environment = var.environment
    Terraform   = "true"
  }
}

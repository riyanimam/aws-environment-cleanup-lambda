variable "environment" {
  type        = string
  description = "Environment name"
}

variable "region" {
  type        = string
  description = "AWS region"
}

variable "lambda_role_arn" {
  type        = string
  description = "ARN of the Lambda execution role"
}

resource "aws_lambda_function" "main_cleanup" {
  filename         = "../build/main.zip"
  function_name    = "aws-cleanup-main-${var.environment}"
  role             = var.lambda_role_arn
  handler          = "main.lambda_handler"
  runtime          = "python3.9"
  timeout          = 300
  memory_size      = 256

  environment {
    variables = {
      ENVIRONMENT = var.environment
      REGION     = var.region
    }
  }

  tags = {
    Environment = var.environment
    Terraform   = "true"
  }
}

resource "aws_lambda_function" "lambda_cleanup" {
  filename         = "../build/lambda_cleanup.zip"
  function_name    = "aws-cleanup-lambda-${var.environment}"
  role             = var.lambda_role_arn
  handler          = "lambda_cleanup.lambda_handler"
  runtime          = "python3.9"
  timeout          = 300
  memory_size      = 256

  environment {
    variables = {
      ENVIRONMENT = var.environment
      REGION     = var.region
    }
  }

  tags = {
    Environment = var.environment
    Terraform   = "true"
  }
}

resource "aws_lambda_function" "iam_cleanup" {
  filename         = "../build/iam_cleanup.zip"
  function_name    = "aws-cleanup-iam-${var.environment}"
  role             = var.lambda_role_arn
  handler          = "iam_cleanup.lambda_handler"
  runtime          = "python3.9"
  timeout          = 300
  memory_size      = 256

  environment {
    variables = {
      ENVIRONMENT = var.environment
      REGION     = var.region
    }
  }

  tags = {
    Environment = var.environment
    Terraform   = "true"
  }
}

resource "aws_lambda_function" "quicksight_cleanup" {
  filename         = "../build/quicksight_cleanup.zip"
  function_name    = "aws-cleanup-quicksight-${var.environment}"
  role             = var.lambda_role_arn
  handler          = "quicksight_cleanup.lambda_handler"
  runtime          = "python3.9"
  timeout          = 300
  memory_size      = 256

  environment {
    variables = {
      ENVIRONMENT = var.environment
      REGION     = var.region
    }
  }

  tags = {
    Environment = var.environment
    Terraform   = "true"
  }
}

output "main_lambda_arn" {
  value = aws_lambda_function.main_cleanup.arn
}

output "main_lambda_name" {
  value = aws_lambda_function.main_cleanup.function_name
}

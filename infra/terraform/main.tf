terraform {
  required_version = ">= 1.5.0"
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = ">= 5.0"
    }
    archive = {
      source  = "hashicorp/archive"
      version = ">= 2.4"
    }
  }
}

provider "aws" {
  region = var.region
}

# Zip Lambda code from backend/dist (build beforehand)
data "archive_file" "lambda_zip" {
  type        = "zip"
  source_dir  = var.lambda_source_dir
  output_path = var.lambda_zip_path
}

# DynamoDB Tables
resource "aws_dynamodb_table" "users" {
  name         = "${var.name_prefix}-users-${var.stage}"
  billing_mode = "PAY_PER_REQUEST"
  hash_key     = "email"

  attribute {
    name = "email"
    type = "S"
  }
}

resource "aws_dynamodb_table" "sites" {
  name         = "${var.name_prefix}-sites-${var.stage}"
  billing_mode = "PAY_PER_REQUEST"
  hash_key     = "siteId"

  attribute {
    name = "siteId"
    type = "S"
  }
}

resource "aws_dynamodb_table" "attendance" {
  name         = "${var.name_prefix}-attendance-${var.stage}"
  billing_mode = "PAY_PER_REQUEST"
  hash_key     = "userId"
  range_key    = "date"

  attribute {
    name = "userId"
    type = "S"
  }
  attribute {
    name = "date"
    type = "S"
  }
}

# IAM role for Lambda
data "aws_iam_policy_document" "assume" {
  statement {
    actions = ["sts:AssumeRole"]
    principals {
      type        = "Service"
      identifiers = ["lambda.amazonaws.com"]
    }
  }
}

resource "aws_iam_role" "lambda_role" {
  name               = "${var.name_prefix}-lambda-${var.stage}"
  assume_role_policy = data.aws_iam_policy_document.assume.json
}

data "aws_iam_policy_document" "lambda_policy" {
  statement {
    sid     = "DynamoAccess"
    actions = [
      "dynamodb:GetItem",
      "dynamodb:PutItem",
      "dynamodb:DeleteItem",
      "dynamodb:Scan",
      "dynamodb:Query",
      "dynamodb:UpdateItem"
    ]
    resources = [
      aws_dynamodb_table.users.arn,
      aws_dynamodb_table.sites.arn,
      aws_dynamodb_table.attendance.arn
    ]
  }
  statement {
    sid     = "Logs"
    actions = [
      "logs:CreateLogGroup",
      "logs:CreateLogStream",
      "logs:PutLogEvents"
    ]
    resources = ["*"]
  }
}

resource "aws_iam_policy" "lambda_policy" {
  name   = "${var.name_prefix}-lambda-policy-${var.stage}"
  policy = data.aws_iam_policy_document.lambda_policy.json
}

resource "aws_iam_role_policy_attachment" "attach" {
  role       = aws_iam_role.lambda_role.name
  policy_arn = aws_iam_policy.lambda_policy.arn
}

# Lambda functions (auth, sites, attendance, report)
locals {
  env = {
    USERS_TABLE      = aws_dynamodb_table.users.name
    SITES_TABLE      = aws_dynamodb_table.sites.name
    ATTENDANCE_TABLE = aws_dynamodb_table.attendance.name
    JWT_SECRET       = var.jwt_secret
    SPREADSHEET_ID   = var.spreadsheet_id
    GOOGLE_CLIENT_EMAIL = var.google_client_email
    GOOGLE_PRIVATE_KEY  = var.google_private_key
  }
}

resource "aws_lambda_function" "auth" {
  function_name = "${var.name_prefix}-auth-${var.stage}"
  role          = aws_iam_role.lambda_role.arn
  handler       = "dist/handlers/auth.register"
  runtime       = "nodejs20.x"
  filename      = data.archive_file.lambda_zip.output_path
  source_code_hash = data.archive_file.lambda_zip.output_base64sha256
  environment {
    variables = local.env
  }
}

resource "aws_lambda_function" "auth_login" {
  function_name = "${var.name_prefix}-auth-login-${var.stage}"
  role          = aws_iam_role.lambda_role.arn
  handler       = "dist/handlers/auth.login"
  runtime       = "nodejs20.x"
  filename      = data.archive_file.lambda_zip.output_path
  source_code_hash = data.archive_file.lambda_zip.output_base64sha256
  environment {
    variables = local.env
  }
}

resource "aws_lambda_function" "sites" {
  function_name = "${var.name_prefix}-sites-${var.stage}"
  role          = aws_iam_role.lambda_role.arn
  handler       = "dist/handlers/sites.handler"
  runtime       = "nodejs20.x"
  filename      = data.archive_file.lambda_zip.output_path
  source_code_hash = data.archive_file.lambda_zip.output_base64sha256
  environment {
    variables = local.env
  }
}

resource "aws_lambda_function" "attendance" {
  function_name = "${var.name_prefix}-attendance-${var.stage}"
  role          = aws_iam_role.lambda_role.arn
  handler       = "dist/handlers/attendance.handler"
  runtime       = "nodejs20.x"
  filename      = data.archive_file.lambda_zip.output_path
  source_code_hash = data.archive_file.lambda_zip.output_base64sha256
  environment {
    variables = local.env
  }
}

resource "aws_lambda_function" "report" {
  function_name = "${var.name_prefix}-report-${var.stage}"
  role          = aws_iam_role.lambda_role.arn
  handler       = "dist/handlers/report.handler"
  runtime       = "nodejs20.x"
  filename      = data.archive_file.lambda_zip.output_path
  source_code_hash = data.archive_file.lambda_zip.output_base64sha256
  timeout       = 30
  memory_size   = 256
  environment {
    variables = local.env
  }
}

# API Gateway v2 (HTTP API)
resource "aws_apigatewayv2_api" "http" {
  name          = "${var.name_prefix}-api-${var.stage}"
  protocol_type = "HTTP"
  cors_configuration {
    allow_methods = ["GET", "POST", "DELETE", "OPTIONS"]
    allow_headers = ["Content-Type", "Authorization"]
    allow_origins = ["*"]
  }
}

resource "aws_apigatewayv2_stage" "default" {
  api_id      = aws_apigatewayv2_api.http.id
  name        = "$default"
  auto_deploy = true
}

# Integrations
resource "aws_apigatewayv2_integration" "auth" {
  api_id                 = aws_apigatewayv2_api.http.id
  integration_type       = "AWS_PROXY"
  integration_uri        = aws_lambda_function.auth.invoke_arn
  payload_format_version = "2.0"
}

resource "aws_apigatewayv2_integration" "auth_login" {
  api_id                 = aws_apigatewayv2_api.http.id
  integration_type       = "AWS_PROXY"
  integration_uri        = aws_lambda_function.auth_login.invoke_arn
  payload_format_version = "2.0"
}

resource "aws_apigatewayv2_integration" "sites" {
  api_id                 = aws_apigatewayv2_api.http.id
  integration_type       = "AWS_PROXY"
  integration_uri        = aws_lambda_function.sites.invoke_arn
  payload_format_version = "2.0"
}

resource "aws_apigatewayv2_integration" "attendance" {
  api_id                 = aws_apigatewayv2_api.http.id
  integration_type       = "AWS_PROXY"
  integration_uri        = aws_lambda_function.attendance.invoke_arn
  payload_format_version = "2.0"
}

resource "aws_apigatewayv2_integration" "report" {
  api_id                 = aws_apigatewayv2_api.http.id
  integration_type       = "AWS_PROXY"
  integration_uri        = aws_lambda_function.report.invoke_arn
  payload_format_version = "2.0"
}

# Routes
resource "aws_apigatewayv2_route" "auth_register" {
  api_id    = aws_apigatewayv2_api.http.id
  route_key = "POST /auth/register"
  target    = "integrations/${aws_apigatewayv2_integration.auth.id}"
}
resource "aws_apigatewayv2_route" "auth_login" {
  api_id    = aws_apigatewayv2_api.http.id
  route_key = "POST /auth/login"
  target    = "integrations/${aws_apigatewayv2_integration.auth_login.id}"
}
resource "aws_apigatewayv2_route" "sites_get" {
  api_id    = aws_apigatewayv2_api.http.id
  route_key = "GET /sites"
  target    = "integrations/${aws_apigatewayv2_integration.sites.id}"
}
resource "aws_apigatewayv2_route" "sites_post" {
  api_id    = aws_apigatewayv2_api.http.id
  route_key = "POST /sites"
  target    = "integrations/${aws_apigatewayv2_integration.sites.id}"
}
resource "aws_apigatewayv2_route" "sites_delete" {
  api_id    = aws_apigatewayv2_api.http.id
  route_key = "DELETE /sites"
  target    = "integrations/${aws_apigatewayv2_integration.sites.id}"
}
resource "aws_apigatewayv2_route" "attendance_get" {
  api_id    = aws_apigatewayv2_api.http.id
  route_key = "GET /attendance"
  target    = "integrations/${aws_apigatewayv2_integration.attendance.id}"
}
resource "aws_apigatewayv2_route" "attendance_post" {
  api_id    = aws_apigatewayv2_api.http.id
  route_key = "POST /attendance"
  target    = "integrations/${aws_apigatewayv2_integration.attendance.id}"
}
resource "aws_apigatewayv2_route" "report_preview" {
  api_id    = aws_apigatewayv2_api.http.id
  route_key = "GET /report/preview"
  target    = "integrations/${aws_apigatewayv2_integration.report.id}"
}

resource "aws_apigatewayv2_route" "report_fill" {
  api_id    = aws_apigatewayv2_api.http.id
  route_key = "POST /report/fill"
  target    = "integrations/${aws_apigatewayv2_integration.report.id}"
}

# Lambda invoke permissions for API Gateway
resource "aws_lambda_permission" "auth_invoke" {
  statement_id  = "AllowInvokeAuth"
  action        = "lambda:InvokeFunction"
  function_name = aws_lambda_function.auth.function_name
  principal     = "apigateway.amazonaws.com"
  source_arn    = "${aws_apigatewayv2_api.http.execution_arn}/*/*"
}
resource "aws_lambda_permission" "auth_login_invoke" {
  statement_id  = "AllowInvokeAuthLogin"
  action        = "lambda:InvokeFunction"
  function_name = aws_lambda_function.auth_login.function_name
  principal     = "apigateway.amazonaws.com"
  source_arn    = "${aws_apigatewayv2_api.http.execution_arn}/*/*"
}
resource "aws_lambda_permission" "sites_invoke" {
  statement_id  = "AllowInvokeSites"
  action        = "lambda:InvokeFunction"
  function_name = aws_lambda_function.sites.function_name
  principal     = "apigateway.amazonaws.com"
  source_arn    = "${aws_apigatewayv2_api.http.execution_arn}/*/*"
}
resource "aws_lambda_permission" "attendance_invoke" {
  statement_id  = "AllowInvokeAttendance"
  action        = "lambda:InvokeFunction"
  function_name = aws_lambda_function.attendance.function_name
  principal     = "apigateway.amazonaws.com"
  source_arn    = "${aws_apigatewayv2_api.http.execution_arn}/*/*"
}
resource "aws_lambda_permission" "report_invoke" {
  statement_id  = "AllowInvokeReport"
  action        = "lambda:InvokeFunction"
  function_name = aws_lambda_function.report.function_name
  principal     = "apigateway.amazonaws.com"
  source_arn    = "${aws_apigatewayv2_api.http.execution_arn}/*/*"
}

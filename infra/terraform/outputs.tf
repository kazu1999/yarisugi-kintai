output "api_base_url" {
  description = "HTTP API base URL"
  value       = aws_apigatewayv2_api.http.api_endpoint
}

output "users_table" {
  value = aws_dynamodb_table.users.name
}

output "sites_table" {
  value = aws_dynamodb_table.sites.name
}

output "attendance_table" {
  value = aws_dynamodb_table.attendance.name
}

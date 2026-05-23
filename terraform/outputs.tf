output "s3_bucket_name" {
  description = "S3 bucket used by the Streamlit app."
  value       = aws_s3_bucket.files.bucket
}

output "dynamodb_table_name" {
  description = "DynamoDB table used by the Streamlit app."
  value       = aws_dynamodb_table.students.name
}

output "localstack_endpoint" {
  description = "LocalStack endpoint used by Terraform."
  value       = var.localstack_endpoint
}

output "sqs_queue_name" {
  description = "SQS queue used by the Streamlit app."
  value       = aws_sqs_queue.messages.name
}

output "sqs_queue_url" {
  description = "SQS queue URL used by the Streamlit app."
  value       = aws_sqs_queue.messages.url
}

output "sqs_queue_arn" {
  description = "SQS queue ARN used by the Streamlit app."
  value       = aws_sqs_queue.messages.arn
}

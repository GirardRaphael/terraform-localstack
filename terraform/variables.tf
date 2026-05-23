variable "aws_region" {
  description = "AWS region used by LocalStack."
  type        = string
  default     = "us-east-1"
}

variable "localstack_endpoint" {
  description = "LocalStack edge endpoint."
  type        = string
  default     = "http://localhost:4566"
}

variable "s3_bucket_name" {
  description = "Name of the S3 bucket used by the Streamlit app."
  type        = string
  default     = "tp-streamlit-localstack-bucket"
}

variable "dynamodb_table_name" {
  description = "Name of the DynamoDB table used by the Streamlit app."
  type        = string
  default     = "students"
}

variable "sqs_queue_name" {
  description = "Name of the SQS queue used by the Streamlit app."
  type        = string
  default     = "tp-streamlit-localstack-queue"
}

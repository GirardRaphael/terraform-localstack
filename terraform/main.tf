resource "aws_s3_bucket" "files" {
  bucket = var.s3_bucket_name

  tags = {
    Name        = "TP Streamlit LocalStack S3"
    Project     = "terraform-localstack-debutant"
    ManagedBy   = "Terraform"
    Environment = "local"
  }
}

resource "aws_s3_bucket_versioning" "files" {
  bucket = aws_s3_bucket.files.id

  versioning_configuration {
    status = "Enabled"
  }
}

resource "aws_s3_bucket_server_side_encryption_configuration" "files" {
  bucket = aws_s3_bucket.files.id

  rule {
    apply_server_side_encryption_by_default {
      sse_algorithm = "AES256"
    }
  }
}

resource "aws_dynamodb_table" "students" {
  name         = var.dynamodb_table_name
  billing_mode = "PAY_PER_REQUEST"
  hash_key     = "student_id"

  attribute {
    name = "student_id"
    type = "S"
  }

  tags = {
    Name        = "TP Streamlit LocalStack DynamoDB"
    Project     = "terraform-localstack-debutant"
    ManagedBy   = "Terraform"
    Environment = "local"
  }
}

resource "aws_sqs_queue" "messages" {
  name                       = var.sqs_queue_name
  visibility_timeout_seconds = 30
  message_retention_seconds  = 86400

  tags = {
    Name        = "TP Streamlit LocalStack SQS"
    Project     = "terraform-localstack-debutant"
    ManagedBy   = "Terraform"
    Environment = "local"
  }
}

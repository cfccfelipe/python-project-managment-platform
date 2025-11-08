# 📦 S3 bucket outputs
output "bucket_id" {
  description = "ID of the created S3 bucket"
  value       = aws_s3_bucket.storage.id
}

output "bucket_arn" {
  description = "ARN of the created S3 bucket"
  value       = aws_s3_bucket.storage.arn
}

# 🧠 Lambda function outputs
output "lambda_function_name" {
  description = "Name of the deployed Lambda function"
  value       = aws_lambda_function.image_processor.function_name
}

output "lambda_function_arn" {
  description = "ARN of the deployed Lambda function"
  value       = aws_lambda_function.image_processor.arn
}

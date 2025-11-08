# 🌍 AWS provider configuration
provider "aws" {
  region = var.aws_region
}

# 📦 S3 bucket for file storage and Lambda triggers
resource "aws_s3_bucket" "storage" {
  bucket = var.bucket_name

  tags = {
    Name        = var.bucket_name
    Environment = var.environment
    ManagedBy   = "Terraform"
  }
}

# 🔒 Block public access to the bucket
resource "aws_s3_bucket_public_access_block" "block" {
  bucket = aws_s3_bucket.storage.id

  block_public_acls       = true
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true
}

# 🔐 IAM role for Lambda execution
resource "aws_iam_role" "lambda_exec" {
  name = "lambda_exec_role"

  assume_role_policy = jsonencode({
    Version = "2012-10-17",
    Statement = [{
      Action = "sts:AssumeRole",
      Principal = {
        Service = "lambda.amazonaws.com"
      },
      Effect = "Allow",
      Sid    = ""
    }]
  })
}

# 📎 Attach basic execution policy
resource "aws_iam_role_policy_attachment" "lambda_policy" {
  role       = aws_iam_role.lambda_exec.name
  policy_arn = "arn:aws:iam::aws:policy/AWSLambdaExecute"
}

# 🧠 Lambda function for image processing (sin variables de entorno)
resource "aws_lambda_function" "image_processor" {
  function_name = "image-processor-${var.environment}"
  role          = aws_iam_role.lambda_exec.arn
  handler       = "lambda_function.lambda_handler"
  runtime       = "python3.11"
  timeout       = 10

  # ✅ No se usa KMS personalizado
  kms_key_arn   = null

  filename         = "${path.module}/lambda/image_processor.zip"
  source_code_hash = filebase64sha256("${path.module}/lambda/image_processor.zip")

  tags = {
    Environment = var.environment
    ManagedBy   = "Terraform"
  }
}

# ✅ Allow S3 to invoke Lambda
resource "aws_lambda_permission" "allow_s3" {
  statement_id  = "AllowExecutionFromS3"
  action        = "lambda:InvokeFunction"
  function_name = aws_lambda_function.image_processor.function_name
  principal     = "s3.amazonaws.com"
  source_arn    = aws_s3_bucket.storage.arn
}

# ✅ Trigger Lambda on image upload
resource "aws_s3_bucket_notification" "bucket_notify" {
  bucket = aws_s3_bucket.storage.id

  lambda_function {
    lambda_function_arn = aws_lambda_function.image_processor.arn
    events              = ["s3:ObjectCreated:*"]
  }

  depends_on = [aws_lambda_permission.allow_s3]
}

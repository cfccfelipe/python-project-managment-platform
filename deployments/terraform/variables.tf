variable "aws_region" {
  description = "AWS region to deploy resources (e.g. us-east-1)"
  type        = string
}

variable "bucket_name" {
  description = "Name of the S3 bucket used for file storage and Lambda triggers"
  type        = string
}

variable "environment" {
  description = "Deployment environment (e.g. dev, staging, prod)"
  type        = string
}

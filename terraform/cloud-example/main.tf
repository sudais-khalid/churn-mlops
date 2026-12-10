# Reference only: the same idea on AWS. Do NOT apply this without an AWS
# account and credentials, because these resources can cost money.

terraform {
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
  }
}

provider "aws" {
  region = "us-east-1"
}

# Storage for DVC data and MLflow artifacts
resource "aws_s3_bucket" "ml_artifacts" {
  bucket = "churn-mlops-artifacts-change-me"
}

# Private registry for the churn-api Docker image
resource "aws_ecr_repository" "churn_api" {
  name = "churn-api"
}

output "ecr_repository_url" {
  value = aws_ecr_repository.churn_api.repository_url
}

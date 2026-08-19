terraform {
  required_version = ">= 1.7"

  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
    random = {
      source  = "hashicorp/random"
      version = "~> 3.6"
    }
  }

  # Uncomment and fill in once a real backend exists — do not apply with local state
  # for anything beyond a first experiment.
  # backend "s3" {
  #   bucket         = "analytics-dashboard-tfstate"
  #   key            = "prod/terraform.tfstate"
  #   region         = "us-east-1"
  #   dynamodb_table = "analytics-dashboard-tflock"
  #   encrypt        = true
  # }
}

provider "aws" {
  region = var.aws_region
}

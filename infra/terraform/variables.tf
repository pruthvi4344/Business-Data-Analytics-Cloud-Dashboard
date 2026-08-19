variable "aws_region" {
  description = "AWS region to deploy into"
  type        = string
  default     = "us-east-1"
}

variable "project_name" {
  description = "Short name used as a prefix for all resource names/tags"
  type        = string
  default     = "analytics-dashboard"
}

variable "environment" {
  description = "Deployment environment name (staging|production)"
  type        = string
  default     = "staging"
}

variable "db_instance_class" {
  description = "RDS instance class"
  type        = string
  default     = "db.t4g.micro"
}

variable "api_image" {
  description = "Fully-qualified ECR image URI for the backend, e.g. <account>.dkr.ecr.<region>.amazonaws.com/analytics-backend:<tag>"
  type        = string
}

variable "api_cpu" {
  description = "Fargate task CPU units"
  type        = number
  default     = 512
}

variable "api_memory" {
  description = "Fargate task memory (MiB)"
  type        = number
  default     = 1024
}

variable "api_desired_count" {
  description = "Number of Fargate tasks to run"
  type        = number
  default     = 1
}

variable "domain_name" {
  description = "Root domain for Route 53 / ACM. Leave empty to skip DNS/TLS provisioning."
  type        = string
  default     = ""
}

variable "tags" {
  description = "Common tags applied to every resource"
  type        = map(string)
  default = {
    Project = "business-data-analytics-cloud-dashboard"
  }
}

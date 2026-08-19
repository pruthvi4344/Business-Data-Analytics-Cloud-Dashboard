variable "name_prefix" {
  type = string
}

variable "acm_certificate_arn" {
  description = "Must be an ACM certificate in us-east-1 (CloudFront requirement). Leave empty to use the default CloudFront certificate."
  type        = string
  default     = ""
}

variable "tags" {
  type    = map(string)
  default = {}
}

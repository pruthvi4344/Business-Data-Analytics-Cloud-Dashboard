variable "name_prefix" {
  type = string
}
variable "environment" {
  type = string
}
variable "aws_region" {
  type = string
}
variable "vpc_id" {
  type = string
}
variable "public_subnet_ids" {
  type = list(string)
}
variable "private_subnet_ids" {
  type = list(string)
}
variable "app_security_group_id" {
  type = string
}
variable "api_image" {
  type = string
}
variable "secret_arn" {
  type = string
}
variable "acm_certificate_arn" {
  type = string
}
variable "cors_origins" {
  type = string
}
variable "cpu" {
  type    = number
  default = 512
}
variable "memory" {
  type    = number
  default = 1024
}
variable "desired_count" {
  type    = number
  default = 1
}
variable "tags" {
  type    = map(string)
  default = {}
}

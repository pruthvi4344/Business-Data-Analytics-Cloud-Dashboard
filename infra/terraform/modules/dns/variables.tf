variable "domain_name" {
  type = string
}

variable "create_zone" {
  description = "Set true if Route 53 should own this zone; false if it's delegated from elsewhere"
  type        = bool
  default     = true
}

variable "tags" {
  type    = map(string)
  default = {}
}

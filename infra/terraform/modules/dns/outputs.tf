output "certificate_arn" {
  value = aws_acm_certificate_validation.cert.certificate_arn
}

output "zone_id" {
  value = local.zone_id
}

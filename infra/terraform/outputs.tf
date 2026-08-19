output "frontend_url" {
  value = local.has_domain ? "https://app.${var.domain_name}" : "https://${module.frontend.distribution_domain_name}"
}

output "api_url" {
  value = local.has_domain ? "https://api.${var.domain_name}" : "https://${module.api.alb_dns_name}"
}

output "database_endpoint" {
  value     = module.database.endpoint
  sensitive = true
}

output "secrets_arn" {
  value = module.secrets.secret_arn
}

locals {
  name_prefix = "${var.project_name}-${var.environment}"
  has_domain  = var.domain_name != ""
}

module "network" {
  source      = "./modules/network"
  name_prefix = local.name_prefix
  tags        = var.tags
}

module "database" {
  source = "./modules/database"

  name_prefix                = local.name_prefix
  environment                = var.environment
  private_subnet_ids         = module.network.private_subnet_ids
  database_security_group_id = module.network.database_security_group_id
  instance_class              = var.db_instance_class
  tags                        = var.tags
}

module "secrets" {
  source      = "./modules/secrets"
  name_prefix = local.name_prefix
  db_username = module.database.master_username
  db_password = module.database.master_password
  db_endpoint = module.database.endpoint
  tags        = var.tags
}

# Zone + validated ACM certificate only, if a domain was supplied. See modules/dns/main.tf for
# why the alias records live here in the root module instead of inside modules/dns.
module "dns" {
  count       = local.has_domain ? 1 : 0
  source      = "./modules/dns"
  domain_name = var.domain_name
  tags        = var.tags
}

module "frontend" {
  source              = "./modules/frontend"
  name_prefix         = local.name_prefix
  acm_certificate_arn = local.has_domain ? module.dns[0].certificate_arn : ""
  tags                = var.tags
}

module "api" {
  source                 = "./modules/api"
  name_prefix            = local.name_prefix
  environment            = var.environment
  aws_region             = var.aws_region
  vpc_id                 = module.network.vpc_id
  public_subnet_ids      = module.network.public_subnet_ids
  private_subnet_ids     = module.network.private_subnet_ids
  app_security_group_id  = module.network.app_security_group_id
  api_image              = var.api_image
  secret_arn             = module.secrets.secret_arn
  acm_certificate_arn    = local.has_domain ? module.dns[0].certificate_arn : ""
  cors_origins           = local.has_domain ? "https://app.${var.domain_name}" : "*"
  cpu                    = var.api_cpu
  memory                 = var.api_memory
  desired_count          = var.api_desired_count
  tags                   = var.tags
}

resource "aws_route53_record" "app" {
  count   = local.has_domain ? 1 : 0
  zone_id = module.dns[0].zone_id
  name    = "app.${var.domain_name}"
  type    = "A"

  alias {
    name                   = module.frontend.distribution_domain_name
    zone_id                = "Z2FDTNDATAQYW2" # CloudFront's fixed hosted zone ID, same in every account/region
    evaluate_target_health = false
  }
}

resource "aws_route53_record" "api" {
  count   = local.has_domain ? 1 : 0
  zone_id = module.dns[0].zone_id
  name    = "api.${var.domain_name}"
  type    = "A"

  alias {
    name                   = module.api.alb_dns_name
    zone_id                = module.api.alb_zone_id
    evaluate_target_health = true
  }
}

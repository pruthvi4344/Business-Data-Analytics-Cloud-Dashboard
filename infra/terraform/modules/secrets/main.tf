resource "random_password" "jwt_secret" {
  length  = 64
  special = false
}

resource "aws_secretsmanager_secret" "app" {
  name = "${var.name_prefix}/app-secrets"
  tags = var.tags
}

resource "aws_secretsmanager_secret_version" "app" {
  secret_id = aws_secretsmanager_secret.app.id
  secret_string = jsonencode({
    DATABASE_URL   = "postgresql+asyncpg://${var.db_username}:${var.db_password}@${var.db_endpoint}/analytics"
    JWT_SECRET_KEY = random_password.jwt_secret.result
  })
}

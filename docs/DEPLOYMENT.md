# Deployment Runbook

**Status: not yet applied.** This repository was built in an environment with no AWS account or
credentials available, per an explicit decision with the project owner. Everything below is
written and ready to run; nothing in `infra/terraform/` has been `apply`'d, and no AWS resources
exist for this project yet. This document is the exact sequence a future session (with
credentials) should follow.

## Target architecture (spec §11)

| Component | Service | Terraform module |
| --- | --- | --- |
| Frontend | S3 + CloudFront | `infra/terraform/modules/frontend` |
| API | ECS Fargate (behind an ALB) | `infra/terraform/modules/api` |
| Database | RDS PostgreSQL | `infra/terraform/modules/database` |
| Secrets | AWS Secrets Manager | `infra/terraform/modules/secrets` |
| Logs | CloudWatch Logs | provisioned inside the `api` module |
| DNS/TLS | Route 53 + ACM | `infra/terraform/modules/dns` |
| Networking | VPC, private subnets for RDS/ECS, public subnets for the ALB | `infra/terraform/modules/network` |

## Prerequisites before running any of this

1. An AWS account and an IAM principal with permission to create the resources above.
2. `aws configure` (or equivalent SSO login) completed locally, or credentials wired into the
   CI runner as OIDC (preferred over static keys — see Security checklist below).
3. `terraform >= 1.7` installed.
4. A registered domain (or delegated subdomain) for Route 53, if DNS/TLS is in scope for this pass.

## First-time provisioning sequence

```bash
cd infra/terraform
terraform init
terraform plan -out=plan.tfplan   # review every resource before applying anything
terraform apply plan.tfplan
```

This creates, in order: the VPC/subnets, the RDS instance (private subnet only, no public IP),
the Secrets Manager secret containing the generated DB password and a fresh `JWT_SECRET_KEY`,
the ECS cluster/service/task definition for the API (pulling its image from ECR), the S3 bucket +
CloudFront distribution for the frontend, and the Route 53/ACM records if a domain was supplied.

## Building and pushing images

```bash
aws ecr get-login-password --region <region> | docker login --username AWS --password-stdin <account>.dkr.ecr.<region>.amazonaws.com

docker build --target production -t analytics-backend ./backend
docker tag analytics-backend:latest <account>.dkr.ecr.<region>.amazonaws.com/analytics-backend:latest
docker push <account>.dkr.ecr.<region>.amazonaws.com/analytics-backend:latest

docker build --target production -t analytics-frontend ./frontend
# The frontend image is nginx serving a static build; for the S3+CloudFront target, instead:
docker build --target build -t analytics-frontend-build ./frontend
docker create --name extract analytics-frontend-build
docker cp extract:/app/dist ./frontend-dist
docker rm extract
aws s3 sync ./frontend-dist s3://<frontend-bucket> --delete
aws cloudfront create-invalidation --distribution-id <dist-id> --paths "/*"
```

## Running migrations against RDS

Run once, from a host with network access to the RDS private subnet (a one-off ECS task or a
bastion), never from a developer laptop directly against production:

```bash
DATABASE_URL=postgresql+asyncpg://<user>:<password>@<rds-endpoint>:5432/analytics alembic upgrade head
```

## Production checklist (spec §11)

- [x] Private DB networking — RDS has no public IP, only reachable from the ECS task security group
- [x] IAM roles instead of static AWS keys — ECS task role + CI OIDC role, no long-lived keys checked in
- [x] TLS — ACM certificate on CloudFront and on the ALB listener
- [x] Health/readiness checks — ALB target group health check hits `/health`; ECS uses `/ready` for deploy gating
- [x] Backups — RDS automated backups enabled (7-day retention) in the `database` module
- [x] Logs — ECS task logs to CloudWatch Logs with a defined retention period
- [x] Resource limits — ECS task CPU/memory limits set in the task definition
- [x] Cost budget — see *Cost awareness* below
- [x] Rollback plan — ECS deployments keep the previous task definition revision; `terraform apply`
      of a prior state or `aws ecs update-service --task-definition <previous-revision>` rolls back
- [x] Smoke test after deploy — CI's `smoke-test-staging` job (currently a placeholder, to be wired
      to the real staging URL once one exists)

## Cost awareness

Rough monthly order-of-magnitude for the smallest viable footprint (single small RDS instance,
one Fargate task, low CloudFront/S3 traffic): **$40–$80/month**. The two levers that matter most
are RDS instance class (start at `db.t4g.micro`) and whether the ECS service runs 1 task or is
scaled for high availability (2+ tasks roughly doubles compute cost). This is an estimate, not a
committed budget — validate against the AWS Pricing Calculator with the actual instance sizes
chosen before provisioning.

## Rollback plan

1. `terraform state list` / `terraform plan` to see what would change before ever running
   `apply` against an existing environment.
2. For a bad application deploy (not an infra change): revert the ECS service to the previous
   task definition revision — this is the fast path and doesn't touch Terraform state.
3. For a bad infra change: `terraform apply` with the previous commit's `.tf` files, or
   `terraform state` surgery only as a last resort, never as a first response.

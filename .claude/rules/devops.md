---
paths:
  - "**/Dockerfile*"
  - "**/docker-compose*.{yml,yaml}"
  - ".github/**"
  - ".gitlab-ci.yml"
  - "deploy/**"
  - "infra/**"
  - "ci/**"
---
# DevOps rules

- Pipelines: build → unit test → static analysis → dependency/secret scan → integration test → package → deploy to non-prod. Production deploy is manual-approval gated.
- Reproducible builds: pinned base images (digest or exact tag), lock files, cache keys from lock files.
- Docker: multi-stage, non-root user, `HEALTHCHECK`, `.dockerignore`, no secrets in layers or build args.
- CI secrets come from the CI secret store; never echo them; least-privilege tokens; pin third-party actions by SHA.
- Configuration by environment variables (12-factor); per-environment config in `config/environments/` without secrets.
- Every release has a tested rollback procedure, health checks, and monitoring/alerting defined before deployment.
- Never deploy to production automatically; never run `terraform apply`/`kubectl apply` against production without human approval.

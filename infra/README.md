# Infrastructure Layout

All deployment and operations infrastructure is grouped here:

- `docker-compose/` – compose stacks for local, hybrid, and web deployments.
- `cloudbuild/` – Google Cloud Build configurations for backend/frontend.
- `nginx/` – reverse proxy templates (moved from `config/nginx/` if desired).
- `terraform/` remains at repo root; consider moving to `infra/terraform/` in a follow-up.

Keep environment-specific secrets outside the repository; commit only reusable templates.

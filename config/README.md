# Configuration Directory

Centralizes configuration artifacts for auxiliary integrations and runtime services.

- `ai/` – ChatGPT / Claude action descriptors and other AI assistant configs.
- `cloudflare/` – Cloudflare Tunnel definitions.
- `nginx/` – Reverse proxy templates and site-specific Nginx configurations.

Keep environment-specific secrets outside the repository; check in only templates or safe defaults.

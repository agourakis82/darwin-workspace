# GCP Credentials (Not Tracked)

Place your Google Cloud service account key(s) in this directory to enable
BigQuery and Vertex AI integrations when running the Darwin stack locally or in
self-hosted mode. Files in this folder are ignored by git, so keep backups
elsewhere.

Recommended structure:

```
credentials/
  gcp-service-account.json   # referenced by GOOGLE_APPLICATION_CREDENTIALS
```

Adjust `GOOGLE_APPLICATION_CREDENTIALS` in `.env` if you use a different
filename.

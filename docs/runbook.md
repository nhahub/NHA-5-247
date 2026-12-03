# Runbook

## Start and operate

1. Keep the existing n8n container running; open `http://localhost:5678`.
2. Confirm AGY workflows are active and the exact existing credential names are present.
3. Submit a brief at `/form/client-brief`; use a fake company for a demo.
4. Watch the Telegram approval message. Open its link on the same machine, then approve or reject. Approval is required before publishing.
5. Use `/form/agency-status-page` for status lookup when the endpoint is healthy. The current status form returns a polite refusal for unknown email and a status summary for known email.
6. Run AGY-06 demo with POST `/webhook/agency-weekly-report` and body `{"test_mode":true,"client_id":"<active-client-id>"}`. In demo mode it sends only to `lead-test@example.com`.

## Deploy and export

- `scripts/deploy.ps1 -Inventory` is read-only.
- `scripts/deploy.ps1 -Deploy -Activate` imports only `AGY-*.json` files, creates/uses the `ai-agency` tag, and activates those AGY workflows.
- `scripts/export.ps1` retrieves only AGY workflows through the public API and writes sanitized workflow JSON to `workflows/`.
- The API key is taken from `$env:N8N_API_KEY` or root `.n8n-key`; neither is printed or included in exports.

## Backup and troubleshooting

- Use `scripts/backup.ps1` and `scripts/export.ps1` before editing. The ZIP excludes `.n8n-key`, `.env` files, `.git`, and secret-pattern files.
- Never delete containers, volumes, credentials, or non-AGY workflows. Do not edit `docker-compose.yml`.
- For a failed run, inspect the failed node and sanitized error in n8n Executions. AGY-99 sends a Telegram failure alert.
- If OpenRouter has no eligible zero-priced `:free` model, stop the LLM step. Do not buy credits or add billing.
- If Gmail sending fails, check the existing `Gmail SMTP` credential in the UI; do not replace or edit it without the owner.
- Local links only work on the machine running n8n. Do not expose the instance through a public tunnel without approval.


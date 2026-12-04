# Credentials Setup

## Existing n8n credentials

The project references the existing n8n credential names below. No credential was renamed, edited, or deleted.

| Project role | Existing n8n credential name | Status |
|---|---|---|
| OpenRouter | `OpenRouter Free` if present; otherwise `OpenRouter account` | Existing credential; OpenRouter is called only for a model whose ID ends `:free` and whose current price is zero |
| Groq fallback | `Groq account` | Existing free-tier credential |
| Gemini fallback | `Google Gemini(PaLM) Api account` | Existing free-tier credential |
| Telegram alerts and publishing | `Telegram account` | Existing credential; outbound only |
| Email SMTP | `SMTP account` | Existing credential in the current instance; referenced by AGY-04 |
| Lead reply tracking | `Gmail account` | Reads campaign replies and sends a getting-started email. The credential must be connected to the mailbox that receives replies to the lead emails. |

## Cloudflare image generation

1. In Cloudflare, open **Workers AI → Use REST API**. Copy the account ID and create a Workers AI API token with the provided template. [Cloudflare REST API setup](https://developers.cloudflare.com/workers-ai/get-started/rest-api/)
2. In the AGY-03 workflow, open **Generate Cloudflare Image**. Replace `YOUR_ACCOUNT_ID` in the URL with your account ID.
3. Under **Generic Credential Type → Bearer Auth**, create or select an n8n credential containing the token. Paste only the token into its **Bearer Token** field. Save the credential and publish the configured workflow.

The request uses Lucid Origin at 512 × 512 and 20 steps. Use the same Telegram bot credential for the preview and channel publication because the preview file ID belongs to that bot.

## Telegram readiness

The Telegram error alert passed after the user sent `/start` to [marketingautomationagencybot](https://t.me/marketingautomationagencybot). AGY-99 completed successfully, and the test-only AGY-98 workflow is inactive. Approval uses the AGY-03 Wait form; Telegram is not polled.

## Email safety

For the configured test workflow, use sender `agency@example.com` and test recipient `lead-test@example.com` only. Do not include real lead lists in test requests. All campaign emails have a signed unsubscribe link. Reply tracking matches only known lead sender addresses and does not save unrelated email bodies.

## Deployment key

`scripts/deploy.ps1` uses `$env:N8N_API_KEY` when set. If it is empty, the script reads the one-line key from the root `.n8n-key` file. It does not write the key to workflow JSON or documentation.

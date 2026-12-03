# Workflow catalog

| Workflow | Purpose and key behavior | Current n8n ID |
|---|---|---|
| AGY-00 LLM Gateway | Runtime zero-price check for OpenRouter `:free`, then Groq and Gemini fallback; validates structured JSON. | `AQ1a4M5yvI8pcBac` |
| AGY-01 Client Intake & Router | Validates/upserts client, creates task, calls writer and QA synchronously, starts AGY-03 approvals fire-and-forget. | `Uq10mfypvwlpXspK` |
| AGY-02 Content Writer Agent | Builds structured content and saves Draft rows; rewrite mode targets failed items only. | `jLKJdLV03cVr0FRO` |
| AGY-03 Approval & Social Publishing | AGY-00 writes the visual prompt. Cloudflare Lucid Origin generates a 512 × 512 photo at 20 steps. Telegram delivers the preview and approval link, then publishes the approved photo using the preview’s file ID. Rejection requests one rewrite. | `KhZJfDS6TTQLje3k` |
| WF3 Visual Creator and Publishing | Standalone Member 3 workflow using Google Sheets (`Content`, `Clients`), Groq LLM image prompt generator, Pollinations.ai image builder, and Telegram approval with channel photo publish. | Imported file |
| AGY-04 Email & Lead Generation | Lead capture, scoring, SMTP welcome, up to two follow-ups, and signed unsubscribe. Before each follow-up, the workflow checks both the saved lead status and Gmail. It skips the follow-up if it sees a reply or cannot verify the inbox. | `dRsIHnkxygMlvtBs` |
| AGY-09 Gmail Lead Replies | Checks campaign replies every five minutes and retries failed Gmail reads. Matches both sender and lead reference, marks replies, and uses SMTP for the one-time `START` or `ابدأ` response. Poll failures are isolated from the shared Telegram error workflow. | `AGY09LeadReplies` |
| AGY-05 QA Check Agent | Runs QA and up to two rewrite rounds; alerts if any item remains failed. | `cmrT3lBqAqZ9BSIN` |
| AGY-05b QA Round | Helper that assesses and persists an item batch. | `HR9VwVBYxuNA9uXU` |
| AGY-06 Weekly Report | Monday 09:00 Africa/Cairo schedule and demo webhook; aggregates seven-day metrics, saves report, emails and sends Telegram notice. Demo mode limits to one selected client and the approved safe mailbox; production batches cap at five clients. | `vFvP1qWyLzbDigL7` |
| AGY-07 Client Status Page | Form Trigger with Form Ending completion page; unknown email receives a polite refusal, known email receives recent tasks and content counts. Both TC-19 paths passed. | `UhR2xRma1AoxpAXs` |
| AGY-99 Error Handler | Updates task failure state and sends Telegram alert. | `0alyxkcoCxrvOyQ3` |

AGY-98 is a test-only harness and is inactive. Temporary test webhooks were removed from the deployed workflows after their tests. AGY-03b and AGY-08 are not deployed. No non-AGY workflow was changed.

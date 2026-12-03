# Speaker notes

Each member has about one minute. Keep the demo data fake and show no secrets.

## Member 1 — Intake and integration (about 1 minute)
“Our project starts with a client brief. AGY-01 checks the required fields before creating any records. A valid brief creates or updates a client row and creates a task row. Then the workflow calls the writer and QA in order. After QA passes, it starts approval without keeping the intake form open. We use a fake company for this demonstration. If a workflow fails, AGY-99 can send an alert to Telegram and mark the related task failed. This lets us follow the request from the first form to its current task status.”

## Member 2 — Free AI gateway and content (about 1 minute)
“AGY-02 creates a structured package of text: a blog item, platform captions, ad copy, keywords, and image prompts. The AI call goes through AGY-00. Before OpenRouter is used, the gateway checks that the model ID ends in `:free` and that its price is zero. If that is unavailable, the order is Groq Free and then Gemini Free. The workflow does not enable billing or use a paid model. We keep calls low by asking for one package at a time and asking QA to review the batch.”

## Member 3 — QA, approval, and publishing (about 1 minute)
“AGY-05 checks simple rules first, including banned words, empty text, and length. Then it can ask the gateway to review the batch. Failed items alone are rewritten, with a retry limit. Passing items move to AGY-03. The approver receives a local n8n form link in Telegram. Only an Approve decision publishes the post, and the workflow checks status to avoid publishing twice. Images are disabled, so the channel post is text-only. Other social platforms are simulated.”

## Member 4 — Leads and email (about 1 minute)
“AGY-04 captures a lead, scores its interest, sends a welcome email, and records the event in `email_log`. Emails include a signed unsubscribe link. Before a follow-up, the workflow checks whether the lead unsubscribed or replied. Our demo uses fake names and sends only to our own safe mailbox. The follow-up wait is two minutes in demo mode and two days in production mode. We unsubscribe during the demo so no later follow-up is sent.”

## Member 5 — Reporting, status, and limits (about 1 minute)
“AGY-06 reads the agency tables and calculates seven-day numbers, then saves a report and sends it by email and Telegram. We found and corrected a counting multiplier caused by chained table reads; the corrected run reads each table once and deduplicates by row ID. For the example client, the tables show nine posts, one published post, one cold lead, and four sent email rows. AGY-07 shows a status summary for known clients and a polite refusal for unknown email. All URLs are local to this computer, and there is no external image API.”

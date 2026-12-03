# Pre-demo checklist

- [ ] The existing Docker container is running; do not recreate it or remove volumes.
- [ ] `http://localhost:5679` opens in the demo browser.
- [ ] Run `scripts/health-check.ps1`; all production AGY workflows are active and AGY-98 remains inactive.
- [ ] Client Brief, Lead Form, and Status Page routes respond at the exact localhost URLs in README.
- [ ] Credentials exist by name in n8n: Telegram Agency Bot, Gmail SMTP, Gmail IMAP, and the configured free LLM credentials. Do not display credential values.
- [ ] Before any LLM call, AGY-00 verifies a zero price and an OpenRouter model ID ending in `:free`; fallback order is Groq then Gemini. If free pricing is not verified, stop.
- [ ] `IMAGE_MODE=none`; there is no external image API. A text-only Telegram post is expected.
- [ ] AGY-04 is in demo mode with two-minute follow-up waits. Confirm the first welcome email goes only to `lead-test@example.com`; unsubscribe immediately in the demo.
- [ ] The public Telegram channel is `@ai_agency_demo_2026` and the bot has permission to post.
- [ ] Approval, unsubscribe, and status-page links use `http://localhost:5679` and open on the same machine that runs n8n.
- [ ] Keep the report demo in safe mode for one client; it routes test delivery to the approved mailbox.
- [ ] Keep each test email run to five sends or fewer; use fake lead names only.
- [ ] Have a backup video and a backup copy of the project folder/ZIP ready.
- [ ] The backup excludes `.n8n-key`, `.env` files, `.git`, and secret-pattern files. Never copy `.n8n-key` into the presentation computer or archive.
- [ ] Do not activate AGY-98 or use a paid API, paid model, credit, or payment method.

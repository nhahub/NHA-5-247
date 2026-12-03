# Examiner Q&A preparation

1. **Why use n8n?** It lets the team see and operate the workflow graph, integrate forms and messaging, and keep each member's contribution modular.
2. **How do workflows share information?** n8n Data Tables store clients, tasks, content, leads, email events, and reports. Stable IDs connect related rows.
3. **How is zero cost enforced?** The deployment uses the existing self-hosted n8n container, built-in Data Tables, Telegram, and Gmail's existing free usage. AGY-00 checks live model pricing and refuses OpenRouter models unless the ID ends with `:free` and both prices are zero. No billing or payment method is enabled.
4. **What if every LLM provider fails?** The workflow reports a clean failure and AGY-99 can notify the team. It does not switch to a paid provider.
5. **How does the fallback chain work?** OpenRouter zero-priced `:free` models first, then the existing Groq Free credential, then Gemini Free. The workflow limits calls and does not retry indefinitely.
6. **How are credentials protected?** Credentials are created and maintained in the n8n UI. Workflow JSON stores credential references only. The local API key is git-ignored and excluded from backup/export.
7. **Why is approval required?** Generated content can be wrong or off-brand. A human must approve each post before Telegram publishing.
8. **How do you prevent a double publish?** AGY-03 checks that the row is still pending before claiming it, then saves the published status and URL. A second submission cannot publish a row that has already moved out of pending state.
9. **What happens when a content draft fails QA?** QA saves its notes and sends only failed items to the writer for rewrite, up to the configured retry limit. Persistent failures remain failed and generate an alert.
10. **How does unsubscribe work?** Each email has a signed local unsubscribe link. The signature binds the link to a lead, and AGY-04 checks the unsubscribe status before a later send.
11. **How is reply tracking scoped?** The IMAP trigger uses the agency mailbox, but only recognized sender addresses associated with known leads count as replies. Unrelated message bodies are not stored as lead replies.
12. **Why are posts text-only?** External image APIs could create cost risk. `IMAGE_MODE=none` is the safe default, and the prompt is saved for a future local image option.
13. **Why are LinkedIn, Facebook, and X simulated?** Their API access can require review, approval, or paid tiers. The project uses the verified free Telegram channel for live publishing.
14. **What are the localhost link limits?** Approval, unsubscribe, and status links point to `http://localhost:5679` and work on the machine running n8n. A public tunnel would need explicit approval and a security review.
15. **How could the project scale?** Add batching, deduplication, client-level rate limits, monitoring, and carefully approved integrations. Keep the same client/task IDs and review cost and privacy before adding services.

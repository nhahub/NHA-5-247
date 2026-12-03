# Presentation slides outline

## Slide 1 — AI Content & Marketing Automation Agency
- Graduation project, five workflow owners, n8n-based automation.
- One-sentence story: brief → checked content → human approval → channel post → lead follow-up → weekly report.

## Slide 2 — The problem
- Small teams repeat content drafting, QA, approvals, lead follow-up, and reporting by hand.
- Work is spread across tools, making status and ownership hard to see.
- Automated output still needs review and safe sending rules.

## Slide 3 — The solution
- A single n8n agency pipeline with reusable workflows and Data Tables.
- One human approval step before publishing.
- Clear email logging, unsubscribe, client status lookup, and error alerting.

## Slide 4 — Architecture
```mermaid
flowchart TD
    Brief[Client brief] --> Intake[AGY-01 intake]
    Intake --> Writer[AGY-02 writer]
    Writer --> QA[AGY-05 QA]
    QA --> Approval[AGY-03 approval]
    Approval --> Telegram[Telegram channel]
    Lead[Lead form] --> Email[AGY-04 email]
    Intake --> Tables[(Data Tables)]
    Email --> Tables
    Report[AGY-06 report] --> Tables
    Status[AGY-07 status page] --> Tables
    Writer --> Gateway[AGY-00 free LLM gateway]
    QA --> Gateway
    Alert[AGY-99 error handler] --> Telegram
```
- Existing self-hosted n8n at `http://localhost:5679`; Data Tables are the project store.

## Slide 5 — Member 1: intake and routing
- AGY-01 validates and upserts a client, creates a task, and starts writer and QA.
- Demo: submit a fake brief; show the task and created content.

## Slide 6 — Member 2: LLM gateway and content writer
- AGY-00 checks runtime pricing; AGY-02 asks for one structured content package.
- OpenRouter zero-price `:free` only, then Groq, then Gemini; no paid fallback.
- Demo: show tone-specific copy, saved `image_prompt`, and provider result without exposing keys.

## Slide 7 — Member 3: approval and publishing
- AGY-03 sends a local Wait form link through Telegram and waits up to 24 hours.
- Approve publishes text once to `@ai_agency_demo_2026`; Reject stores feedback and requests one rewrite.
- Demo: open the local approval link and show the final content status.

## Slide 8 — Member 4: leads and email
- AGY-04 scores the lead, sends a welcome email, logs messages, and checks unsubscribe/reply state before follow-ups.
- Demo: use a fake lead and the safe test mailbox; unsubscribe before follow-up.

## Slide 9 — Member 5: QA, reporting, and status
- AGY-05 applies deterministic rules then batch QA; retries only failures within the configured limit.
- AGY-06 calculates seven-day table metrics and saves the report. AGY-07 shows known-client status and refuses unknown email.
- Demo: show the corrected metrics, report row, and both status-page outcomes.

## Slide 10 — Test results
- TC-01–TC-20 are documented in `docs/test-results.md`; prior phase evidence passed, with final AGY-06 regression re-run after its correction.
- Verified seven-day figures for client `CL-13XKLW6`: 9 posts created; 1 approved; 1 published; 0 rejected; 1 cold lead; 4 emails sent; 0 replied.
- The earlier 54 / 966 / 19,320 report was corrected; row multiplication came from chained table reads processing each prior row.

## Slide 11 — Live demo and current limits
- Brief form → content and QA → approval link → Telegram post → fake lead and welcome email → unsubscribe → report → status page → error alert.
- Text-only images (`IMAGE_MODE=none`); no external image API.
- LinkedIn, Facebook, and X are simulated; localhost links work only on the n8n machine.

## Slide 12 — Future work
- Optional Telegram buttons through a public HTTPS tunnel, only after user approval.
- Real image generation with a free local model after a zero-cost test.
- More publishing platforms after free API access and approvals are confirmed.

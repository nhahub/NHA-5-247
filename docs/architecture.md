# Architecture

```mermaid
flowchart TD
    Client[Client] --> Form[AGY-01 Intake]
    Form --> Writer[AGY-02 Writer]
    Writer --> QA[AGY-05 QA]
    QA --> Approval[AGY-03 Approval and Publishing]
    Approval --> Telegram[Telegram sends only]
    Lead[Lead] --> Email[AGY-04 Email and Leads]
    Report[AGY-06 Weekly Report] --> Tables[(n8n Data Tables)]
    Status[AGY-07 Status Page] --> Tables
    Writer --> Gateway[AGY-00 Free LLM Gateway]
    QA --> Gateway
    Email --> Gateway
    Report --> Gateway
    Gateway --> Providers[OpenRouter free then Groq then Gemini]
    Error[AGY-99 Error Handler] --> Telegram
```

AGY-01 waits for content writing and QA, then starts AGY-03 for each passing item without waiting for a human approval. AGY-03 sends a form link via Telegram and waits up to 24 hours. On approval it publishes text to `@ai_agency_demo_2026`; images are optional and disabled. Telegram update polling and inline buttons are not used because the bot token stays credential-only and localhost callbacks are not safely reachable. A public tunnel is an optional later upgrade and needs user approval.

All local links use `http://localhost:5678` (host port 5678 maps to container port 5678). Links only work on the computer running n8n. LinkedIn, Facebook, and X are simulated.

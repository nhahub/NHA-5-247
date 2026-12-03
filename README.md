# Agency Flow

**DEPI · AI Automation by N8N**

Agency Flow is a self-hosted marketing automation project for small agencies and local businesses. An Arabic client portal collects campaign briefs and lead enquiries. n8n coordinates content drafting, quality checks, human approval, publishing, lead follow-ups, and weekly reporting.

## Features

- **Client intake and tracking.** Clients submit a campaign brief and use their registered email and task ID to check progress, previews, and published links.
- **Content and image generation.** An AI gateway drafts campaign copy. Quality checks can send individual items back for revision. Cloudflare Workers AI generates 512 × 512 images.
- **Approval and publishing.** An agency reviewer checks the copy and image in a local approval form. Approved posts publish to Telegram.
- **Lead management.** The lead workflow scores enquiries, sends welcome emails, and handles follow-ups and unsubscribe requests. A separate Gmail workflow polls for replies every five minutes. Follow-ups are skipped when the workflow cannot verify the inbox.
- **Weekly reporting.** Workflows aggregate saved content and lead activity and send a summary by email.

## How it works

```mermaid
flowchart LR
    Portal[Client portal] --> Intake[Brief intake]
    Intake --> Writer[AI drafting and QA]
    Writer --> Visual[Image generation]
    Visual --> Review[Human approval]
    Review --> Publish[Telegram publishing]
    Portal --> Leads[Lead capture and SMTP email]
    Gmail[Gmail reply checker] --> Leads
    Publish --> Tables[(n8n Data Tables)]
    Leads --> Tables
    Tables --> Status[Client status and weekly reports]
```

## Tech stack

| Layer | Technology |
| --- | --- |
| Client portal | HTML, CSS, JavaScript |
| Automation and deployment | n8n, Docker |
| Storage | n8n Data Tables |
| Text generation | OpenRouter, with Groq and Gemini fallbacks |
| Image generation | Cloudflare Workers AI |
| Publishing and notifications | Telegram |
| Email | SMTP for sending, Gmail for reply tracking |

## Repository layout

| Directory | Contents |
| --- | --- |
| [`client-portal/`](client-portal) | Arabic portal source and FAQ interface |
| [`workflows/`](workflows) | n8n workflow exports |
| [`scripts/`](scripts) | Deployment, export, backup, and health-check helpers |
| [`tests/`](tests) | Synthetic test inputs |
| [`docs/`](docs) | Architecture, data model, workflow catalog, and setup guides |

## Team

| Member | Role |
| --- | --- |
| Mustafa Othman | Team lead, portal, intake, visuals, publishing, and integration |
| Omar Nasser | Content writing |
| Sama Gomail | Email marketing |
| Andrew Aziz | Quality assurance and analytics |

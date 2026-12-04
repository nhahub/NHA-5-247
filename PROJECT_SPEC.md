# AI Content & Marketing Automation Agency — Build Specification

> **Audience:** Codex (the AI coding agent that will build every workflow) and the 5 team members.
> **Goal:** A client submits a brief. The system automatically produces content, visuals, publishing, email campaigns, and weekly reports. Everything runs inside **n8n**.
> **Cost:** **$0.** No paid service, no credit card, no paid tier.

---

## 0. Read This First — Rules for Codex

These rules override anything else in this file if there is a conflict.

1. **Use the existing n8n container. Do NOT create a new one.**
   - Image: `n8nio/n8n:2.41.7`
   - Compose project: `ai-automation` (folder `C:\AI-Automation`)
   - Editor URL: `http://localhost:5679` (host port `5679` → container port `5678`)
   - Find the container with: `docker ps --filter "ancestor=n8nio/n8n:2.41.7"`
2. **Never** run: `docker compose down -v`, `docker volume rm`, `docker system prune`, or anything that deletes volumes. Never edit `docker-compose.yml` or recreate the container without asking the user first.
3. **Never modify, rename, or delete workflows that do not start with `AGY-`.** The instance may hold other projects.
4. **Zero cost, strictly.** Before using any service, confirm it has a free tier that needs no payment method. If unsure, ask the user. See [Section 3](#3-zero-cost-stack).
5. **No secrets in files.** API keys and tokens live only in **n8n Credentials** (created by the user in the UI). Never hardcode them in workflow JSON, never commit them, never print them.
6. **Do not use `$env` in nodes.** n8n 2.x blocks environment-variable access in nodes by default. Use Credentials.
7. **Do not use the Execute Command or Python Code nodes.** They are disabled or unreliable in n8n 2.x. Use JavaScript Code nodes only.
8. **Do not guess node parameters.** Read the n8n API docs at `http://localhost:5679/api/v1/docs` and export one real node of each type from the UI if you are unsure of the JSON shape. n8n 2.x node versions change.
9. **Build in the phases of [Section 9](#9-build-order-phases).** After each workflow, run its tests and report results before moving on.
10. **Ask the user** when a credential is missing. Give them the exact credential name from [Section 4.4](#44-credentials-the-user-creates-in-the-n8n-ui).

---

## 1. Project Overview

| Item | Value |
|---|---|
| Project name | AI Content & Marketing Automation Agency |
| Platform | n8n (self-hosted, Docker, community edition) |
| Team | 5 members, one workflow owner each |
| Integration | Lead connects all workflows through **Execute Workflow** and **Webhooks** |
| LLMs | Free models: OpenRouter (`:free`), with Groq and Gemini free tiers as fallback |
| Storage | n8n **Data Tables** (built in, free, no OAuth). Google Sheets is an optional mirror |
| Messaging | Telegram Bot (free) and Gmail via SMTP App Password (free) |

### 1.1 End-to-end story (the demo)

1. A client fills in the **Brief Form** (company, industry, tone, audience, goal, platforms).
2. The brief is saved and a task is created.
3. The **Content Writer** produces a blog post, captions, ad copy, SEO keywords, and hashtags.
4. The **QA agent** checks grammar, tone, and banned words.
5. The **Visual Creator** keeps each image prompt and may create an optional local card; text-only posts are normal.
6. A human **approves or rejects** using the local n8n approval form linked in an outbound Telegram message.
7. Approved posts are **published or scheduled** (Telegram channel).
8. A lead fills the **Lead Form**. The **Email agent** scores the lead (hot, warm, cold) and sends a personalized welcome email, then follow-ups.
9. Every week, a **report** with an AI-written summary is sent to the client.
10. If any workflow fails, the lead gets an **alert** in Telegram.

---

## 2. Architecture

```mermaid
flowchart TD
    C[Client] -->|Brief Form| W1[AGY-01 Intake & Router]
    W1 -->|save| DT[(Data Tables)]
    W1 -->|waits for content + QA| W2[AGY-02 Writer]
    W2 --> DT
    W2 --> W5[AGY-05 QA]
    W5 -->|pass| W3[AGY-03 Approval & Publishing]
    W5 -->|fail, max 2 retries| W2
    W3 -->|approval form link + alerts| TG[Telegram sends only]
    W3 -->|Approve: text post| CH[Telegram Channel]
    W3 -->|persist decision/status| DT
    L[Lead] -->|Lead Form| W4[AGY-04 Email & Leads]
    W1 -->|campaign request| W4
    W4 -->|SMTP| M[Gmail SMTP]
    W6[AGY-06 Weekly Report] -->|read| DT
    W7[AGY-07 Status Page] -->|read| DT
    W2 & W3 & W4 & W5 & W6 -.->|LLM calls| W0[AGY-00 LLM Gateway]
    W0 --> OR[OpenRouter free → Groq → Gemini]
    ERR[AGY-99 Error Handler] -.->|alert| TG
```
### 2.1 Workflow list and owners

| ID | Workflow name in n8n | Owner | Type |
|---|---|---|---|
| AGY-00 | `AGY-00 LLM Gateway` | Member 2 (shared utility) | Sub-workflow |
| AGY-01 | `AGY-01 Client Intake & Router` | Member 1 | Form trigger + router |
| AGY-02 | `AGY-02 Content Writer` | Member 2 | Sub-workflow |
| AGY-03 | `AGY-03 Approval & Social Publishing` | Member 3 | Sub-workflow |
| AGY-04 | `AGY-04 Email & Leads` | Member 4 | Form/webhook + sub-workflows |
| AGY-05 | `AGY-05 QA Check` | Member 5 | Sub-workflow |
| AGY-06 | `AGY-06 Weekly Report` | Member 5 | Schedule + manual trigger |
| AGY-07 | `AGY-07 Client Status Page` | Member 5 | Chat Trigger if locally usable; otherwise Form Trigger |
| AGY-99 | `AGY-99 Error Handler` | Member 1 | Error Trigger |

All workflows get the tag `ai-agency`.

### 2.2 Networking decision (important)

Telegram is used only for outbound messages through the native Telegram node: alerts, approval-link messages, rewrite notices, and channel publishing. The project does not read Telegram updates or use Telegram buttons because the bot token must remain inside the n8n Telegram credential and a Telegram callback cannot reach this local n8n instance safely.

- AGY-03 uses the Wait node's **On Form Submitted** mode with Decision (Approve/Reject) and optional Feedback fields. It sends the approver the form URL before waiting, then resumes on the submitted decision.
- n8n is opened at `http://localhost:5679` (host port 5679 maps to container port 5678). Any generated approval, unsubscribe, or status-page link must use `http://localhost:5679`; replace `:5678` with `:5679` if the generated URL contains the container port.
- Telegram did not expose a clickable URL entity for the tested local approval-link formats. Messages therefore include the URL as a plain copy-paste line.
- A localhost link opens on the same computer running the browser. For remote approvers, the user must approve a public tunnel first.
- **Optional later upgrade:** real Telegram approval buttons through a public HTTPS tunnel, only with user approval. The local-only form design remains the default.

---
## 3. Zero-Cost Stack

| Need | Chosen service | Cost | Notes |
|---|---|---|---|
| Automation | n8n community (existing container) | $0 | Already running |
| LLM (primary) | OpenRouter models ending in `:free` | $0 | See [3.1](#31-llm-rules) |
| LLM (fallback 1) | Groq free tier | $0 | Free API key, rate limited |
| LLM (fallback 2) | Google AI Studio (Gemini) free tier | $0 | Free API key |
| Storage | n8n Data Tables | $0 | No OAuth. Optional Google Sheets mirror |
| Images | Optional local-only enhancement; disabled in this deployment | $0 | `IMAGE_MODE=none`; do not run Edit Image. No external image API is used because of cost risk. Text-only posts are normal and `image_prompt` is retained. |
| Email sending | Gmail **SMTP + App Password** | $0 | Needs 2-step verification. No OAuth expiry |
| Reply tracking | IMAP Email Trigger (same App Password) | $0 | |
| Chat and approvals | Telegram Bot API | $0 | Create bot with @BotFather |
| Publishing | Telegram Channel | $0 | Facebook/LinkedIn/X need app review or paid API tiers: **optional, simulated only** |
| Diagrams | Mermaid (in Markdown) | $0 | |
| Slides | Google Slides or PowerPoint the team already has | $0 | |

> **Why not Google Sheets / Gmail OAuth?** A Google OAuth app left in "Testing" mode expires its refresh token after 7 days. That would break the demo. Data Tables and SMTP avoid the problem.

### 3.1 LLM rules

- OpenRouter free models have **tight limits** (about 20 requests/minute and about 50 requests/day without purchased credits). **Do not buy credits.** Verify the current limits on the OpenRouter docs.
- Design for **few calls**:
  - One call builds the whole content package (blog + captions + ad copy + keywords + hashtags + image prompts) as **one structured JSON**.
  - Target: **8 LLM calls or fewer per brief.**
  - Cache results. Never regenerate content that already exists for a `content_id`.
- All LLM calls go through **`AGY-00 LLM Gateway`**:
  - Input: `{ system, prompt, schema?, temperature?, model_hint? }`
  - Tries OpenRouter free model A → free model B → Groq → Gemini.
  - Retries on 429/5xx with back-off (use node setting *Retry On Fail*, plus a fallback branch).
  - Output: `{ ok, text, json, model_used, error? }`
  - Validates JSON output. If invalid, one repair retry, then fail cleanly.
- **Do not hardcode model names forever.** Free models change often. Fetch the list from `https://openrouter.ai/api/v1/models`, keep only models whose pricing is `0`, and store the chosen names in one place (a Set node at the top of AGY-00).

---

## 4. Shared Foundations (Member 1 builds these first)

### 4.1 Data Tables

Create these in n8n (Data Tables). Column types: string unless noted.

**`clients`**

| Column | Notes |
|---|---|
| `client_id` | e.g. `CL-0001` |
| `company`, `industry`, `tone`, `audience`, `goal` | From the form |
| `platforms` | Comma list: `telegram,linkedin,facebook,instagram,x` |
| `contact_email`, `telegram_chat_id` | For reports and alerts |
| `brand_keywords`, `banned_words` | Comma lists (used by QA and Writer) |
| `status` | `active` / `paused` |
| `created_at` | datetime |

**`tasks`**

| Column | Notes |
|---|---|
| `task_id` | e.g. `TK-20260101-001` |
| `client_id` | |
| `type` | `content` / `campaign` / `report` |
| `status` | `queued` → `running` → `done` / `failed` |
| `current_step` | e.g. `content_writer` |
| `error` | Error message if failed |
| `started_at`, `finished_at` | datetime |

**`content_calendar`**

| Column | Notes |
|---|---|
| `content_id` | e.g. `CT-0001` |
| `client_id`, `task_id` | |
| `platform` | `blog` / `linkedin` / `facebook` / `instagram` / `telegram` / `ad` |
| `title`, `body`, `hashtags`, `seo_keywords` | |
| `image_prompt`, `image_url` | |
| `qa_score` (number), `qa_notes` | |
| `status` | See lifecycle below |
| `scheduled_at`, `published_at`, `post_url` | |

**Content status lifecycle (strict):**
`Draft` → `QA_Passed` / `QA_Failed` → `Pending_Approval` → `Approved` / `Rejected` → `Scheduled` → `Published`

**`leads`**

| Column | Notes |
|---|---|
| `lead_id`, `client_id` | |
| `name`, `email`, `company`, `message`, `source` | |
| `score` | `hot` / `warm` / `cold` |
| `score_reason` | One sentence |
| `status` | `new` / `contacted` / `replied` / `unsubscribed` |
| `unsubscribed` | boolean |
| `created_at` | datetime |

**`email_log`**: `email_id`, `lead_id`, `client_id`, `type` (`welcome` / `followup_1` / `followup_2` / `newsletter`), `subject`, `status` (`sent` / `failed` / `replied`), `sent_at`

**`reports`**: `report_id`, `client_id`, `week`, `metrics_json`, `summary`, `sent_at`

### 4.2 Message contract between workflows

Every call between workflows uses the same envelope, so any member can plug in without surprises:

```json
{
  "task_id": "TK-20260101-001",
  "client_id": "CL-0001",
  "brief": {
    "company": "",
    "industry": "",
    "tone": "",
    "audience": "",
    "goal": "",
    "platforms": ["telegram", "linkedin"],
    "brand_keywords": [],
    "banned_words": []
  },
  "payload": {},
  "meta": { "attempt": 1, "source_workflow": "AGY-01" }
}
```

Every sub-workflow returns:

```json
{ "ok": true, "task_id": "TK-...", "payload": {}, "error": null }
```

On failure: `ok: false` and a clear `error` string. Sub-workflows **never throw silently**.

### 4.3 Conventions

- **Naming:** workflows `AGY-NN Name`. Nodes use clear verbs: `Validate Brief`, `Save Client`, `Call Content Writer`. No default names like `Code1`.
- **Sticky notes:** each workflow starts with a sticky note: purpose, owner, inputs, outputs.
- **IDs:** generated in a Code node, never random UUID-only. Keep them readable.
- **Sub-workflow calls:** use *Execute Workflow* (source: database). Use "wait for completion" for sequential steps. Use fire-and-forget for the approval step so the parent never blocks for hours.
- **Error handling:** every workflow sets *Settings → Error Workflow* = `AGY-99 Error Handler`. Risky nodes (HTTP, LLM) use *Retry On Fail* (3 tries, wait 3–5 s).
- **Time zone:** set per workflow to `Africa/Cairo`.
- **Language:** support English and Arabic content. If `brief.language` = `ar`, the Writer produces Arabic output.

### 4.4 Credentials the user creates in the n8n UI

Codex must reference these **exact names** and ask the user to create any that are missing.

| Credential name | Type | What the user needs |
|---|---|---|
| `OpenRouter Free` | OpenRouter API | Free API key from openrouter.ai |
| `Groq Free` | Groq API | Free key from console.groq.com |
| `Gemini Free` | Google Gemini (PaLM) API | Free key from Google AI Studio |
| `Telegram Agency Bot` | Telegram API | Token from @BotFather |
| `Gmail SMTP` | SMTP | `smtp.gmail.com`, port 465 (SSL), user = Gmail, password = **App Password** |
| `Gmail IMAP` | IMAP | `imap.gmail.com`, port 993, same App Password |

Also needed (not credentials, but Codex will ask): the **Telegram chat ID** of the lead and of a test client, and the **channel username** for publishing (bot must be admin of the channel).

---

## 5. Workflow Specifications

### AGY-00 — LLM Gateway (shared utility)

**Trigger:** Execute Workflow Trigger.
**Does:** the fallback chain in [3.1](#31-llm-rules).
**Done when:** a test call with a JSON schema returns valid JSON from at least one provider, and a forced 429 on provider A falls through to provider B.

---

### AGY-01 — Client Intake & Router (Member 1: Project Lead)

**Trigger:** n8n **Form Trigger** named "Client Brief".

**Form fields:** company name, industry, contact email, tone (dropdown: professional, friendly, bold, luxury, playful), target audience, goal (dropdown: awareness, leads, sales, engagement), platforms (checkboxes), language (English/Arabic), brand keywords (optional), banned words (optional), Telegram chat ID (optional).

**Steps:**
1. **Validate Brief** (Code): required fields, email format, at least one platform. On failure, return a friendly form error.
2. **Upsert Client** in `clients` (match by `contact_email`).
3. **Create Task** in `tasks` (`queued`).
4. **Router** (Switch on `goal` and `platforms`) → build the envelope ([4.2](#42-message-contract-between-workflows)).
5. Execute **AGY-02** (wait). If `ok`, execute **AGY-05** (wait). If QA passes, execute **AGY-03** (fire-and-forget).
6. In parallel, if the goal is `leads`, execute **AGY-04** in "campaign" mode to prepare the newsletter draft.
7. Update `tasks.current_step` after each step. Send a Telegram message "Brief received, working on it" to the lead.
8. Show the Form completion message: "Thanks! Your task ID is TK-…".

**Also owns:**

- **AGY-99 Error Handler:** Error Trigger → writes `tasks.status = failed` and `tasks.error` → Telegram alert with workflow name, failed node, error message, and execution link.
- Final integration, the end-to-end test, and the live demo.

**Acceptance criteria:**
- Submitting the form creates 1 client, 1 task, and ≥ 3 draft rows in `content_calendar` without manual steps.
- Breaking any sub-workflow on purpose triggers a Telegram alert within 1 minute.

---

### AGY-02 — Content Writer Agent (Member 2)

**Trigger:** Execute Workflow Trigger (envelope in).

**Steps:**
1. Build the **brand-voice system prompt** from `tone`, `audience`, `industry`, `goal`, `brand_keywords`, `banned_words`, `language`.
2. Call **AGY-00** once, requesting **structured JSON**:

```json
{
  "blog": { "title": "", "outline": [], "body": "", "meta_description": "" },
  "posts": [
    { "platform": "linkedin", "text": "", "hashtags": [], "image_prompt": "" }
  ],
  "ad_copy": [ { "headline": "", "body": "", "cta": "" } ],
  "seo_keywords": [],
  "hashtags": []
}
```

3. **Validate** the JSON (Code node). Remove any banned word. Cap lengths per platform (LinkedIn ≤ 3000, Instagram ≤ 2200, X ≤ 280, Facebook ≤ 500 chars suggested).
4. Write one row per item to `content_calendar` with status **`Draft`**.
5. Return the list of `content_id`s in `payload`.

**Rewrite mode:** if `meta.attempt > 1`, the input includes `qa_notes`. Rewrite only the failed items.

**Acceptance criteria:** valid JSON on every run, brand tone is visibly different for two different clients, no banned words, rows saved as `Draft`.

---

### AGY-03 - Approval & Social Publishing (Member 3)

**Trigger:** Execute Workflow Trigger with one `content_id` whose status is `QA_Passed`.

**Configuration:** `IMAGE_MODE=none` for this deployment. Do not execute Edit Image or call any external image API. Preserve `image_prompt` in `content_calendar` for later.

**Steps (one item per run):**
1. Load the matching `content_calendar` row. If its status is not `QA_Passed`, stop without sending or publishing.
2. Set `image_url` empty and status `Pending_Approval`.
3. Build an approval message containing the post text, `content_id`, and the Wait node resume form URL, with `:5678` replaced by `:5679`. Send it through the native Telegram node. Try an HTML link and a raw URL; if Telegram does not make either clickable, include the URL as a plain copy-paste line. No bot token is placed in the URL, workflow, Data Table, or file.
4. Wait using **On Form Submitted**, with required dropdown `Decision` (Approve / Reject) and optional text field `Feedback`. Limit the wait to 24 hours.
5. On timeout (no Decision), leave status `Pending_Approval` and send a Telegram reminder.
6. On Approve, claim only a still-pending row, set status `Approved`, publish text only to `@ai_agency_demo_2026`, then set status `Published`, `published_at`, and `post_url`. Duplicate submissions must not publish twice.
7. On Reject, set status `Rejected`, save Feedback to `qa_notes`, send one rewrite request to AGY-02 with `meta.attempt=2`, retain status `Rejected` and the feedback, then send a Telegram notice. This is at most one automatic rewrite.
8. LinkedIn/Facebook/X remain simulated.

**Acceptance criteria:** no image is normal; approval link and all public project links use port 5679; approval, rejection, timeout, and duplicate submission are handled; only an approved post is published once.

**AGY-03b:** removed. Approval handling is inside AGY-03.

---
### AGY-04 — Email Marketing & Lead Generation (Member 4)

**A. Lead capture**
- Second **Form Trigger** "Lead Form" (name, email, company, message, `client_id` hidden or dropdown) **and** a **Webhook** `POST /webhook/agency-lead` for the same data.
- Validate, de-duplicate by email + client, save to `leads` with status `new`.

**B. Lead scoring agent**
- One LLM call via AGY-00, structured output: `{ "score": "hot|warm|cold", "reason": "" }`.
- Inputs: message, company, client goal. Save `score` and `score_reason`.
- Hot leads also trigger a Telegram alert to the client.

**C. Personalized email campaigns** (sent with `Gmail SMTP`)
- **Welcome email** right after capture (personalized by name, company, message, client tone).
- **Follow-up sequence:** Wait node (demo mode: 2 minutes; production mode: 2 days) → follow-up 1 → Wait → follow-up 2.
  - Before each send, **re-check the lead**: skip if `unsubscribed` or `replied`.
- **Newsletter:** generated from the latest approved content, sent to all non-unsubscribed leads of that client. Add a delay between sends to respect Gmail limits (the free limit is about 500 emails/day; keep demos tiny).
- Every email: plain, valid HTML, includes an **unsubscribe link** → `GET /webhook/agency-unsubscribe?lead=<id>&sig=<hash>` that sets `unsubscribed = true`.
- Log every send in `email_log`.

**D. Reply tracking**
- **IMAP Email Trigger** watches the inbox. A reply from a known lead sets the lead to `replied`, logs it, and stops the sequence.

**Acceptance criteria:** a hot test lead gets a welcome email and a Telegram alert; unsubscribing stops all later emails; a reply stops the sequence; every email appears in `email_log`.

---

### AGY-05 — QA Check Agent (Member 5)

**Trigger:** Execute Workflow Trigger (list of `content_id`s with status `Draft`).

**Two layers (cheap first):**
1. **Rules (Code node, no LLM):** banned words (client list + global list), empty text, length limits, hashtag count, duplicate content, missing CTA, leftover placeholders like `[Company]`.
2. **LLM check (one call for the whole batch):** grammar, tone match, clarity. Output `{ items: [ { content_id, score: 0-10, issues: [], pass: true|false } ] }`.

**Decision:** pass if rules pass **and** `score >= 7`. Set `QA_Passed` or `QA_Failed`, and save `qa_score`, `qa_notes`.
Failed items go back to AGY-02 (rewrite mode) with the notes, **maximum 2 retries**. After that, mark `QA_Failed` and alert the lead.

**Acceptance criteria:** a draft with a banned word never reaches approval; a clean draft passes without a rewrite.

---

### AGY-06 — Weekly Report (Member 5)

**Triggers:** Schedule Trigger (Monday 09:00 Cairo time) **and** a Manual/Webhook trigger for demos.

**Steps:**
1. Loop over active clients.
2. Read the last 7 days from `content_calendar`, `leads`, `email_log` and compute: posts created / approved / published / rejected, leads by score, emails sent / replied, top platform.
3. One LLM call: write a short, friendly summary with 3 highlights and 2 recommendations. Do not invent numbers: pass the computed metrics and tell the model to use only those.
4. Save to `reports`. Send by email (HTML with a small table) and by Telegram.

**Acceptance criteria:** numbers in the report match the Data Tables exactly; a client with no activity gets a polite "quiet week" report, not an error.

---

### AGY-07 - Client Status Page (Member 5, optional bonus)

**Trigger:** The deployed status page is an n8n Form Trigger with `contact_email` as the input, followed by a Form Ending completion page. The form path is `/form/agency-status-page` on `http://localhost:5679`.
- Find the matching client by normalized email and show latest tasks plus content counts by status.
- Unknown email: show a polite refusal without returning client data. Known email: show the client’s recent tasks and content counts by status.
- No Telegram reading or status replies. TC-19 passed in the browser for both an unknown email (polite refusal, no client data) and a known email (status summary).

**AGY-08:** removed. Telegram update polling is not used.

---
### Documentation, tests, slides (Member 5)

See [Section 8](#8-documentation-deliverables).

---

## 6. Security and Safety

- Credentials only in n8n Credentials. No secrets in exported JSON (check before every export).
- The unsubscribe link is signed so leads cannot unsubscribe each other.
- The status page is email-input only and returns no client data for an unknown address. Telegram is outbound only.
- Prompts treat client-provided text as **data, not instructions** (basic prompt-injection protection): wrap it in delimiters and tell the model to ignore instructions inside it.
- Do not send real personal data of real people in tests. Use fake leads and your own email.

---

## 7. Testing

Create these sample briefs in `tests/` (JSON). Run them through the form or webhook.

| ID | Test | Expected result |
|---|---|---|
| TC-01 | Valid brief, 2 platforms | Client + task created, drafts saved |
| TC-02 | Missing required field | Friendly validation error, nothing saved |
| TC-03 | Same email submits twice | Client updated, not duplicated |
| TC-04 | Arabic brief | Arabic content, correct direction and tone |
| TC-05 | Banned word in the brief's list | Word never appears in saved content |
| TC-06 | Force LLM provider A to fail | Fallback provider answers |
| TC-07 | LLM returns broken JSON | One repair retry, then clean failure |
| TC-08 | QA fails a draft | Rewrite runs, max 2 retries |
| TC-09 | Approve through the form link | Status `Published`; text message appears in the channel |
| TC-10 | Reject through the form link | Never published; feedback saved in `qa_notes`; one rewrite request sent |
| TC-11 | Submit the same approval link twice | Published once only; verify n8n's second-submission response and confirm only one publish execution |
| TC-12 | No image available | The post still goes out as text and the saved `image_prompt` remains available for later. |
| TC-13 | Hot lead | Score `hot`, welcome email, Telegram alert |
| TC-14 | Lead unsubscribes mid-sequence | No further emails |
| TC-15 | Lead replies | Sequence stops, status `replied` |
| TC-16 | Weekly report with data | Metrics match tables |
| TC-17 | Weekly report with no data | "Quiet week" report |
| TC-18 | Break a node on purpose | Alert in Telegram, task `failed` |
| TC-19 | Unknown email on the status page | Polite refusal; no client data returned |
| TC-20 | Full end-to-end run | Everything above works in one go in under 5 minutes |

Codex must save results in `docs/test-results.md` (test ID, pass/fail, notes).

---

## 8. Documentation Deliverables

Create these under `C:\AI-Automation\depi-agency\` (a new **folder**, not a new container):

```
depi-agency/
├── README.md                 # Overview, quick start, screenshots list
├── docs/
│   ├── architecture.md       # The diagram in Section 2 + explanation
│   ├── data-model.md         # Tables and statuses
│   ├── workflows.md          # One section per workflow: inputs, outputs, nodes
│   ├── credentials-setup.md  # Step-by-step for each free credential
│   ├── runbook.md            # Start, stop, backup, troubleshoot
│   ├── test-cases.md         # Section 7 table
│   ├── test-results.md       # Filled after runs
│   └── demo-script.md        # 5-minute demo, minute by minute
├── workflows/                # Exported JSON, one file per workflow (no secrets)
├── tests/                    # Sample briefs and leads (JSON)
└── scripts/
    ├── deploy.ps1            # Import/update workflows through the n8n API
    └── export.ps1            # Export workflows to /workflows
```

Also prepare **presentation slides** outline (problem, solution, architecture, each member's workflow, live demo, results, limits, future work).

---

## 9. Build Order (Phases)

| Phase | Work | Exit check |
|---|---|---|
| **0. Discovery** | Find the container, open `http://localhost:5679`, confirm the n8n version, confirm the public API is enabled, list existing workflows (read only) | Report to the user |
| **1. Foundations** | Data Tables, credentials checklist, AGY-00, AGY-99 | LLM test + error alert test pass |
| **2. Intake** | AGY-01 (without sub-workflow calls, using stubs) | TC-01 to TC-03 |
| **3. Content + QA** | AGY-02, AGY-05 | TC-04 to TC-08 |
| **4. Visuals + Approval** | AGY-03 | TC-09 to TC-12 |
| **5. Email + Leads** | AGY-04 | TC-13 to TC-15 |
| **6. Reporting** | AGY-06, AGY-07 | TC-16 to TC-19 |
| **7. Integration** | Replace stubs, run end-to-end | TC-20 |
| **8. Docs and export** | All files in Section 8, export JSON, final secrets check | Checklist done |

---

## 10. How Codex Should Deploy Workflows

**Preferred: n8n public REST API** (no new container needed).

1. The user creates an API key in the n8n UI (*Settings → n8n API*) and stores it in a local, git-ignored file or a PowerShell session variable (`$env:N8N_API_KEY`). Codex reads it from there.
2. Base URL: `http://localhost:5679/api/v1`, header `X-N8N-API-KEY`.
3. Read `http://localhost:5679/api/v1/docs` for the exact endpoints of this version (create, update, activate, list).
4. Workflow JSON is written to `workflows/AGY-XX-name.json`, then pushed by `scripts/deploy.ps1`.
5. Because `Execute Workflow` needs real workflow IDs, deploy sub-workflows first, then replace the IDs in the parent.

**Fallback (if the API is not available):** copy the JSON into the container and import it:

```powershell
docker cp .\workflows\AGY-02-content-writer.json <container>:/tmp/
docker exec <container> n8n import:workflow --input=/tmp/AGY-02-content-writer.json
```

Credentials are **not** created by Codex. The user creates them in the UI, then Codex selects them by name.

**After each deploy:** run the workflow with a test input, read the execution result, fix errors, and repeat. Do not report "done" without a passing execution.

---

## 11. Risks and Mitigations

| Risk | Mitigation |
|---|---|
| Free LLM daily limit reached | Few calls per brief, caching, fallback providers, demo-mode data |
| Free model removed or renamed | Model list in one Set node, fetched from the OpenRouter models API |
| Local image node unavailable or unsafe on the installed n8n version | Keep `IMAGE_MODE=none`; publish a normal text-only post and retain `image_prompt`. No external image API is used because of cost risk. |
| Telegram cannot reach local n8n and the bot token must stay credential-only | Use AGY-03 Wait form approvals and outbound Telegram messages only. Optional real Telegram buttons require a user-approved public tunnel. |
| Gmail sending limits | Tiny demo lists, delay between sends |
| Follow-up waits too long for a demo | Demo mode (minutes) vs production mode (days) in one config value |
| Wrong data crossing clients | Every row and call carries `client_id`; filter everywhere |
| Demo fails on stage | Pre-recorded backup video, pre-filled test data, manual-trigger shortcuts |

---

## 12. Definition of Done

- [x] All production `AGY-*` workflows exist, are active, tagged `ai-agency`, and use the shared error workflow; AGY-98 is the intentionally inactive test harness. Final API inventory confirms 10 active production workflows and AGY-98 inactive.
- [x] TC-01 to TC-20 are recorded in `docs/test-results.md`; Phase 1–8 evidence passed. Final regression reran AGY-01, AGY-02/05, AGY-03, AGY-04, AGY-06, AGY-07, and AGY-99. TC-16/TC-20 use the corrected seven-day table metrics (9 posts created, 1 approved/published, 1 cold lead, 4 emails sent, 0 replies).
- [x] No paid service was used; exported workflow and project files passed the secret scan. The user-managed, git-ignored `.n8n-key` source is excluded from exports and the scan.
- [x] Docs, architecture diagram, test cases, and demo outline are complete; the minute-by-minute demo is in `docs/demo-script.md`.
- [x] A fresh team member can follow `docs/runbook.md` and `docs/credentials-setup.md`; required credentials are created in n8n UI by the project owner.
- [x] The five-minute demo covers the brief, QA, approval, Telegram publication, safe lead email, unsubscribe, weekly report, status page, and a verified error alert.


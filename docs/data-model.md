# Data model

All tables are n8n Data Tables. Workflow references are by table name; current table IDs are instance-specific.

| Table | Purpose | Main fields |
|---|---|---|
| `clients` | Client brief, contact, and active state | `client_id`, `company`, `industry`, `tone`, `audience`, `goal`, `platforms`, `contact_email`, `telegram_chat_id`, `status` |
| `tasks` | Workflow progress and failures | `task_id`, `client_id`, `type`, `status`, `current_step`, `error`, `started_at`, `finished_at` |
| `content_calendar` | Drafts, QA state, approvals, publication | `content_id`, `client_id`, `task_id`, `platform`, `title`, `body`, `image_prompt`, `image_url`, `qa_score`, `qa_notes`, `status`, `published_at`, `post_url` |
| `leads` | Lead scoring and suppression state | `lead_id`, `client_id`, `name`, `email`, `score`, `status`, `unsubscribed`, `created_at` |
| `email_log` | Outbound campaign and known reply audit | `email_id`, `lead_id`, `type`, `subject`, `status`, `sent_at` |
| `reports` | Weekly snapshot and generated summary | `report_id`, `client_id`, `week`, `metrics_json`, `summary`, `sent_at` |

Content lifecycle: `Draft` → `QA_Passed` or `QA_Failed` → `Pending_Approval` → `Approved` or `Rejected` → `Published`. QA permits at most two rewrites; approver rejection requests one rewrite while retaining `Rejected` and feedback. Lead state tracks `new`, `contacted`, `replied`, or `unsubscribed`. Email automation checks both suppression conditions before each follow-up.

AGY-06 measures the preceding seven days. Content rows use `published_at`, `scheduled_at`, or the related task's `started_at` as the available date. The content schema does not include a dedicated creation timestamp, so this is an approximation for unpublished drafts.

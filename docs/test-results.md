# Test Results

## Live update — 2026-11-25

- The six existing workflow IDs for intake, writing, approval, leads, QA, and the QA round were imported and published. The n8n container was restarted. The client brief form then showed the Arabic campaign-topic, details, key-message, offer, dates, and call-to-action fields at `/form/client-brief`.
- AGY-04 initially failed to resolve the client after a duplicate-lead check. The client lookup reference was corrected. Its saved lead data now uses the actual table metadata `createdAt` for unsubscribe signatures because the current `leads` table has no `created_at` column.
- The live instance has an existing `SMTP account` credential. AGY-04's SMTP node references were updated to it. A synthetic lead for `CL-0KC3HR0` was scored warm. Its welcome message and first follow-up were each logged as sent to the approved test mailbox.
- An unsubscribe link changed the synthetic lead to `unsubscribed`. The second follow-up was then sent because the table returned the flag as string `1`. AGY-04 was corrected to recognize `1` as unsubscribed and republished. A direct code check confirmed both follow-up guards block this stored value. Resubmitting the same synthetic lead produced no additional email-log row. A fresh live wait-cycle regression of the second guard remains unverified.
- The current instance has no IMAP credential. AGY-04's IMAP trigger is disabled, so inbound reply tracking is unavailable. The lead form, webhook, scoring, SMTP delivery, follow-up waits, and unsubscribe path remain in the same workflow.

Updated: 2026-11-13

## Phase 1 - Foundations

| Test | Result | Notes |
|---|---|---|
| TC-06 - OpenRouter free model | Pass | AGY-00 fetched the live OpenRouter model list, selected a model whose ID ends in `:free` and whose prompt/completion prices were both zero, and returned valid JSON. One provider request was made. |
| TC-06 - Forced provider A failure | Pass | The deterministic test flag simulated an HTTP 429 for OpenRouter; AGY-00 fell through to the existing Groq credential and returned valid JSON. |
| TC-07 - Invalid JSON repair | Pass | A test-only flag corrupted the first OpenRouter response. AGY-00 fetched and checked pricing again, used one zero-priced `:free` OpenRouter model for one repair call, validated the returned JSON, and returned success. |
| AGY-99 task update | Pass | A synthetic error payload updated only the matching test task row to `failed` and saved the error text. |
| TC-18 - Real Error Trigger and task update | Pass | AGY-98 deliberately raised a production execution error. AGY-99 ran from the Error Trigger and updated the matching task to `failed`. |
| TC-18 - Telegram error alert | Pass | After the user sent `/start`, AGY-99 delivered the alert. Execution 26 completed with all four nodes successful; the matching task status is `failed`. |
| Phase 1 exit check | Pass | OpenRouter free pricing check, Groq fallback, one repair retry, real Error Trigger, task update, and Telegram alert passed. AGY-98 is now inactive. |

## Workflow Deployments

| Workflow | n8n ID | Status |
|---|---|---|
| AGY-00 LLM Gateway | `AQ1a4M5yvI8pcBac` | Active |
| AGY-98 Error Handler Test Harness | `GtK024IjMv38oy31` | Inactive, test-only; deactivated after passing test |
| AGY-99 Error Handler | `0alyxkcoCxrvOyQ3` | Active |

The gateway validates current OpenRouter pricing immediately before both the first model call and the single JSON repair call. Its forced-failure test uses a simulated 429 so the Groq fallback can be tested without deliberately sending a failing provider request. No paid model or paid API was called.
## Phase 2 - Intake

| Test | Result | Notes |
|---|---|---|
| TC-01 - Valid brief | Pass | AGY-01 accepted a valid brief, upserted the client, inserted a queued task, and returned the task ID. Production Form Trigger submission was also verified. |
| TC-02 - Missing/invalid fields | Pass | Invalid email and no selected platforms returned a friendly field error. No client or task was written for the invalid submission. |
| TC-03 - Duplicate contact email | Pass | Two valid submissions with the same email yielded one matching client row and two queued task rows. |
| Phase 2 exit check | Pass | Executions 31–34 succeeded. Earlier deployment/debug runs 27 and 29 failed before the final fixes; subsequent executions 31–34 passed. |

## Workflow Deployments

| Workflow | n8n ID | Status |
|---|---|---|
| AGY-00 LLM Gateway | `AQ1a4M5yvI8pcBac` | Active |
| AGY-01 Client Intake & Router | `Uq10mfypvwlpXspK` | Active, tagged `ai-agency` |
| AGY-98 Error Handler Test Harness | `GtK024IjMv38oy31` | Inactive, test-only |
| AGY-99 Error Handler | `0alyxkcoCxrvOyQ3` | Active |

Phase 2 uses Data Tables to upsert clients by `contact_email` and create one queued task per valid brief. Content writer, QA, visuals, and campaign routing remain stubs until their phases are built. No credential changes or paid services were used.

## Phase 3 - Content + QA

| Test | Result | Notes |
|---|---|---|
| TC-04 - Arabic brief | Pass | AGY-02 created four Draft rows (blog, two platform posts, and ad). The saved body contains Arabic script. OpenRouter pricing was checked at runtime; the zero-priced primary attempt fell through to the existing Groq free credential. |
| TC-05 - Banned word | Pass | The brief banned `Nile`; all three saved Draft rows contained zero matches across title, body, hashtags, SEO keywords, and image prompt. |
| TC-06 - Forced provider A failure | Pass | Earlier Phase 1 deterministic 429 test fell through from OpenRouter to Groq. |
| TC-07 - Broken JSON repair | Pass | Earlier Phase 1 test verified one runtime-priced free OpenRouter repair attempt. A real Arabic generation needed the fallback path after the repair response remained invalid; no paid model was used. |
| TC-08 - QA failure/rewrite limit | Pass | Execution 50 processed a three-item batch. Only the forced failing Telegram item was sent to AGY-02 in rewrite mode, twice, with its QA notes; the other two items remained QA_Passed. After retry 2, the Telegram item remained QA_Failed and the Telegram alert succeeded. Six OpenRouter/Groq provider attempts were executed across the three writer runs, within the eight-call budget. |
| Phase 3 exit check | Pass | AGY-02, AGY-05b retry helper, and AGY-05 parent orchestration are deployed and active. TC-04-TC-08 passed. |

## Additional Workflow Deployments

| Workflow | n8n ID | Status |
|---|---|---|
| AGY-02 Content Writer Agent | `jLKJdLV03cVr0FRO` | Active, tagged `ai-agency` |
| AGY-05 QA Check Agent | `cmrT3lBqAqZ9BSIN` | Active, tagged `ai-agency` |
| AGY-05b QA Round | `HR9VwVBYxuNA9uXU` | Active helper workflow |

AGY-02 requests the complete content package through AGY-00 in one call per successful brief. AGY-05 reviews the task's drafts as one batch through AGY-00. OpenRouter is called only after the gateway fetches current model pricing and confirms `:free` plus zero prompt/completion prices; the observed provider fallback was Groq Free. LLM attempts for each tested content brief stayed below eight.

## Phase 4 - Form Approval + Publishing

| Test | Result | Notes |
|---|---|---|
| IMAGE_MODE | Pass | Set to `none`; Edit Image was not run and no external image API was called. `image_prompt` remains in `content_calendar`. |
| Approval-link format | Pass with limitation | Tested HTML and raw URL forms. Telegram reported no clickable URL entity for the localhost URL, so AGY-03 sends it as a plain copy-paste line using `http://localhost:5679`. |
| TC-09 - Approve a post | Pass | Wait form resumed on Approve; AGY-03 published text to `@ai_agency_demo_2026`, saved `Published` and the Telegram post URL. Execution 68 succeeded. |
| TC-10 - Reject a post | Pass | Submitted Reject with feedback. AGY-02 rewrite child execution 77 succeeded once. The row ended as `Rejected`, retained the feedback in `qa_notes`, had no `post_url`, and was not published. The first run found a missing client-brief handoff; AGY-03 now loads the stored client brief before the one rewrite request. |
| TC-11 - Submit approval link twice | Pass | First submission published once. Re-submitting the same form URL returned HTTP 200 with n8n's “form submitted” response; there was one matching row, one successful AGY-03 execution, one Telegram publish-node run, and the row remained `Published`. |
| TC-12 - No image available | Pass | The same TC-09 test item had empty `image_url`; the text-only post still published successfully. |
| Phase 4 exit check | Pass | AGY-03 is deployed and active. Temporary test webhook was removed after tests. AGY-03b and AGY-08 are not deployed; Telegram is outbound only. |

## Phase 5 - Email + Leads

| Test | Result | Notes |
|---|---|---|
| TC-13 - Hot lead | Pass | Synthetic hot lead `Alex Demo` scored hot; one welcome email was sent only to the authorized test mailbox and logged in `email_log`. The Telegram alert was sent to the test client chat. The test lead was then unsubscribed to prevent further test mail. |
| TC-14 - Unsubscribe mid-sequence | Pass | Synthetic warm lead `Jamie Test` received one welcome email; its signed localhost unsubscribe link was accepted. The lead is marked unsubscribed and no follow-up email was sent after the two-minute wait. One email is present in `email_log`. |
| TC-15 - Reply stops sequence | Pass | A clean fake lead received a welcome email at 3:19:16 PM Cairo time. With the first follow-up wait temporarily set to 10 minutes, only that lead’s `leads.status` was checked; it changed to `replied` before the wait elapsed. No follow-up was sent. The first wait was restored to the two-minute demo value. |
| Email logging check | Pass | Welcome/follow-up/reply events for test leads appear in `email_log`. Tests use fake names and only the approved mailbox; sends are kept below five per run. |
| Phase 5 exit check | Pass | AGY-04 is active. Existing SMTP and IMAP credentials were used without modification. Demo waits are two minutes; production wait is configurable as two days. TC-15 passed with a temporary ten-minute first wait, then the two-minute demo wait was restored. |
## Phase 6 - Reporting

| Test | Result | Notes |
|---|---|---|
| TC-16 - Weekly report with data | Pass (corrected and rerun) | Client CL-13XKLW6, 7-day window ending 2026-11-13: 9 posts created, 1 approved, 1 published, 0 rejected; leads hot 0 / warm 0 / cold 1; emails sent 4 / replied 0; top platform blog (3-way tie resolved by first-seen order). Saved `metrics_json` matches the tables. Execution 188 succeeded with saved successful-execution data temporarily enabled, then the setting was restored to `none`. |
| TC-17 - Weekly report with no data | Pass | An active client with zero current activity produced a saved report with all-zero metrics and quiet-week wording. Demo mode used the approved mailbox. |
| TC-19 - Status-page email lookup | Pass | Tested the live `/form/agency-status-page` UI. Unknown email showed a polite refusal with no client data. The known test mailbox showed a client status summary with latest tasks and counts by content status. |
| Phase 6 exit check | Pass | AGY-06 is active, scheduled for Monday 09:00 Africa/Cairo, and supports one-client safe demo mode. AGY-07 uses a Form Trigger followed by a Form Ending completion page; unknown and known email paths both passed. |
## Phase 7 - Integration

| Test | Result | Notes |
|---|---|---|
| TC-20 - Full integration | Pass (report metrics corrected) | Earlier end-to-end execution 178 completed the report path, and the user confirmed the report email and Telegram delivery. Final metric verification found the old report was multiplied by chained Data Table reads. Corrected AGY-06 execution 188 succeeded through email and Telegram send nodes; the latest report row now stores 9 created / 1 approved / 1 published / 0 rejected posts, 1 cold lead, 4 sent emails, and 0 replies. The later production safe-mode run refreshed the same row with the same values. |
| Phase 7 exit check | Pass | Intake, content, QA, one approved text-only Telegram publication, lead welcome/log/unsubscribe, and the saved weekly report passed. Two other generated items remain `Pending_Approval`, awaiting human approval as designed. No paid API was used. |
## Phase 8 - Documentation and export

| Deliverable | Result | Notes |
|---|---|---|
| Project documents | Pass | README, architecture, data model, workflow catalog, credentials setup, runbook, test cases, test results, demo script, and presentation outline are present. |
| Workflow JSON export | Pass | `scripts/export.ps1` exported all 11 existing AGY workflows through the public API into `workflows/`; all 11 JSON files parse. Existing workflows were updated by ID; no duplicates were created. |
| Secret and node scan | Pass | The final workspace scan covered 41 text files (excluding `.git` and `.n8n-key`): zero known-secret pattern matches. All 11 workflow exports parse; no Execute Command or Python node is present. |
| Test-only cleanup | Pass | All production AGY workflows are active; AGY-98 remains inactive and its test webhook is unregistered. No active test-only webhook or temporary successful-execution setting remains. No credentials or non-AGY workflows were changed. |

## Phase 6–8 workflow deployments

| Workflow | n8n ID | Status |
|---|---|---|
| AGY-06 Weekly Report | `vFvP1qWyLzbDigL7` | Active, tagged `ai-agency` |
| AGY-07 Client Status Page | `UhR2xRma1AoxpAXs` | Active, tagged `ai-agency`; Form Trigger + Form Ending passed known/unknown email tests |
| AGY-01 Client Intake & Router | `Uq10mfypvwlpXspK` | Active, tagged `ai-agency`; integrated with AGY-02/05 and fire-and-forget AGY-03 |


## Final regression — 2026-11-13

| Quick check | Result | Evidence |
|---|---|---|
| AGY-01 invalid brief | Pass | The live form rejected an empty brief with required-field messages before submission; no invalid task was created. |
| AGY-01 valid brief | Pass | Execution 190 completed; regression client and task were saved. |
| AGY-02 content + AGY-05 QA | Pass | Writer execution 191 and QA execution 193 succeeded; three content items reached the approval path with `image_prompt` retained. Two gateway calls were used for the single brief, within the eight-call limit. |
| AGY-03 reject | Pass | Execution 197 completed; row ended `Rejected`, rejection feedback was saved in `qa_notes`, and `post_url` stayed empty. |
| AGY-03 approve | Pass | Execution 198 completed through the Telegram publish node; row ended `Published` with `post_url` present. |
| AGY-04 lead + welcome + unsubscribe | Pass | Fake hot lead `LD-0J3ZJ29` scored hot; one welcome email was sent only to the approved test mailbox. The signed unsubscribe link set `unsubscribed=true`; after the two-minute first-wait window, `email_log` still contained only the welcome email. |
| AGY-07 unknown email | Pass | Live form returned a polite refusal without client data. |
| AGY-07 known email | Pass | Live form returned latest task and content counts (1 Pending_Approval, 1 Published, 1 Rejected). |
| AGY-99 synthetic alert | Pass | Safe invalid-email webhook payload caused the configured error workflow; AGY-99 execution 207 completed. AGY-98 remained inactive. |
| AGY-06 corrected data path | Pass | Final saved execution 188 read 6 clients, 23 content rows, 7 tasks, 5 leads, and 12 email-log rows once each (distinct row IDs), then saved the matching metrics. Successful-execution saving was restored to `none`. |
| Health check | Pass | `scripts/health-check.ps1`: 19 checks, 0 failed; all production AGY workflows active, AGY-98 inactive; credentials checked by name only; root and all three forms responded. |
| Demo reset dry run | Pass | `scripts/reset-demo-data.ps1` listed counts for all six tables and candidate test rows; deleted nothing. Pending approvals were listed for review only. |
| Backup + archive scan | Pass | `scripts/backup.ps1` created a timestamped ZIP; the archive scan reported 0 secret-pattern matches. |

Regression harness note: the first AGY-03 submission used visible labels instead of the generated form field names, supplied no decision, and took the reminder branch. The corrected form submission passed both Reject and Approve. No credential or workflow other than the existing AGY-06 was changed during the metric repair.

Seven-day source counts used Data Table row IDs and timestamps: content creation uses the Data Table `createdAt` metadata when `created_at` is absent; leads use `created_at`; email events use `sent_at`. Every metric is filtered to `CL-13XKLW6` before counting.

## Final closure verification - 2026-11-13

| Check | Result | Evidence |
|---|---|---|
| AGY-06 report row | Pass | `RP-CL-13XKLW6-2026-11-13`, sent_at 2026-11-13 14:42:12. Seven-day metrics match the client-filtered source rows: 9 created posts, 1 approved, 1 published, 0 rejected; 1 total lead (0 hot / 0 warm / 1 cold); 4 sent emails and 0 replies. The source tables contain 26 content rows, 6 lead rows, and 13 email-log rows across all clients; aggregation filters to the requested client and time window. |
| AGY-06 temporary setting | Pass | Saved successful executions is `none` after verification. |
| Workflow state and export | Pass | 11 existing AGY workflows found; all production workflows active, AGY-98 inactive; 11 exported JSON files parse. No duplicate workflow was created. |
| Health check | Pass | 19 checks passed, 0 failed. Root URL and client brief, lead, and status forms responded; required credential names were checked without reading values. |
| Demo reset preview | Pass | Dry-run counts: clients 7, tasks 8, content_calendar 26, leads 6, email_log 13, reports 3. Candidate test rows and pending approvals were listed; no rows or tables were deleted. |
| Final backup and archive scan | Pass | Timestamped ZIP contains the project workflow, docs, scripts, and tests; `.n8n-key`, `.env`, `.git`, and secret-pattern filenames are excluded. Workspace and archive scans found zero known-secret pattern matches. |


# Test cases

| ID | Test | Expected result |
|---|---|---|
| TC-01 | Valid brief, two platforms | Client/task created and drafts saved |
| TC-02 | Missing required field | Friendly validation error; no writes |
| TC-03 | Duplicate contact email | Client upserted; tasks remain traceable |
| TC-04 | Arabic brief | Arabic content and correct tone |
| TC-05 | Banned word | Banned word absent from saved content |
| TC-06 | Force provider A failure | Free fallback answers |
| TC-07 | Broken JSON | One repair attempt then validated result or clean failure |
| TC-08 | QA failure | Failed items rewritten, maximum two retries |
| TC-09 | Approve form | Published once to Telegram channel |
| TC-10 | Reject form | Never published; feedback saved; one rewrite request |
| TC-11 | Submit approval link twice | One publish only |
| TC-12 | No image available | Text post still publishes |
| TC-13 | Hot lead | Welcome email, email log, Telegram alert |
| TC-14 | Unsubscribe mid-sequence | No later follow-ups |
| TC-15 | Known lead replies | Sequence stops; status becomes `replied` |
| TC-16 | Weekly report with data | Metrics match table data |
| TC-17 | Weekly report with no data | Quiet-week report |
| TC-18 | Deliberate workflow failure | Task failed and Telegram alert |
| TC-19 | Unknown status-page email | Polite refusal; no client data |
| TC-20 | Full integration run | Intake→draft→QA→approval/publishing→lead/report flow |

All tests are designed for fake client/lead values. Phase 5 email tests use only `lead-test@example.com`, at most five messages per run, and demo follow-up waits of two minutes.

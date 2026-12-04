# Agency Flow Client Portal

An Arabic client portal built with plain HTML, CSS, and JavaScript. It includes an on-page automated FAQ chat for service questions and opens the existing n8n forms. The chat does not save messages or connect visitors to a person.

## Open it

Open `index.html` in a browser on the same computer that runs the n8n container. The n8n editor and workflow forms must be reachable at `http://localhost:5678`.

## Connected n8n pages

- Client brief: `http://localhost:5678/form/client-brief`
- Lead form: `http://localhost:5678/form/agency-lead-form`. Identify the client account with the email used in its brief or the client ID, then enter the lead's email in the separate field.
- Status page: `http://localhost:5678/form/agency-status-page`. Search by brief email for totals. Add the task ID for content text, image previews, and published Telegram links.
- Weekly report demo: `POST http://localhost:5678/webhook/agency-weekly-report`
- Telegram publishing channel: `https://t.me/ai_agency_demo_2026`

The report form accepts the brief email or client code. The registered client and the agency each receive a copy. If the addresses match, n8n sends one message. Enter `CL-DEMO-001` to send a sample report to the agency alone. The form also sends a Telegram notice to the agency chat.

Approval links are created per post and sent in Telegram. Open them on the computer running n8n.

# Triage — MCP-Powered Support Ticket Agent

An MCP server that retrieves support-ticket context, drafts customer replies, requires human approval, and exposes an explicit send step. Includes a Salesforce REST read adapter, synthetic local tickets, and optional CloudWatch metrics.

## Tools
- `get_ticket_context` — retrieve ticket and account context.
- `draft_reply` — prepare a response for review; does not send.
- `approve_reply` — record reviewer approval.
- `send_approved_reply` — attempt delivery only after approval.

## Safety and integrations
The local demo uses synthetic ticket data and does not send messages. Live Salesforce reply sending is deliberately disabled until an organization-specific, audited write adapter is implemented. Configure Salesforce OAuth credentials only through environment variables or an approved secrets manager. CloudWatch metrics are opt-in.

## Run locally
```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python -m app.server
```

## Configuration
Copy `.env.example` to `.env` and configure only the integrations you intend to use. The default local mode requires no Salesforce credentials.

## Tests
```bash
pytest -q
```
See [docs/architecture.md](docs/architecture.md).
# Architecture

```mermaid
flowchart TD
  A[MCP client] --> B[MCP tools]
  B --> C[Ticket context service]
  C --> D{Salesforce configured?}
  D -- Yes --> E[Salesforce REST API]
  D -- No --> F[Local synthetic ticket adapter]
  E --> G[Context]
  F --> G
  G --> H[Response draft]
  H --> I[Human reviewer]
  I --> J{Approved?}
  J -- No --> K[Remain pending]
  J -- Yes --> L[Send adapter]
  B --> M[Structured logs / CloudWatch metrics]
```

The send adapter intentionally refuses live writes until a Salesforce-org-specific implementation, permission model, idempotency strategy, and audit trail are configured. Use a dedicated integration user with read access only for context retrieval; add write access only for the exact Case/EmailMessage operation required. Store OAuth credentials in Secrets Manager or an approved identity broker, rotate tokens, and never log ticket PII. CloudWatch metrics are opt-in. MCP transport is stdio for local client integration.

# Architecture

```mermaid
sequenceDiagram
  participant C as Customer
  participant U as ResolveIQ UI
  participant A as FastAPI agent
  participant K as Knowledge base
  participant E as Future AGI evaluator
  participant H as Human reviewer
  C->>U: Issue report
  U->>A: Validated request
  A->>K: Search by issue terms
  K-->>A: Source IDs and excerpts
  A->>A: Classify, evidence gate, decide
  A->>E: Local check or optional hosted eval
  A-->>U: Response, questions, citations, ticket draft
  U->>H: Approve or reject
```

The demo adapter is deterministic. A model provider can be added behind `run_agent` with bounded calls and strict Pydantic validation without changing the UI contract.

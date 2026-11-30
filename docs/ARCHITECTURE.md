# Tower Elite — agent pipeline architecture

## Control flow

```mermaid
flowchart TD
  H[Human Director approves scope] --> A[Lead Architect]
  A --> V1{Plan passes contracts?}
  V1 -- No --> X[Stop and log findings]
  V1 -- Yes --> E[Systems Engineer]
  E --> V2{Deterministic artifact checks pass?}
  V2 -- No --> X
  V2 -- Yes --> Q[QA Validator]
  Q --> R[Human review]
  R --> U{Production integration approved?}
  U -- No --> X
  U -- Yes --> I[Authorized Unreal integration]
  I --> T[Engine and browser verification]
```

## Evidence distinctions

- The executable deterministic Python demo under pipeline/runnable_deterministic_crew does not invoke live language models in demo mode.
- On October 29, 2026, three live Claude subagents ran sequentially through a parent Claude/NeoStack session on Node 2. That session was not orchestrated by the standalone Python coordinator.
- A separate Qwen local model connector exists as a prototype. It is not proof of a completed live multi-agent run.
- Game integration requires direct source-to-build evidence, not just a generated proposal.
- Production Unreal source, asset archives, credentials, and private networking details are deliberately excluded.

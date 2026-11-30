**PLAY TOWER ELITE:** PENDING — public browser game URL not yet verified. The playable URL must replace this line before submission.

# Tower Elite — Complete AI Dev Pipeline (ELVTR Assignment #7)

**Pipeline execution video:** PENDING — public recording of real execution, with relevant generated outputs and engine integration.

**Student:** Roy Hatcher · **Studio:** Nu-Beings Inc. · **Instructor:** Joshua Burdick

## Game and pipeline

Tower Elite is a modular tower-versus-tower strategy game made in Unreal Engine. Players assemble a five-part battlestation (Base + three Middle components + Top), manage personal shields and health, select targets, and use weapons and support components to destroy the opponent's Base.

The development pipeline uses three bounded roles: **Lead Architect → Systems Engineer → QA Validator → Human Director**. The Architect plans a scoped task; the Engineer prepares reviewable artifacts; QA validates the work; the creator decides whether to integrate it. Unreal builds, imports, gameplay tests, and production merges require their own verified evidence and authorization.

## What this repository contains

- `pipeline/runnable_deterministic_crew/` — actual historical Python coordination code with a **simulated** three-agent demo, structured game-specific outputs, and deterministic tests.
- `agents/` and `config/` — sanitized illustrative examples; `pipeline/claude_coordinator_reference/.claude/agents/` contains historical actual agent definitions from the staging archive, clearly marked as superseded gameplay canon.
- `evidence/public/historical_run_2026-10-29.md` — separately recorded live Claude/NeoStack three-agent session; the parent Claude session orchestrated it, **not** the Python coordinator.
- `docs/` — architecture, integration limitations, cost-evidence methodology, video recording plan, and the audit.
- `scripts/cost_report.py` and `tests/test_cost_report.py` — stage-level cost comparison tooling, with synthetic unit tests (not measured savings).

This is an **educational evidence repository**, not the proprietary Unreal project. Historical examples may use a rules snapshot different from the current production build. No artifact is claimed to be in the playable build without a matching commit, human approval and build evidence.

## Reproduce the historical deterministic demo

Requires Python 3.10+ (standard library). Within `pipeline/runnable_deterministic_crew/` run:

```bash
python -B crew/crew.py --demo
python -B -m unittest discover -s tests -v
```

**Important:** `--demo` uses deterministic stand-ins, **not live AI inference**. It writes local proposed CSV/JSON references and a QA summary. It does not open Unreal or modify production gameplay. Do not enable optional live model backends without explicit human approval.

## Historical live-agent evidence

A separately recorded **October 29, 2026** session used three real Claude/NeoStack agents sequentially on Node 2. Recorded agent-tool token figures were 28,049 (Architect), 33,383 (Engineer), 42,818 (QA), totaling **104,250 reported tokens**. The QA result was `needs_engine_test`. Provider-level billed token splits and dollar costs were unavailable; those numbers are **not** a measured before/after optimization.

## Integration and cost status

- **Pipeline-to-game traceability:** see `docs/INTEGRATION_TRACEABILITY.csv`. Complete only with proven merged files, build ID and engine/browser test evidence.
- **Automatic Unreal import:** not established for the historical October 29 run.
- **Actual dollar cost:** unavailable from that run; do not convert raw agent tool tokens into invented charges.
- **Optimization:** baseline and optimized comparable runs are still required. Do not report hypothetical savings as measured results.

## Submission links

| Deliverable | Link/status |
|---|---|
| Playable browser game (critical grading gate) | **PENDING** |
| Public pipeline execution recording | **PENDING** |
| GitHub source, prompts, tests and examples | This repository |
| Development history in Diversion | Instructor read-only access by invitation, separate from this public code |
| Long-form audit and measured cost study | **PARTIAL / PENDING** |

## Privacy and IP

© 2026 Nu-Beings Inc. All rights reserved. No Unreal game source, assets, credentials, deployment keys or internal network details are published here. A public repository does not automatically grant a license to reuse the code. The original historical agent prompts encode some obsolete gameplay requirements and are for archival reference only.
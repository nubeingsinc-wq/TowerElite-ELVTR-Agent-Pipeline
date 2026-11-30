# Tower Elite — Pipeline audit and assignment interpretation

**Student:** Roy Hatcher. **Studio:** Nu-Beings Inc. **Capstone:** Tower Elite. **Course:** ELVTR Assignment #7 — Complete AI Dev Pipeline.

## Purpose and game
Tower Elite is a modular five-component tower-versus-tower combat game in Unreal Engine. Each battlestation uses one Base, three Middle modules and one Top. Players select one of their modules and then an enemy target; weapons, shields, regeneration and vehicles shape the encounter.

## Evidence classification
- **Historical code:** A Python three-role coordinator, contract checks, tests and generated sample outputs are published in pipeline/runnable_deterministic_crew. Its default --demo is simulated, not a live AI-model execution.
- **Separately recorded live agents:** On October 29, 2026, a parent Claude/NeoStack session ran three model-backed agents on Node 2. Their outputs were proposed durability and test artifacts. QA returned needs_engine_test. This session was not orchestrated by the standalone Python coordinator.
- **Local Qwen:** The separate LM Studio/Qwen prototype has not been shown here to complete a verified live three-agent run.
- **Actual Unreal integration:** Not proven for the October 29 proposed artifacts. Production source had relevant durability values already before those artifacts were created.
- **Playable build:** Public URL and current signed-out browser gameplay test remain pending.

## Work products
The historical live run generated a structured durability specification, proposed Unreal C++ DataTable row struct, and reference damage test code, plus a QA report. The published standalone deterministic pipeline instead generates a DataTable-shaped Flame/Freeze CSV and JSON combat test cases. These are **different artifacts from different workflows**.

Neither a local CSV nor a QA pass is evidence that the artifact was automatically imported into an Unreal DataTable, compiled or packaged. The current engine truth remains in the production project and creator-approved build logs. Complete docs/INTEGRATION_TRACEABILITY.csv only with verified, specific artifacts, approvals, commit IDs and browser build identity.

## Remaining manual steps
Scope selection, budget approval, human review of proposed game logic, safe file transfer where necessary, Unreal import and integration, compilation, PIE testing, VFX/animation approvals, source-control review, deployment and browser testing.

## What greater automation would require
A single approval-gated local-first coordinator, stable artifact contracts, checksummed data handoffs, deterministic game-rules validation, editor scripting in a separate integration copy, automated regression tests and build provenance. These do not justify autonomous production merges, paid calls or destructive operations.

## Architectural change
Move from fragmented agent sessions and repeated broad context to **one versioned task manifest with role-specific, budgeted context retrieval**. Preserve rule-ID citations, output contracts, bounded retries, and human approval gates. Evaluate optimized prompts on a task-matched before/after experiment; do not assert savings before measurement.

## Actual historical tokens
- Architect: 28,049 reported agent-tool tokens.
- Engineer: 33,383 reported agent-tool tokens.
- QA: 42,818 reported agent-tool tokens (largest, about 41%).
- **Total:** 104,250 reported tokens.

Provider charges for those calls are **unknown** because exact billable input/output/cache splits and invoice data were not available. Subscription costs, API spending and local inference hardware/electricity must be documented separately.

## Cost-reduction experiment
**Baseline actual run:** PENDING.
**Optimized actual run:** PENDING.
**Single controlled change:** PENDING.
**Equivalent validation results:** PENDING.
**Measured tokens and API spend:** PENDING.

Use scripts/cost_report.py with real JSONL stage events and verify comparability and QA quality before making any financial claim.

## Evaluator links
- Game: PENDING public browser link.
- Pipeline recording: PENDING public video link.
- Pipeline source: this public GitHub repository.
- Diversion history: independent restricted access to the separate private game repository, subject to instructor acceptance.

The grading instructions describe a detailed audit above 20 pages in one place and a brief README audit elsewhere. This Markdown overview is a summary, **not** a completed greater-than-20-page report. A separate printable PDF needs to be expanded if the page requirement is enforced.

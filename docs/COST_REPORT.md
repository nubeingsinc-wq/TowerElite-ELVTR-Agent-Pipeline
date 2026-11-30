# Measured costs, not estimated invoices

## Historical evidence
October 29, 2026 recorded 104,250 agent-tool-reported tokens: Architect 28,049, Engineer 33,383, QA 42,818. The actual provider invoice, input/output splits, cache use and model IDs were not available. The historical largest token stage was QA; the dollar-costliest stage cannot be determined without billing data. This historical single run does not show an optimization.

## Controlled experiment required
Run the same bounded test task and same validated input fixture twice. Record its hash, exact model and parameters, logs, wall time, QA criteria, token counters and metered charges. **Before:** existing approved context distribution. **After:** one isolated change, such as sending the QA agent only the relevant rules and validated artifact rather than broad files. Keep identical QA acceptance tests. Never invent missing numbers or mark simulated demo usage as live API usage.

## Actual run-event format
Each JSONL line is an actual stage event (or API request). Supported fields: run_id, stage, source_type (metered_api / subscription / local_inference), input_tokens, output_tokens, reported_tokens, api_cost_usd, model and source_reference. Supply a reported_tokens total OR an input/output split to avoid double counting. Use null for unknown values. A known zero external API charge for local inference is not equivalent to zero energy or hardware expense.

## Report generation
```bash
python scripts/cost_report.py --before evidence/private/before.jsonl --after evidence/private/after.jsonl --out evidence/public/cost_comparison.md
python -m unittest discover -s tests -v
```

Private raw logs and credentials belong outside GitHub. Publish reviewed numeric aggregates and supporting quality judgments.

## Sustainability
Separate (a) actual metered API spend, (b) periodic subscriptions, (c) local energy/hardware depreciation, and (d) human integration labor. Avoid a fictional dollars-per-run estimate. Declare sustainability only after measured costs and quality equivalence have been established.

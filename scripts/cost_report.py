#!/usr/bin/env python3
"""Compare two actual JSONL usage logs without inventing dollar costs."""
import argparse
import json
from collections import defaultdict
from decimal import Decimal, InvalidOperation
from pathlib import Path

VALID_SOURCES = {"metered_api", "subscription", "local_inference"}
NUM_KEYS = ("input_tokens", "output_tokens", "reported_tokens",
            "cache_read_input_tokens", "cache_creation_input_tokens")

def parse_rows(path):
    rows = []
    for n, line in enumerate(Path(path).read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        try:
            r = json.loads(line)
        except json.JSONDecodeError as exc:
            raise ValueError(f"{path}:{n}: invalid JSON: {exc}") from exc
        for key in ("run_id", "stage", "source_type"):
            if not isinstance(r.get(key), str) or not r[key].strip():
                raise ValueError(f"{path}:{n}: missing {key}")
        if r["source_type"] not in VALID_SOURCES:
            raise ValueError(f"{path}:{n}: invalid source_type")
        for key in NUM_KEYS:
            v = r.get(key)
            if v is not None and (type(v) is not int or v < 0):
                raise ValueError(f"{path}:{n}: {key} must be non-negative integer or null")
        if r.get("reported_tokens") is not None and (
            r.get("input_tokens") is not None or r.get("output_tokens") is not None
        ):
            raise ValueError(f"{path}:{n}: avoid double-counting reported_tokens")
        raw_cost = r.get("api_cost_usd")
        if raw_cost is not None:
            if isinstance(raw_cost, bool):
                raise ValueError(f"{path}:{n}: invalid API cost")
            try:
                amt = Decimal(str(raw_cost))
            except InvalidOperation as exc:
                raise ValueError(f"{path}:{n}: invalid API cost") from exc
            if not amt.is_finite() or amt < 0:
                raise ValueError(f"{path}:{n}: cost must be finite and non-negative")
            if r["source_type"] != "metered_api" and amt != 0:
                raise ValueError(f"{path}:{n}: non-metered source cannot have a positive API bill")
        rows.append(r)
    if not rows:
        raise ValueError(f"{path}: no usage events")
    ids = {r["run_id"] for r in rows}
    if len(ids) != 1:
        raise ValueError(f"{path}: expected one run ID, found {sorted(ids)}")
    return rows

def summarize(rows):
    stages = defaultdict(lambda: {
        "calls": 0, "known_tokens": 0, "unknown_token_calls": 0,
        "charges": Decimal("0"), "unknown_cost_calls": 0,
    })
    for r in rows:
        s = stages[r["stage"]]
        s["calls"] += 1
        if r.get("reported_tokens") is not None:
            tokens = r["reported_tokens"]
        elif r.get("input_tokens") is not None and r.get("output_tokens") is not None:
            tokens = r["input_tokens"] + r["output_tokens"]
        else:
            tokens = None
        if tokens is None:
            s["unknown_token_calls"] += 1
        else:
            s["known_tokens"] += tokens
        if r.get("api_cost_usd") is None:
            s["unknown_cost_calls"] += 1
        else:
            s["charges"] += Decimal(str(r["api_cost_usd"]))
    return stages

def summary_total(stages):
    total = {
        "calls": 0, "known_tokens": 0, "unknown_token_calls": 0,
        "charges": Decimal("0"), "unknown_cost_calls": 0
    }
    for stage in stages.values():
        for key in total:
            total[key] += stage[key]
    return total

def token_text(stage):
    if stage is None:
        return "NO DATA"
    n = stage["known_tokens"]
    missing = stage["unknown_token_calls"]
    return f"{n:,}" if missing == 0 else f"at least {n:,} ({missing} unknown calls)"

def cost_text(stage):
    if stage is None:
        return "NO DATA"
    if stage["unknown_cost_calls"]:
        return f"unknown ({stage['unknown_cost_calls']} unpriced calls)"
    return f"${stage['charges']:.6f}"

def render(before, after):
    b, a = summarize(before), summarize(after)
    bt, at = summary_total(b), summary_total(a)
    lines = [
        "# Before / after pipeline usage and cost",
        "",
        "**Source:** actual stage logs, not assumed prices. Confirm comparable task and QA outcomes separately.",
        "",
        f"**Before run ID:** {before[0]['run_id']}",
        f"**After run ID:** {after[0]['run_id']}",
        "",
        "| Stage | Before tokens | After tokens | Before API charge | After API charge |",
        "|---|---:|---:|---|---|",
    ]
    for stage in sorted(set(b) | set(a)):
        lines.append(
            f"| {stage} | {token_text(b.get(stage))} | {token_text(a.get(stage))} | "
            f"{cost_text(b.get(stage))} | {cost_text(a.get(stage))} |"
        )
    lines.append(
        f"| **TOTAL** | **{token_text(bt)}** | **{token_text(at)}** | "
        f"**{cost_text(bt)}** | **{cost_text(at)}** |"
    )
    lines.append("")
    if not bt["unknown_token_calls"] and not at["unknown_token_calls"] and bt["known_tokens"]:
        diff = at["known_tokens"] - bt["known_tokens"]
        pct = -diff / bt["known_tokens"] * 100
        lines.append(f"**Measured token change:** {diff:+,} tokens ({pct:.2f}% reduction; negative means increase).")
    else:
        lines.append("**Measured token change:** unknown; one or more calls have missing token usage.")
    if not bt["unknown_cost_calls"] and not at["unknown_cost_calls"]:
        lines.append(
            f"**Actual logged metered API spend:** before ${bt['charges']:.6f}, after ${at['charges']:.6f}."
        )
    else:
        lines.append("**Actual metered API spend:** unknown; do not invent missing billing data.")
    for label, stages in (("Before", b), ("After", a)):
        known = {key: val for key, val in stages.items() if not val["unknown_token_calls"]}
        if known:
            largest = max(known, key=lambda key: known[key]["known_tokens"])
            lines.append(f"**{label} largest fully measured stage:** {largest} ({known[largest]['known_tokens']:,} tokens).")
    lines += [
        "",
        "## Quality and comparability evidence (fill in from the real runs)",
        "- Exact task and input hash: PENDING",
        "- Isolated optimization change: PENDING",
        "- Identical model and inference settings: PENDING",
        "- QA accuracy and acceptance results: PENDING",
        "- Subscription overhead is separate from per-call API charges.",
        "- Local inference may have zero external API fees, but not zero electricity or hardware cost.",
        "- Human decision on solo developer sustainability: PENDING",
        "",
    ]
    return "\n".join(lines)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--before", required=True)
    parser.add_argument("--after", required=True)
    parser.add_argument("--out", required=True)
    args = parser.parse_args()
    before, after = parse_rows(args.before), parse_rows(args.after)
    if before[0]["run_id"] == after[0]["run_id"]:
        raise ValueError("Baseline and optimized run IDs must differ.")
    output = Path(args.out)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(render(before, after), encoding="utf-8")
    print(f"Wrote {output} using {len(before)} + {len(after)} real usage events; separately verify QA equivalence.")

if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError) as exc:
        raise SystemExit(f"ERROR: {exc}")

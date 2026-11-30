#!/usr/bin/env python3
"""Tower Elite ELVTR 3-agent raw orchestrator. Standard library only.

Three distinct agents with explicit sequential handoffs: Architect -> Engineer -> QA.
Default --demo runs deterministic stand-ins for the model response: it demonstrates
THE ORCHESTRATION, NOT genuine AI inference. Optional --ollama requires explicit
manual approval and Node 1 sandbox, only connects to local 127.0.0.1:11434.
No Unreal files are modified; only artifacts/ and evidence/ in this package.
"""
import argparse
import csv
import hashlib
import io
import json
import os
from pathlib import Path
import sys
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
WEAPON_FIELDS = ["---", "Damage", "RechargeSeconds", "RuleSource"]


def dump(value):
    return json.dumps(value, indent=2, sort_keys=True) + "\n"


def sha(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def require(cond, message):
    if not cond:
        raise ValueError(message)


def load_rules():
    p = ROOT / "inputs" / "combat_rules.json"
    data = json.loads(p.read_text(encoding="utf-8"))
    require(data.get("game") == "Tower Elite", "wrong game")
    require(len(data.get("weapons", [])) == 2, "expected two weapon rows")
    require({w["name"] for w in data["weapons"]} == {"FlameCannon", "FreezeCannon"}, "unknown weapon")
    for w in data["weapons"]:
        require(isinstance(w["damage"], (int, float)) and w["damage"] > 0, "bad damage")
        require(isinstance(w["recharge_seconds"], (int, float)) and w["recharge_seconds"] > 0, "bad recharge")
    return data


class LocalOllama:
    """Optional live model backend. Never runs without explicit Node 1 approval."""
    def __init__(self, model):
        require(sys.platform.startswith("linux"), "model execution only permitted on Linux Node 1")
        require(os.getenv("TE_CREW_SANDBOX") == "node1", "TE_CREW_SANDBOX=node1 required")
        require(bool(os.getenv("TE_CREW_APPROVAL_ID")), "TE_CREW_APPROVAL_ID required")
        self.model = model

    def ask(self, role, task, payload):
        request = {
            "model": self.model,
            "stream": False,
            "format": "json",
            "options": {"temperature": 0},
            "messages": [
                {"role": "system", "content": f"You are the Tower Elite {role}. Produce strictly a JSON object. Preserve the provided approved rules. No tools, edits, or external actions."},
                {"role": "user", "content": task + "\nINPUT:\n" + dump(payload)}
            ],
        }
        req = urllib.request.Request("http://127.0.0.1:11434/api/chat", data=json.dumps(request).encode(),
                                     headers={"Content-Type": "application/json"}, method="POST")
        with urllib.request.urlopen(req, timeout=60) as resp:
            result = json.load(resp)
        return json.loads(result["message"]["content"])


class LeadArchitectAgent:
    name = "01 Lead Architect"
    def run(self, rules, backend=None):
        # Coordinator checks the plan even if a model generates it.
        expected = {"game": "Tower Elite", "objective": "Create Revision K combat reference and QA artifacts",
                    "handoffs": ["02 Systems Engineer", "03 QA Validator"],
                    "allowed_files": ["DT_TE_WeaponReference.csv", "TE_CombatTestCases.json"],
                    "requirements": ["Flame 12.5 / 5 s", "Freeze 7.5 / 3 s", "Thermal Shock +12.5 within 2 s", "Shield blocks Flame/Freeze"]}
        output = (backend.ask(self.name, "Create a JSON implementation plan preserving these exact keys and values: " + dump(expected), rules)
                  if backend else expected)
        require(output == expected, "Architect response violated approved contract")
        return output


class SystemsEngineerAgent:
    name = "02 Systems Engineer"
    def run(self, rules, plan, backend=None):
        require(plan["game"] == "Tower Elite", "plan game mismatch")
        rows = [
            {"---": w["name"], "Damage": w["damage"], "RechargeSeconds": w["recharge_seconds"], "RuleSource": "Revision K"}
            for w in rules["weapons"]
        ]
        cases = [
            {"id": "TE-RK-01", "situation": "Flame direct hit, no projected shield", "expected_damage": 12.5},
            {"id": "TE-RK-02", "situation": "Freeze direct hit, no projected shield", "expected_damage": 7.5},
            {"id": "TE-RK-03", "situation": "Freeze then Flame on same module within 2 seconds", "expected_damage": 32.5},
            {"id": "TE-RK-04", "situation": "Freeze hit against active projected Shield Generator field", "expected_damage": 0.0},
            {"id": "TE-RK-05", "situation": "Flame hit against active projected Shield Generator field", "expected_damage": 0.0}
        ]
        expected = {"table_rows": rows, "test_cases": cases}
        output = (backend.ask(self.name, "Produce precisely this game-design data JSON, with table_rows and test_cases: " + dump(expected),
                              {"rules": rules, "plan": plan}) if backend else expected)
        require(isinstance(output, dict) and set(output) == {"table_rows", "test_cases"}, "Engineer contract invalid")
        return output


class QAValidatorAgent:
    name = "03 QA Validator"
    def run(self, rules, plan, engineer, backend=None):
        violations = []
        expected_weapons = {w["name"]: w for w in rules["weapons"]}
        rows = engineer.get("table_rows")
        cases = engineer.get("test_cases")
        if not isinstance(rows, list) or len(rows) != 2:
            violations.append("Exactly two weapon rows required")
        else:
            seen = set()
            for row in rows:
                if not isinstance(row, dict) or set(row) != set(WEAPON_FIELDS):
                    violations.append("Invalid table row schema"); continue
                w = expected_weapons.get(row["---"])
                if not w or row["---"] in seen:
                    violations.append("Unknown or duplicate weapon"); continue
                seen.add(row["---"])
                if row["Damage"] != w["damage"] or row["RechargeSeconds"] != w["recharge_seconds"] or row["RuleSource"] != "Revision K":
                    violations.append(f"Rule mismatch for {row['---']}")
        expected_cases = {"TE-RK-01": 12.5, "TE-RK-02": 7.5, "TE-RK-03": 32.5, "TE-RK-04": 0.0, "TE-RK-05": 0.0}
        if not isinstance(cases, list) or len(cases) != 5:
            violations.append("Five reference cases required")
        else:
            seen = set()
            for c in cases:
                if not isinstance(c, dict) or set(c) != {"id", "situation", "expected_damage"}:
                    violations.append("Invalid test case schema"); continue
                if c["id"] not in expected_cases or c["id"] in seen or c["expected_damage"] != expected_cases[c["id"]]:
                    violations.append("Incorrect or duplicate test expectation")
                seen.add(c["id"])
            if seen != set(expected_cases):
                violations.append("Missing reference scenario")
        if rules["thermal_shock"]["bonus_damage"] != 12.5 or rules["thermal_shock"]["window_seconds"] != 2.0:
            violations.append("Thermal Shock source is inconsistent")
        expected = {"agent": self.name, "game": "Tower Elite", "verdict": "PASS" if not violations else "FAIL",
                    "findings": violations, "checked_weapon_rows": len(rows) if isinstance(rows, list) else 0,
                    "checked_test_cases": len(cases) if isinstance(cases, list) else 0,
                    "unreal_integration": "NOT RUN — review and import require separate approval"}
        if backend:
            # Model participates in QA but deterministic validator remains an independent veto.
            opinion = backend.ask(self.name, "Independently review the engineer output. Return JSON with verdict (PASS or FAIL), findings array, and summary.",
                                  {"rules": rules, "plan": plan, "engineer": engineer})
            require(isinstance(opinion, dict) and opinion.get("verdict") in {"PASS", "FAIL"}, "Model QA invalid")
            expected["model_qa_verdict"] = opinion["verdict"]
            if opinion["verdict"] != "PASS":
                expected["verdict"] = "FAIL"
                expected["findings"].append("Model QA veto: " + str(opinion.get("findings", []))[:500])
        return expected


def run(mode="demo", model=""):
    rules = load_rules()
    backend = LocalOllama(model) if mode == "ollama" else None
    stages = []
    try:
        plan = LeadArchitectAgent().run(rules, backend)
        stages.append({"agent": LeadArchitectAgent.name, "status": "PASS", "output_sha256": sha(dump(plan))})
        eng = SystemsEngineerAgent().run(rules, plan, backend)
        stages.append({"agent": SystemsEngineerAgent.name, "status": "PASS", "output_sha256": sha(dump(eng))})
        qa = QAValidatorAgent().run(rules, plan, eng, backend)
        stages.append({"agent": QAValidatorAgent.name, "status": qa["verdict"], "output_sha256": sha(dump(qa))})
        require(qa["verdict"] == "PASS", "QA validation failed: " + "; ".join(qa["findings"]))
        artifacts = ROOT / "artifacts"; artifacts.mkdir(exist_ok=True)
        evidence = ROOT / "evidence"; evidence.mkdir(exist_ok=True)
        output = io.StringIO(newline="")
        writer = csv.DictWriter(output, fieldnames=WEAPON_FIELDS, lineterminator="\n")
        writer.writeheader(); writer.writerows(eng["table_rows"])
        (artifacts / "DT_TE_WeaponReference.csv").write_text(output.getvalue(), encoding="utf-8", newline="")
        (artifacts / "TE_CombatTestCases.json").write_text(dump({"game": "Tower Elite", "cases": eng["test_cases"]}), encoding="utf-8")
        (artifacts / "QA_Report.json").write_text(dump(qa), encoding="utf-8")
        (evidence / "run_summary.json").write_text(dump({"game": "Tower Elite", "run_mode": mode,
                    "three_agent_handoffs": stages, "status": "PASS", "unreal_validation": "NOT RUN"}), encoding="utf-8")
        return True
    except Exception as e:
        (ROOT / "evidence").mkdir(exist_ok=True)
        (ROOT / "evidence" / "run_summary.json").write_text(dump({"run_mode": mode, "status": "FAIL", "reason": str(e), "stages": stages}), encoding="utf-8")
        raise


def main():
    parser = argparse.ArgumentParser(description="Tower Elite 3-agent raw orchestration")
    parser.add_argument("--demo", action="store_true", help="Offline deterministic simulated agents; no model inference")
    parser.add_argument("--ollama", action="store_true", help="Live 3-agent local model execution: Node 1 approval required")
    parser.add_argument("--model", default="", help="Installed Ollama model name for --ollama")
    args = parser.parse_args()
    if args.ollama and (args.demo or not args.model):
        parser.error("--ollama requires --model NAME and may not be combined with --demo")
    if not args.ollama and not args.demo:
        parser.error("Select either --demo or --ollama; no automatic model calls")
    try:
        ok = run("ollama" if args.ollama else "demo", args.model)
        print("PASS: 3-agent workflow completed; outputs in artifacts/; evidence in evidence/" if ok else "FAIL")
        return 0
    except Exception as exc:
        print("FAIL: " + str(exc), file=sys.stderr)
        return 1

if __name__ == "__main__":
    raise SystemExit(main())

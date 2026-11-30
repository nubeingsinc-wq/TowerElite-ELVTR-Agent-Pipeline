import json
import unittest
from crew.crew import LeadArchitectAgent, SystemsEngineerAgent, QAValidatorAgent, load_rules, run, ROOT

class CrewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rules = load_rules()
        cls.plan = LeadArchitectAgent().run(cls.rules)
        cls.eng = SystemsEngineerAgent().run(cls.rules, cls.plan)

    def test_tower_elite_connection(self):
        self.assertEqual(self.plan["game"], "Tower Elite")

    def test_3_agents_distinct(self):
        self.assertEqual(len({LeadArchitectAgent.name, SystemsEngineerAgent.name, QAValidatorAgent.name}), 3)

    def test_architect_handoffs(self):
        self.assertEqual(self.plan["handoffs"], ["02 Systems Engineer", "03 QA Validator"])

    def test_engineer_produces_two_rows(self):
        self.assertEqual(len(self.eng["table_rows"]), 2)

    def test_engineer_produces_five_game_scenarios(self):
        self.assertEqual(len(self.eng["test_cases"]), 5)

    def test_qa_validated(self):
        self.assertEqual(QAValidatorAgent().run(self.rules, self.plan, self.eng)["verdict"], "PASS")

    def test_qa_rejects_tampering(self):
        altered = json.loads(json.dumps(self.eng))
        altered["table_rows"][0]["Damage"] = 9999
        self.assertEqual(QAValidatorAgent().run(self.rules, self.plan, altered)["verdict"], "FAIL")

    def test_qa_rejects_bad_combo(self):
        altered = json.loads(json.dumps(self.eng))
        altered["test_cases"][2]["expected_damage"] = 20
        self.assertEqual(QAValidatorAgent().run(self.rules, self.plan, altered)["verdict"], "FAIL")

    def test_run_records_each_agent(self):
        self.assertTrue(run("demo"))
        summary = json.loads((ROOT/"evidence"/"run_summary.json").read_text())
        self.assertEqual(summary["status"], "PASS")
        self.assertEqual(len(summary["three_agent_handoffs"]), 3)
        self.assertEqual(summary["run_mode"], "demo")

    def test_generated_csv_and_json(self):
        self.assertTrue(run("demo"))
        self.assertIn("FlameCannon,12.5,5.0,Revision K", (ROOT/"artifacts"/"DT_TE_WeaponReference.csv").read_text())
        self.assertEqual(len(json.loads((ROOT/"artifacts"/"TE_CombatTestCases.json").read_text())["cases"]), 5)

if __name__ == "__main__":
    unittest.main()

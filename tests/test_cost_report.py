"""Synthetic unit tests: not an actual measured pipeline optimization."""
import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from cost_report import summarize, summary_total, render

class CostReportTests(unittest.TestCase):
    def test_unknown_cost_stays_unknown(self):
        rows = [{"run_id":"test", "stage":"qa", "source_type":"subscription",
                 "reported_tokens":7, "api_cost_usd":None}]
        total = summary_total(summarize(rows))
        self.assertEqual(total["known_tokens"], 7)
        self.assertEqual(total["unknown_cost_calls"], 1)

    def test_synthetic_reduction(self):
        before = [{"run_id":"synth_before","stage":"qa","source_type":"local_inference",
                   "reported_tokens":10,"api_cost_usd":0}]
        after = [{"run_id":"synth_after","stage":"qa","source_type":"local_inference",
                  "reported_tokens":8,"api_cost_usd":0}]
        report = render(before, after)
        self.assertIn("20.00% reduction", report)
        self.assertIn("Subscription overhead", report)

if __name__ == "__main__":
    unittest.main()

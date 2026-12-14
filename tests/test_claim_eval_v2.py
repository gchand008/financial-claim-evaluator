import json
import unittest
from decimal import Decimal, localcontext
from pathlib import Path

from claim_eval_v2 import FinancialFact, evaluate

CASES = json.loads((Path(__file__).resolve().parents[1] / "synthetic_cases_v2.json").read_text(encoding="utf-8"))


def make_fact(overrides):
    fields = {**CASES["base_fact"], **overrides}
    fields["amount"] = Decimal(fields["amount"])
    return FinancialFact(**fields)


class SyntheticCases(unittest.TestCase):
    def test_labeled_examples(self):
        for case in CASES["cases"]:
            with self.subTest(case=case["name"]):
                result = evaluate(make_fact(case["claim"]), [make_fact(f) for f in case["evidence"]])
                self.assertEqual(result.status, case["expected"])

    def test_exponent_conversion_does_not_round_to_decimal_context(self):
        claim = make_fact({"amount": "123456789.123456789", "scale": 6})
        evidence = make_fact({"amount": "123456789123456.789", "scale": 0})
        with localcontext() as context:
            context.prec = 4
            self.assertEqual(evaluate(claim, [evidence]).status, "supported")
            different = make_fact({"amount": "123456789123456.788", "scale": 0})
            self.assertEqual(evaluate(claim, [different]).status, "contradicted")

    def test_rejects_missing_identifiers_and_invalid_amounts_and_scales(self):
        for overrides in ({"entity_id": " "}, {"source_id": ""}, {"amount": "NaN"},
                          {"amount": "Infinity"}, {"scale": 2}, {"scale": True}, {"scale": "6"}):
            with self.subTest(overrides=overrides), self.assertRaises(ValueError):
                make_fact(overrides)

    def test_no_evidence_is_missing(self):
        self.assertEqual(evaluate(make_fact({}), []).status, "missing_evidence")

    def test_scaling_does_not_overflow_decimal_exponent(self):
        extreme = make_fact({"amount": "1e999999999999999999", "scale": 9})
        self.assertEqual(evaluate(extreme, [extreme]).status, "supported")

    def test_signed_zero_and_trailing_zeros_normalize_exactly(self):
        self.assertEqual(evaluate(make_fact({"amount": "-0.00", "scale": 9}),
                                  [make_fact({"amount": "0", "scale": 0})]).status, "supported")
        self.assertEqual(evaluate(make_fact({"amount": "1.2000", "scale": 6}),
                                  [make_fact({"amount": "1200000.00", "scale": 0})]).status, "supported")


if __name__ == "__main__":
    unittest.main()

import unittest
from decimal import Decimal

from claim_eval import FinancialFact, decimal_amount, evaluate


def fact(amount="123.45", source="filing-1", metric="revenue", period="FY2025", currency="USD"):
    return FinancialFact(metric, period, currency, decimal_amount(amount), source)


class EvaluationTests(unittest.TestCase):
    def test_exact_decimal_match_and_normalized_text(self):
        self.assertEqual(evaluate(fact(), [fact("123.450", metric=" Revenue ", currency="usd")]).status, "supported")

    def test_missing_citation_is_not_satisfied_by_other_source(self):
        self.assertEqual(evaluate(fact(), [fact(source="other")]).status, "missing_evidence")

    def test_different_period_currency_or_metric_is_incomparable(self):
        for evidence in (fact(period="FY2024"), fact(currency="EUR"), fact(metric="profit")):
            with self.subTest(evidence=evidence):
                self.assertEqual(evaluate(fact(), [evidence]).status, "incomparable")

    def test_mismatch_and_conflicting_evidence_are_contradictions(self):
        self.assertEqual(evaluate(fact(), [fact("123.46")]).status, "contradicted")
        self.assertEqual(evaluate(fact(), [fact(), fact("123.46")]).status, "contradicted")

    def test_invalid_values_rejected(self):
        for amount in ("NaN", "Infinity", "abc"):
            with self.subTest(amount=amount), self.assertRaises(ValueError):
                decimal_amount(amount)
        with self.assertRaises(ValueError):
            fact(source=" ")
        with self.assertRaises(ValueError):
            FinancialFact("revenue", "FY2025", "USD", Decimal("NaN"), "source")


if __name__ == "__main__":
    unittest.main()

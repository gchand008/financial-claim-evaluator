import unittest
from dataclasses import replace
from datetime import date, datetime
from decimal import Decimal, localcontext

from claim_eval_v3 import ContextFact, FilingCitation, ReportingPeriod, evaluate


YEAR_END = date(2025, 12, 31)
BASE = ContextFact(
    "entity:example", "us-gaap:OperatingIncomeLoss", "US-GAAP",
    ReportingPeriod(YEAR_END, date(2025, 1, 1)), "USD",
    FilingCitation("synthetic:original", "statement:operating-income"),
    Decimal("1.25"), 6,
)


class StrictContextTests(unittest.TestCase):
    def test_exact_scale_comparison_preserves_numeric_precision(self):
        evidence = replace(BASE, amount=Decimal("1250"), scale=3)
        with localcontext() as context:
            context.prec = 1
            self.assertEqual(evaluate(BASE, [evidence]).status, "supported")

    def test_source_never_falls_back_to_another_version_or_locator(self):
        for citation in (
            FilingCitation("synthetic:amendment", BASE.citation.locator),
            FilingCitation(BASE.citation.accession, "notes:different-fact"),
        ):
            with self.subTest(citation=citation):
                self.assertEqual(evaluate(BASE, [replace(BASE, citation=citation)]).status, "missing_evidence")

    def test_distinct_intervals_bases_entities_units_and_concepts_are_incomparable(self):
        cases = (
            replace(BASE, period=ReportingPeriod(YEAR_END, date(2025, 10, 1))),
            replace(BASE, period=ReportingPeriod(YEAR_END)),
            replace(BASE, accounting_basis="Adjusted"),
            replace(BASE, entity_id="entity:other"),
            replace(BASE, unit="CAD"),
            replace(BASE, concept_id="us-gaap:NetIncomeLoss"),
        )
        for item in cases:
            with self.subTest(item=item):
                self.assertEqual(evaluate(BASE, [item]).status, "incomparable")

    def test_conflicts_only_apply_to_comparable_cited_facts(self):
        different_amount = replace(BASE, amount=Decimal("1.26"))
        other_context = replace(different_amount, accounting_basis="Adjusted")
        self.assertEqual(evaluate(BASE, [different_amount]).status, "contradicted")
        self.assertEqual(evaluate(BASE, [BASE, different_amount]).status, "conflicting_evidence")
        self.assertEqual(evaluate(BASE, [BASE, other_context]).status, "supported")

    def test_invalid_or_missing_context_is_rejected(self):
        with self.assertRaises(ValueError):
            ReportingPeriod(date(2025, 1, 1), YEAR_END)
        with self.assertRaises(ValueError):
            ReportingPeriod(datetime(2025, 1, 1))
        with self.assertRaises(ValueError):
            FilingCitation("", BASE.citation.locator)
        for field, value in (("accounting_basis", ""), ("citation", None), ("amount", Decimal("NaN"))):
            with self.subTest(field=field), self.assertRaises(ValueError):
                replace(BASE, **{field: value})

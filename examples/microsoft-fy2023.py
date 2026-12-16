"""Compare a source-linked Microsoft FY2023 figure with supplied evidence."""
import sys
from dataclasses import replace
from datetime import date
from decimal import Decimal
from pathlib import Path

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root))
from claim_eval_v3 import ContextFact, FilingCitation, ReportingPeriod, evaluate

fact = ContextFact(
    "microsoft", "revenue", "US-GAAP",
    ReportingPeriod(date(2023, 6, 30), date(2022, 7, 1)), "USD",
    FilingCitation("microsoft-2023-annual-report", "income-statement:revenue:2023"),
    Decimal("211915"), 6,
)
assert evaluate(replace(fact, amount=Decimal("211.915"), scale=9), [fact]).status == "supported"
assert evaluate(replace(fact, amount=Decimal("212"), scale=9), [fact]).status == "contradicted"
print("matching amount: supported; different amount: contradicted")

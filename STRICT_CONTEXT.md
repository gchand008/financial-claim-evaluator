# Strict financial context prototype

`claim_eval_v3.py` is an opt-in Python interface for developers who can supply canonical identifiers and explicit provenance. The v1 and v2 interfaces remain available. The v2 fixture CLI still tests the v2 contract.

```python
from datetime import date
from decimal import Decimal

from claim_eval_v3 import ContextFact, FilingCitation, ReportingPeriod, evaluate

fact = ContextFact(
    entity_id="example:a",
    concept_id="us-gaap:OperatingIncomeLoss",
    accounting_basis="US-GAAP",
    period=ReportingPeriod(start=date(2025, 1, 1), end=date(2025, 12, 31)),
    unit="USD",
    citation=FilingCitation("synthetic:filing-a", "statement:operating-income"),
    amount=Decimal("1.25"),
    scale=6,
)
assert evaluate(fact, [fact]).status == "supported"
```

Use the exact accession for the cited filing version and a locator that identifies the reported fact in that filing. For an instant, omit the start. For a duration, supply both boundaries, including a start equal to the end for a one-day duration. Keep issuer, concept, basis and unit identifiers canonical. The evaluator compares identifiers exactly and applies no inference or unit conversion beyond the decimal scale.

A missing accession or locator match yields `missing_evidence`; a match with different financial context yields `incomparable`. Consistent comparable evidence is compared exactly. Conflicting comparable amounts remain explicit. Invalid objects fail validation before evaluation. A caller that strips dimensions, chooses the wrong locator, gives two filing versions the same identifier or supplies erroneous amounts can still get an invalid conclusion.

The implementation does not fetch or authenticate filings, resolve XBRL taxonomies or contexts, apply currency conversion, reconcile restatements, infer rounding precision or verify source extraction. The tests exercise synthetic inputs. Before real-data validation, freeze independently reviewed cases that retain filing identity and an auditable locator and measure false supports separately.

"""Experimental, strict structured comparison; this does not verify a source."""

from dataclasses import dataclass
from decimal import Decimal
from typing import Literal

Status = Literal[
    "supported", "contradicted", "conflicting_evidence", "missing_evidence", "incomparable"
]


@dataclass(frozen=True)
class FinancialFact:
    """One amount as reported, with a pre-resolved entity and an explicit scale.

    ``scale`` is a power of ten: 0 for units, 3 for thousands, 6 for millions,
    or 9 for billions. Entity and source IDs are case-sensitive identifiers.
    """

    entity_id: str
    metric: str
    period: str
    currency: str
    amount: Decimal
    scale: int
    source_id: str

    def __post_init__(self) -> None:
        for field in (self.entity_id, self.metric, self.period, self.currency, self.source_id):
            if not isinstance(field, str) or not field.strip():
                raise ValueError("identity and context fields must be nonempty strings")
        if not isinstance(self.amount, Decimal) or not self.amount.is_finite():
            raise ValueError("amount must be a finite Decimal")
        if type(self.scale) is not int or self.scale not in (0, 3, 6, 9):
            raise ValueError("scale must be 0, 3, 6, or 9")


@dataclass(frozen=True)
class Evaluation:
    status: Status
    reason: str


def _base_units(amount: Decimal, scale: int) -> tuple[int, tuple[int, ...], int]:
    """Normalize as a coefficient and unbounded exponent without Decimal arithmetic."""
    parts = amount.as_tuple()
    if not any(parts.digits):
        return (0, (0,), 0)
    end = len(parts.digits)
    while parts.digits[end - 1] == 0:
        end -= 1
    return (parts.sign, parts.digits[:end], parts.exponent + scale + len(parts.digits) - end)


def _context(fact: FinancialFact) -> tuple[str, str, str, str]:
    return (
        fact.entity_id,
        fact.metric.strip().casefold(),
        fact.period.strip().casefold(),
        fact.currency.strip().upper(),
    )


def evaluate(claim: FinancialFact, evidence: list[FinancialFact]) -> Evaluation:
    """Compare only matching-source facts with the same entity and context."""
    cited = [item for item in evidence if item.source_id == claim.source_id]
    if not cited:
        return Evaluation("missing_evidence", "No evidence has the cited source ID.")
    comparable = [item for item in cited if _context(item) == _context(claim)]
    if not comparable:
        return Evaluation("incomparable", "No cited fact matches entity, metric, period and currency.")
    amounts = {_base_units(item.amount, item.scale) for item in comparable}
    if len(amounts) > 1:
        return Evaluation("conflicting_evidence", "Comparable cited facts disagree with each other.")
    if _base_units(claim.amount, claim.scale) not in amounts:
        return Evaluation("contradicted", "The comparable cited amount differs from the claim.")
    return Evaluation("supported", "All comparable cited amounts match the claim exactly.")

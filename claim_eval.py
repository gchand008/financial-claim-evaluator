"""Compare a structured financial claim to explicitly cited evidence.

This is a deterministic check of supplied structured fields, not a fact checker.
"""

from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from typing import Literal

Status = Literal["supported", "contradicted", "missing_evidence", "incomparable"]


@dataclass(frozen=True)
class FinancialFact:
    metric: str
    period: str
    currency: str
    amount: Decimal
    source_id: str

    def __post_init__(self) -> None:
        if not all(isinstance(value, str) and value.strip() for value in (
            self.metric, self.period, self.currency, self.source_id
        )):
            raise ValueError("metric, period, currency and source_id must be nonempty strings")
        if not isinstance(self.amount, Decimal) or not self.amount.is_finite():
            raise ValueError("amount must be a finite Decimal")


@dataclass(frozen=True)
class Evaluation:
    status: Status
    reason: str


def evaluate(claim: FinancialFact, evidence: list[FinancialFact]) -> Evaluation:
    """Check only evidence with the exact source ID named by the claim.

    Match metric and period case-insensitively and currency by ISO-like code;
    units must already be normalized by the caller. Conflicting comparable
    evidence is surfaced, even when one record agrees with the claim.
    """
    cited = [item for item in evidence if item.source_id == claim.source_id]
    if not cited:
        return Evaluation("missing_evidence", "The cited source ID was not supplied.")
    comparable = [item for item in cited if (
        item.metric.strip().casefold(), item.period.strip().casefold(), item.currency.strip().upper()
    ) == (claim.metric.strip().casefold(), claim.period.strip().casefold(), claim.currency.strip().upper())]
    if not comparable:
        return Evaluation("incomparable", "Cited evidence does not match metric, period, and currency.")
    if any(item.amount != claim.amount for item in comparable):
        return Evaluation("contradicted", "At least one comparable cited record disagrees with the amount.")
    return Evaluation("supported", "All comparable cited records match the amount exactly.")


def decimal_amount(value: str) -> Decimal:
    """Parse an exact decimal string; reject non-finite numeric values."""
    try:
        amount = Decimal(value)
    except (InvalidOperation, ValueError, TypeError) as exc:
        raise ValueError("amount must be a decimal string") from exc
    if not amount.is_finite():
        raise ValueError("amount must be finite")
    return amount

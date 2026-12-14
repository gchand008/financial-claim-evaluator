"""Opt-in financial comparison with versioned citations and typed reporting periods."""

from dataclasses import dataclass
from datetime import date
from decimal import Decimal

from claim_eval_v2 import Evaluation, _base_units


def _check_id(value: str) -> None:
    if not isinstance(value, str) or not value or value != value.strip():
        raise ValueError("Identifiers must be nonempty, canonical strings.")


@dataclass(frozen=True)
class FilingCitation:
    """Exact filing version and stable fact locator supplied by the caller."""

    accession: str
    locator: str

    def __post_init__(self) -> None:
        _check_id(self.accession)
        _check_id(self.locator)


@dataclass(frozen=True)
class ReportingPeriod:
    """An instant if start is None, otherwise a closed reporting interval."""

    end: date
    start: date | None = None

    def __post_init__(self) -> None:
        if type(self.end) is not date or (self.start is not None and type(self.start) is not date):
            raise ValueError("Reporting period boundaries must be calendar dates.")
        if self.start is not None and self.start > self.end:
            raise ValueError("The reporting interval start must precede or equal its end.")


@dataclass(frozen=True)
class ContextFact:
    """A numerical fact with normalized context and a versioned citation."""

    entity_id: str
    concept_id: str
    accounting_basis: str
    period: ReportingPeriod
    unit: str
    citation: FilingCitation
    amount: Decimal
    scale: int

    def __post_init__(self) -> None:
        for value in (self.entity_id, self.concept_id, self.accounting_basis, self.unit):
            _check_id(value)
        if not isinstance(self.period, ReportingPeriod) or not isinstance(self.citation, FilingCitation):
            raise ValueError("A reporting period and exact filing citation are required.")
        if not isinstance(self.amount, Decimal) or not self.amount.is_finite():
            raise ValueError("Amount must be a finite Decimal.")
        if type(self.scale) is not int or self.scale not in (0, 3, 6, 9):
            raise ValueError("Scale must be 0, 3, 6, or 9.")

    def _context(self) -> tuple[str, str, str, ReportingPeriod, str]:
        return self.entity_id, self.concept_id, self.accounting_basis, self.period, self.unit


def evaluate(claim: ContextFact, evidence: list[ContextFact]) -> Evaluation:
    """Check precisely the cited fact and never substitute another filing version."""
    cited = [fact for fact in evidence if fact.citation == claim.citation]
    if not cited:
        return Evaluation("missing_evidence", "The exact accession and locator were not supplied.")
    comparable = [fact for fact in cited if fact._context() == claim._context()]
    if not comparable:
        return Evaluation("incomparable", "Cited evidence has a different financial context.")
    amounts = {_base_units(fact.amount, fact.scale) for fact in comparable}
    if len(amounts) > 1:
        return Evaluation("conflicting_evidence", "Comparable cited facts have different amounts.")
    if _base_units(claim.amount, claim.scale) not in amounts:
        return Evaluation("contradicted", "The comparable cited amount differs from the claim.")
    return Evaluation("supported", "The comparable cited amount matches exactly.")

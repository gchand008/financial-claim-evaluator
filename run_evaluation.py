"""Run the v2 evaluator against an explicitly labeled synthetic fixture."""

import argparse
import hashlib
import json
import sys
from dataclasses import fields
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import get_args

from claim_eval_v2 import FinancialFact, Status, evaluate


DEFAULT_FIXTURE = Path(__file__).with_name("synthetic_cases_v2.json")
FACT_FIELDS = {field.name for field in fields(FinancialFact)}
STATUSES = get_args(Status)


def _unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON key {key!r}")
        result[key] = value
    return result


def _object(value, required, optional=()):
    if not isinstance(value, dict):
        raise ValueError("expected a JSON object")
    missing = set(required) - value.keys()
    unknown = value.keys() - set(required) - set(optional)
    if missing or unknown:
        raise ValueError(f"unexpected fields: missing {sorted(missing)}, unknown {sorted(unknown)}")
    return value


def _fact(base, overrides):
    fields_by_name = {**base, **_object(overrides, (), FACT_FIELDS)}
    amount = fields_by_name["amount"]
    if not isinstance(amount, str):
        raise ValueError("amount must be a decimal string")
    try:
        fields_by_name["amount"] = Decimal(amount)
    except InvalidOperation as error:
        raise ValueError("amount must be a decimal string") from error
    return FinancialFact(**fields_by_name)


def evaluate_fixture(data: bytes) -> dict:
    """Validate a v2 fixture and return the same report for the same input bytes."""
    fixture = _object(
        json.loads(data.decode("utf-8-sig"), object_pairs_hook=_unique_object),
        {"base_fact", "cases"},
        {"description"},
    )
    if "description" in fixture and not isinstance(fixture["description"], str):
        raise ValueError("description must be a string")
    base = _object(fixture["base_fact"], FACT_FIELDS)
    _fact(base, {})
    cases = fixture["cases"]
    if not isinstance(cases, list) or not cases:
        raise ValueError("cases must be a nonempty array")

    seen_names = set()
    results = []
    for index, raw_case in enumerate(cases, start=1):
        try:
            case = _object(raw_case, {"name", "claim", "evidence", "expected"})
            name = case["name"]
            if not isinstance(name, str) or not name.strip() or name in seen_names:
                raise ValueError("name must be a nonempty, unique string")
            seen_names.add(name)
            expected = case["expected"]
            if expected not in STATUSES:
                raise ValueError(f"unknown expected status {expected!r}")
            if not isinstance(case["evidence"], list):
                raise ValueError("evidence must be an array")
            result = evaluate(_fact(base, case["claim"]), [_fact(base, item) for item in case["evidence"]])
        except ValueError as error:
            raise ValueError(f"case {index}: {error}") from error
        results.append({"name": name, "expected": expected, "actual": result.status, "reason": result.reason})

    matched = sum(case["expected"] == case["actual"] for case in results)
    return {
        "fixture_format": "financial-claim-eval-v2",
        "fixture_sha256": hashlib.sha256(data).hexdigest(),
        "scope": "Synthetic labeled fixture agreement",
        "total": len(results),
        "matched": matched,
        "mismatched": len(results) - matched,
        "cases": results,
    }


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("fixture", nargs="?", type=Path, default=DEFAULT_FIXTURE, help="UTF-8 JSON fixture (default: synthetic_cases_v2.json)")
    args = parser.parse_args(argv)
    try:
        report = evaluate_fixture(args.fixture.read_bytes())
    except (OSError, ValueError) as error:
        parser.exit(2, f"{parser.prog}: invalid fixture: {error}\n")
    print(json.dumps(report, indent=2))
    return int(report["mismatched"] != 0)


if __name__ == "__main__":
    raise SystemExit(main())

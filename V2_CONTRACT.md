# Experimental v2: entity-aware financial comparison

This separate module preserves the initial prototype unchanged. It compares caller-supplied structured claims against cited structured evidence; it does not extract or verify source material and does not provide investment advice.

## Proposed contract

- Every fact requires a nonempty, pre-resolved, case-sensitive `entity_id` and `source_id`. Identifiers are compared exactly; no aliases or identity resolution are attempted.
- Metric and period labels are trimmed and case-folded; currency is trimmed and uppercased. There is no fiscal-calendar, metric, accounting-basis, or currency conversion logic. Callers must provide genuinely comparable labels and contexts.
- Amounts must be finite `Decimal` values. Explicit scale is 0, 3, 6, or 9, meaning units, thousands, millions, or billions. Scaling uses an exact normalized coefficient and integer exponent, independent of the current decimal precision and without constructing an out-of-range Decimal exponent. No rounding tolerance is applied.
- Only evidence from the exact cited source, matching entity, metric, period and currency, is considered comparable.
- Statuses: `missing_evidence` (no cited source), `incomparable` (cited source, no matching context), `conflicting_evidence` (matching facts contain different amounts), `contradicted` (consistent matching evidence differs from claim), or `supported` (all matching evidence agrees exactly).
- A match means agreement with the supplied structured records, not that the source is authentic or the assertion is true. Input selection, units, entity identity, accounting basis, restatements, time semantics and extraction errors can still invalidate a comparison.

## Synthetic validation

[synthetic_cases_v2.json](synthetic_cases_v2.json) contains 16 hand-labeled examples. They were created alongside the implementation and are not an independent benchmark. Tests also cover low-precision Decimal contexts, extreme exponents, signed zero, invalid inputs, and empty evidence.

```powershell
python -B -m unittest discover -s tests -v
```

## Next steps

Review domain semantics and create an independently reviewed, versioned dataset before making accuracy or novelty claims. Compare documented features of existing evaluation systems. Consider explicit filing version, entity taxonomy, units, period intervals, accounting basis and rounding policy before handling real financial data.

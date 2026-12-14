# Reproduce the v2 fixture evaluation

Run from the project directory with Python 3.10 or later. The runner uses the standard library and the existing v2 comparison logic.

```powershell
python -B run_evaluation.py
python -B run_evaluation.py path/to/another_fixture.json
python -B -m unittest discover -s tests -v
```

The default fixture contains 16 hand-labeled synthetic cases covering all five evaluator statuses. Standard output is a JSON report with the fixture's SHA-256 digest, label agreement totals, and each case's expected status, actual status and evaluator reason. The report follows fixture order and excludes machine paths and timestamps.

Exit status is **0** when all labels match, **1** when any label differs, and **2** when the fixture or command is invalid. An invalid fixture yields an error on standard error before the runner writes a report.

Use the [bundled example](synthetic_cases_v2.json) as the input template. Each case defines an identifying name, claim overrides, an array of evidence overrides and an expected status. The claim and evidence inherit the base fact, and amounts use decimal strings to preserve their exact value. See the [v2 contract](V2_CONTRACT.md) for the matching rules and expected statuses.

The report measures agreement with the supplied fixture labels. The bundled labels were written alongside the evaluator. Real-company accuracy, source authenticity, independent benchmark performance and cross-model comparisons remain outside this result.

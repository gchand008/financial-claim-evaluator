# Financial claim evaluator

Experimental preview for comparing structured financial claims against supplied evidence. The browser compares exact decimal coefficients using arbitrary-precision integers. No records are sent to a server by this application.

Open the site through a static web server:

```sh
python -m http.server 8000
```

Visit http://localhost:8000/demo.html. The default synthetic claim is 1.25 million and the supplied evidence is 1,250,000. Change the value, filing accession, dates or context and compare again.

The evaluator checks a supplied accession and locator, issuer, concept, basis, period and unit. It does not retrieve or authenticate filings, resolve entities or dimensions, convert currency, assess rounding or provide investment advice. Incorrect inputs can yield misleading outcomes. The synthetic cases are not an independently reviewed benchmark.

The Python v3 evaluator is included as the reference implementation. Run `python -m unittest discover -s tests -v` with Python 3.10+ and Node.js on PATH to test browser/Python parity and the original evaluator. The browser accepts decimal strings with up to 60 integer and 30 fractional digits and scales 0, 3, 6 or 9.

## Public preview

The interactive demonstration is available at https://gchand008.github.io/financial-claim-evaluator/demo.html.

## Public annual-report example

Run `python examples/microsoft-fy2023.py` with Python 3.10 or newer. Microsoft reported FY2023 revenue of $211,915 million in its [2023 annual report](https://www.microsoft.com/investor/reports/ar23/index.html). The example compares a supplied $211.915 billion claim and a $212 billion claim to that evidence. Exact comparison supports the former and marks the latter contradicted. A rounded claim may be acceptable under an explicit rounding rule, which this exact-comparison example does not apply. The evaluator does not retrieve or authenticate the filing.

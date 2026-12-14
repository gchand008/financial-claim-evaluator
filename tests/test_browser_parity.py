"""Compare browser results with the Python v3 evaluator."""
import json
import subprocess
import unittest
from dataclasses import asdict
from datetime import date
from decimal import Decimal
from pathlib import Path

from claim_eval_v3 import ContextFact, FilingCitation, ReportingPeriod, evaluate

ROOT = Path(__file__).resolve().parents[1]
BASE = {"entity":"entity:a","concept":"revenue","basis":"US-GAAP","start":"2025-01-01",
        "end":"2025-12-31","unit":"USD","accession":"filing:a","locator":"line:revenue",
        "amount":"1.2","scale":"6"}

def fact(item):
    return ContextFact(item["entity"], item["concept"], item["basis"],
        ReportingPeriod(date.fromisoformat(item["end"]), date.fromisoformat(item["start"]) if item["start"] else None),
        item["unit"], FilingCitation(item["accession"], item["locator"]),
        Decimal(item["amount"]), int(item["scale"]))

class BrowserParityTests(unittest.TestCase):
    def test_browser_matches_python_for_context_and_exact_decimal_cases(self):
        cases = [
            (BASE, [{**BASE,"amount":"1200000","scale":"0"}]),
            (BASE, [{**BASE,"amount":"1200001","scale":"0"}]),
            (BASE, [{**BASE,"accession":"other"}]),
            (BASE, [{**BASE,"basis":"adjusted"}]),
            (BASE, []),
            (BASE, [BASE,{**BASE,"amount":"1.3"}]),
            ({**BASE,"amount":"-0.000","scale":"9"}, [{**BASE,"amount":"0","scale":"0"}]),
            ({**BASE,"amount":"999999999999999999999999999999.12345678901234567890","scale":"6"},
             [{**BASE,"amount":"999999999999999999999999999999123456.78901234567890","scale":"0"}]),
        ]
        runner = "const e=require('./evaluator.js'); let s=''; process.stdin.on('data',x=>s+=x); process.stdin.on('end',()=>console.log(JSON.stringify(JSON.parse(s).map(c=>e.compare(c[0],c[1])))));"
        process = subprocess.run(["node","-e",runner], input=json.dumps(cases), text=True,
                                 capture_output=True,cwd=ROOT,check=True)
        actual = json.loads(process.stdout)
        expected = [asdict(evaluate(fact(claim), [fact(item) for item in evidence])) for claim,evidence in cases]
        self.assertEqual(actual, expected)

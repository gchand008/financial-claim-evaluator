from codecs import BOM_UTF8
import hashlib
import io
import json
import subprocess
import sys
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest.mock import patch

from run_evaluation import DEFAULT_FIXTURE, evaluate_fixture, main


FIXTURE_BYTES = DEFAULT_FIXTURE.read_bytes()


class RunEvaluationTests(unittest.TestCase):
    def test_command_reports_all_synthetic_cases(self):
        script = Path(__file__).resolve().parents[1] / "run_evaluation.py"
        command = subprocess.run(
            [sys.executable, "-B", str(script)], capture_output=True, text=True, check=True
        )
        report = json.loads(command.stdout)
        self.assertEqual(command.stderr, "")
        self.assertEqual(report["fixture_sha256"], hashlib.sha256(FIXTURE_BYTES).hexdigest())
        self.assertEqual((report["total"], report["matched"], report["mismatched"]), (16, 16, 0))
        self.assertEqual(report, evaluate_fixture(FIXTURE_BYTES))

    def test_utf8_bom_preserves_results_and_hashes_the_original_bytes(self):
        data = BOM_UTF8 + FIXTURE_BYTES
        report = evaluate_fixture(data)
        self.assertEqual(report["cases"], evaluate_fixture(FIXTURE_BYTES)["cases"])
        self.assertEqual(report["fixture_sha256"], hashlib.sha256(data).hexdigest())

    def test_label_mismatch_has_nonzero_exit_and_valid_report(self):
        fixture = json.loads(FIXTURE_BYTES)
        fixture["cases"][0]["expected"] = "contradicted"
        output = io.StringIO()
        with patch.object(Path, "read_bytes", return_value=json.dumps(fixture).encode("utf-8")):
            with redirect_stdout(output):
                self.assertEqual(main(["different-fixture.json"]), 1)
        report = json.loads(output.getvalue())
        self.assertEqual((report["matched"], report["mismatched"]), (15, 1))
        self.assertEqual(report["cases"][0]["actual"], "supported")
        self.assertEqual(report["cases"][0]["expected"], "contradicted")

    def test_invalid_fixture_reports_error_without_partial_output(self):
        fixture = json.loads(FIXTURE_BYTES)
        fixture["cases"][1]["claim"]["amount"] = 1.2
        output, errors = io.StringIO(), io.StringIO()
        with patch.object(Path, "read_bytes", return_value=json.dumps(fixture).encode("utf-8")):
            with redirect_stdout(output), redirect_stderr(errors), self.assertRaises(SystemExit) as caught:
                main([])
        self.assertEqual(caught.exception.code, 2)
        self.assertEqual(output.getvalue(), "")
        self.assertIn("case 2: amount must be a decimal string", errors.getvalue())

    def test_rejects_duplicate_keys_unknown_fields_and_empty_fixtures(self):
        samples = [
            (b'{"cases": [], "cases": []}', "duplicate JSON key"),
            (FIXTURE_BYTES.replace(b'"scale": 6', b'"scail": 6'), "scail"),
            (json.dumps({**json.loads(FIXTURE_BYTES), "cases": []}).encode("utf-8"), "nonempty array"),
        ]
        for data, message in samples:
            with self.subTest(message=message), self.assertRaisesRegex(ValueError, message):
                evaluate_fixture(data)

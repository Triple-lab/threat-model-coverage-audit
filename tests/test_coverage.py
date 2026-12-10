import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from coverage_check import audit, evaluate, validate_cases


class CoverageTest(unittest.TestCase):
    def test_null_is_not_an_entry(self):
        self.assertIn('network', audit({'domains': {'network': None}}))

    def test_rejects_non_string_domain_and_unknown_label(self):
        with self.assertRaisesRegex(ValueError, 'domains'):
            validate_cases([{'id': 'a', 'narrative': '', 'domains': {'network': 4}, 'expected_missing': []}])
        with self.assertRaisesRegex(ValueError, 'expected_missing'):
            validate_cases([{'id': 'a', 'narrative': '', 'domains': {}, 'expected_missing': ['other']}])

    def test_valid_case_and_aggregate_metrics(self):
        cases = [{'id': 'a', 'narrative': 'network', 'domains': {'network': 'ok'},
                  'expected_missing': ['physical', 'machine', 'personnel', 'supply_chain']}]
        validate_cases(cases)
        result = evaluate(cases)['structured_checker']
        self.assertEqual((result['true_positive'], result['false_positive'], result['false_negative']), (4, 0, 0))

    def test_cli_custom_file_and_input_protection(self):
        script = Path(__file__).parents[1] / 'coverage_check.py'
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / 'cases.json'
            output = Path(tmp) / 'results.json'
            source.write_text(json.dumps([{'id': 'one', 'narrative': '', 'domains': {},
                                           'expected_missing': list(('network', 'physical', 'machine', 'personnel', 'supply_chain'))}]), encoding='utf-8')
            run = subprocess.run([sys.executable, str(script), '--input', str(source), '--output', str(output)], capture_output=True, text=True)
            self.assertEqual(run.returncode, 0, run.stderr)
            self.assertEqual(json.loads(output.read_text(encoding='utf-8'))['structured_checker']['true_positive'], 5)
            before = source.read_bytes()
            blocked = subprocess.run([sys.executable, str(script), '--input', str(source), '--output', str(source)], capture_output=True, text=True)
            self.assertNotEqual(blocked.returncode, 0)
            self.assertEqual(source.read_bytes(), before)


if __name__ == '__main__':
    unittest.main()

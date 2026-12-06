import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MODULE = ROOT / 'src' / 'csv2json.py'


def run_cli(*args: str, input_text: str | None = None) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(MODULE), *args],
        input=input_text,
        text=True,
        capture_output=True,
        cwd=ROOT,
        check=False,
    )


class CliTest(unittest.TestCase):
    def test_writes_stdout(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'rows.csv'
            path.write_text('id,event\n1,paid\n', encoding='utf-8')
            result = run_cli(str(path), '--indent', '0')
        self.assertEqual(result.returncode, 0)
        self.assertEqual(json.loads(result.stdout), [{'id': '1', 'event': 'paid'}])

    def test_writes_out_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp) / 'rows.csv'
            dst = Path(tmp) / 'rows.json'
            src.write_text('id,event\n1,paid\n', encoding='utf-8')
            result = run_cli(str(src), '--out', str(dst))
            self.assertEqual(result.returncode, 0)
            self.assertEqual(json.loads(dst.read_text(encoding='utf-8')), [{'id': '1', 'event': 'paid'}])

    def test_stdin_input(self):
        result = run_cli('-', '--indent', '0', input_text='id,event\n1,paid\n')
        self.assertEqual(result.returncode, 0)
        self.assertEqual(json.loads(result.stdout), [{'id': '1', 'event': 'paid'}])

    def test_strict_exit_code(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'bad.csv'
            path.write_text('id,event\n1\n', encoding='utf-8')
            result = run_cli(str(path), '--strict')
        self.assertEqual(result.returncode, 2)
        self.assertIn('expected 2 fields', result.stderr)

    def test_missing_file_exit_code(self):
        result = run_cli('/no/such/file.csv')
        self.assertEqual(result.returncode, 2)
        self.assertIn('csv2json:', result.stderr)

    def test_custom_delimiter(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'rows.csv'
            path.write_text('id;event\n1;paid\n', encoding='utf-8')
            result = run_cli(str(path), '--delimiter', ';', '--indent', '0')
        self.assertEqual(result.returncode, 0)
        self.assertEqual(json.loads(result.stdout), [{'id': '1', 'event': 'paid'}])


if __name__ == '__main__':
    unittest.main()

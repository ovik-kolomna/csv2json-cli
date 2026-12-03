import io
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.csv2json import ConversionError, convert_file, dumps, read_rows


class ReadRowsTest(unittest.TestCase):
    def test_basic_mapping(self):
        headers, rows = read_rows(io.StringIO('id,event\n1,paid\n'))
        self.assertEqual(headers, ['id', 'event'])
        self.assertEqual(rows, [{'id': '1', 'event': 'paid'}])

    def test_skips_blank_rows(self):
        _, rows = read_rows(io.StringIO('id,event\n\n1,paid\n,\n'))
        self.assertEqual(rows, [{'id': '1', 'event': 'paid'}])

    def test_pads_short_rows(self):
        _, rows = read_rows(io.StringIO('id,event,status\n1,paid\n'))
        self.assertEqual(rows[0]['status'], '')

    def test_strict_rejects_short_row(self):
        with self.assertRaises(ConversionError):
            read_rows(io.StringIO('id,event\n1\n'), strict=True)

    def test_duplicate_header(self):
        with self.assertRaises(ConversionError):
            read_rows(io.StringIO('id,id\n1,2\n'))

    def test_blank_header_gets_column_name(self):
        headers, _ = read_rows(io.StringIO('id,,status\n1,x,ok\n'))
        self.assertEqual(headers, ['id', 'column_2', 'status'])

    def test_custom_delimiter(self):
        _, rows = read_rows(io.StringIO('id;event\n1;paid\n'), delimiter=';')
        self.assertEqual(rows[0]['event'], 'paid')

    def test_empty_input(self):
        with self.assertRaises(ConversionError):
            read_rows(io.StringIO(''))


class ConvertFileTest(unittest.TestCase):
    def test_reads_utf8_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'rows.csv'
            path.write_text('id,event\n1,paid\n', encoding='utf-8')
            rows = convert_file(path)
        self.assertEqual(rows, [{'id': '1', 'event': 'paid'}])

    def test_missing_file_raises(self):
        with self.assertRaises(OSError):
            convert_file(Path('/no/such/file.csv'))


class DumpsTest(unittest.TestCase):
    def test_output_has_trailing_newline(self):
        text = dumps([{'id': '1'}], indent=2)
        self.assertTrue(text.endswith('\n'))
        self.assertEqual(json.loads(text), [{'id': '1'}])

    def test_compact_output(self):
        text = dumps([{'id': '1'}], indent=None)
        self.assertEqual(text, '[{"id": "1"}]\n')


if __name__ == '__main__':
    unittest.main()

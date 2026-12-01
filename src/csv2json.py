"""Convert CSV rows with a header row into a JSON array."""
from __future__ import annotations

import argparse
import csv
import json
import sys
from pathlib import Path
from typing import Sequence, TextIO


class ConversionError(ValueError):
    '''Raised when input cannot be converted safely.'''


def _normalize_headers(raw: Sequence[str]) -> list[str]:
    headers: list[str] = []
    seen: set[str] = set()
    for index, value in enumerate(raw, start=1):
        name = value.strip() or f'column_{index}'
        if name in seen:
            raise ConversionError(f'duplicate header: {name}')
        seen.add(name)
        headers.append(name)
    return headers


def read_rows(
    stream: TextIO,
    *,
    delimiter: str = ',',
    strict: bool = False,
) -> tuple[list[str], list[dict[str, str]]]:
    reader = csv.reader(stream, delimiter=delimiter)
    try:
        raw_header = next(reader)
    except StopIteration as exc:
        raise ConversionError('empty csv input') from exc
    headers = _normalize_headers(raw_header)
    rows: list[dict[str, str]] = []
    for line_no, values in enumerate(reader, start=2):
        if not values or all(not value.strip() for value in values):
            continue
        if len(values) != len(headers):
            if strict:
                raise ConversionError(
                    f'row {line_no}: expected {len(headers)} fields, got {len(values)}'
                )
            values = values[: len(headers)] + [''] * max(0, len(headers) - len(values))
        rows.append({headers[i]: values[i] for i in range(len(headers))})
    return headers, rows


def convert_file(
    path: Path,
    *,
    delimiter: str = ',',
    encoding: str = 'utf-8',
    strict: bool = False,
) -> list[dict[str, str]]:
    with path.open('r', encoding=encoding, newline='') as handle:
        _, rows = read_rows(handle, delimiter=delimiter, strict=strict)
    return rows


def dumps(rows: Sequence[dict[str, str]], *, indent: int | None = 2) -> str:
    return json.dumps(list(rows), ensure_ascii=False, indent=indent) + '\n'


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog='csv2json',
        description='Convert a CSV file with a header row into a JSON array.',
    )
    parser.add_argument('input', help='CSV file path, or - for stdin')
    parser.add_argument('--out', type=Path, help='write JSON here instead of stdout')
    parser.add_argument('--delimiter', default=',', help='field delimiter (default: ,)')
    parser.add_argument('--encoding', default='utf-8', help='input and output encoding')
    parser.add_argument('--indent', type=int, default=2, help='JSON indentation; 0 for compact')
    parser.add_argument('--strict', action='store_true', help='reject rows with the wrong field count')
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        if args.input == '-':
            _, rows = read_rows(sys.stdin, delimiter=args.delimiter, strict=args.strict)
        else:
            rows = convert_file(
                Path(args.input),
                delimiter=args.delimiter,
                encoding=args.encoding,
                strict=args.strict,
            )
        indent = None if args.indent == 0 else args.indent
        payload = dumps(rows, indent=indent)
        if args.out is None:
            sys.stdout.write(payload)
        else:
            args.out.write_text(payload, encoding=args.encoding)
    except (OSError, ConversionError, csv.Error) as exc:
        print(f'csv2json: {exc}', file=sys.stderr)
        return 2
    return 0


if __name__ == '__main__':
    raise SystemExit(main())

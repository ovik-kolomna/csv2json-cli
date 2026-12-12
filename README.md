# csv2json-cli

`csv2json` turns a CSV file with a header row into a JSON array. It is a single stdlib Python script for small exports, fixtures, and webhook payload dumps.

## Quick start

```sh
python src/csv2json.py webhooks.csv --out webhooks.json
```

Input `webhooks.csv`:

```csv
id,event,status,attempts
evt_01,payment.succeeded,delivered,1
evt_02,invoice.paid,failed,3
```

Output `webhooks.json`:

```json
[
  {
    "id": "evt_01",
    "event": "payment.succeeded",
    "status": "delivered",
    "attempts": "1"
  },
  {
    "id": "evt_02",
    "event": "invoice.paid",
    "status": "failed",
    "attempts": "3"
  }
]
```

Pipe stdin when you do not want a temp file:

```sh
cat webhooks.csv | python src/csv2json.py - --indent 0
```

## How it works

- The first row becomes the JSON object keys.
- Blank rows are skipped.
- Short rows are padded with empty strings unless `--strict` is set.
- Duplicate headers are rejected after trimming.
- Empty header cells become `column_1`, `column_2`, and so on.
- Values stay as strings; there is no type guessing.

## Options

| Flag | Default | Purpose |
| --- | --- | --- |
| `input` | required | CSV path, or `-` for stdin |
| `--out` | stdout | Write JSON to this path |
| `--delimiter` | `,` | Field delimiter |
| `--encoding` | `utf-8` | Input and output encoding |
| `--indent` | `2` | JSON indentation; `0` means compact |
| `--strict` | off | Reject rows with the wrong field count |

## Output format

The result is a JSON array with one object per CSV row. Every value is a string, including numbers and booleans. The file ends with a newline and is written as UTF-8.

## Project layout

```
src/csv2json.py      conversion and CLI
tests/               unittest coverage
pyproject.toml       project metadata
```

## Development and tests

```sh
python -m unittest discover -s tests -v
```

The tests cover header normalization, blank rows, ragged rows, strict mode, stdin, and the output file path.

## Limitations

The converter loads the whole CSV into memory and does not infer nested JSON. Use it for small files and predictable headers. License: MIT.

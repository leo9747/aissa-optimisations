# AISSA

AI Safety South Africa — tooling and scripts for the AISSA budget spreadsheet.

## Setup

```bash
uv sync
```

## Google Sheets Access

Requires a GCP service account key at `~/.config/gcp/mcp-sheets-sa.json` with Sheets API access.

The spreadsheet is at:
`https://docs.google.com/spreadsheets/d/1fRcMKnx_1hehM6ZP4mr1319kSDZxN8fuEckYBSylZ8s`

## Scripts

### Read sheets

```bash
# All sheets, formatted values
uv run python3 scripts/read_sheets.py

# Single sheet
uv run python3 scripts/read_sheets.py --sheet standard

# Raw formulas
uv run python3 scripts/read_sheets.py --sheet costing --formulas
```

### Write to sheets

```bash
# Set a cell value
uv run python3 scripts/write_sheets.py --sheet standard --cell B1 --value "Standard"

# Set a formula
uv run python3 scripts/write_sheets.py --sheet costing --cell H27 --formula "=D27*E27*G27"
```

`write_sheets.py` is also importable as a library:

```python
from scripts.write_sheets import update_cell, update_cells, get_service

# Single update
update_cell("scoping", "O6", value=0.25)

# Batch update
update_cells([
    {"sheet_name": "costing", "cell": "H27", "formula": "=D27*E27*G27"},
    {"sheet_name": "scoping", "cell": "O6",  "value": 0.25},
])
```

## Sheet Structure

| Tab | Purpose |
|-----|---------|
| `standard` | Main budget — change `B1` to switch scenario (Standard / Minimal / Ambitious) |
| `costing` | Line-item program costs; exchange rate in `C2` (linked to `standard!C2`) |
| `scoping` | Project rankings and FTE allocations; column O drives staff costs in `standard` |
| `objectives` | Organisational objectives used in scoping scores |

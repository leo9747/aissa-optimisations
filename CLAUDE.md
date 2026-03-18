# AISSA Project

## Repo
- GitHub: `github.com/leo9747/aissa-optimisations`
- Remote: `git@github.com:leo9747/aissa-optimisations.git` (SSH, username leo9747)

AI Safety South Africa — in-person hub and network in Cape Town.

## Stack

- Python 3.12+, managed with `uv`
- Run scripts: `uv run python3 script.py`
- Install deps: `uv add <package>`

## Google Sheets Access

- Spreadsheet ID: `1fRcMKnx_1hehM6ZP4mr1319kSDZxN8fuEckYBSylZ8s`
- Service account key: `~/.config/gcp/mcp-sheets-sa.json`
- Scopes: `https://www.googleapis.com/auth/spreadsheets` (read/write)

```python
from google.oauth2 import service_account
from googleapiclient.discovery import build

creds = service_account.Credentials.from_service_account_file(
    '/home/leoh/.config/gcp/mcp-sheets-sa.json',
    scopes=['https://www.googleapis.com/auth/spreadsheets']
)
service = build('sheets', 'v4', credentials=creds)
```

## Active Sheets

| Name | Purpose |
|------|---------|
| `standard` | Main budget scenario (B1 = "Standard" / "Minimal" / "Ambitious") |
| `costing` | Line-item costs per program, exchange rate in C2 (linked to standard!C2) |
| `scoping` | Project ranking, FTE allocations, scenario membership |
| `objectives` | 7 organisational objectives used in scoping scoring |

Deprecated: `ambitious`, `aisa_conf`, `Responsibilities`

## Key Conventions

- Exchange rate: `standard!C2` is the source of truth — `costing!C2` references it
- Scenario switching: change `standard!B1` (has dropdown: Standard / Minimal / Ambitious)
- FTE in `scoping!O` drives staff costs in `standard` via SUMPRODUCT — keep in sync with reasoning column R
- Program costs flow: `costing!H` → `standard` via INDEX/MATCH on project name (names must match exactly)
- Staff total formula: `=(G+H)*I*J` (monthly_USD + overhead) × FTE × 12

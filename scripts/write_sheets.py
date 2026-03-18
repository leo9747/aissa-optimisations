"""
Write to the AISSA budget spreadsheet.

Provides helper functions for common write operations, usable both as a
library (imported by other scripts/agents) and as a CLI.

Library usage:
    from scripts.write_sheets import get_service, update_cell, update_cells, append_note

CLI usage:
    uv run python3 scripts/write_sheets.py --sheet standard --cell B1 --value "Standard"
    uv run python3 scripts/write_sheets.py --sheet costing --cell H27 --formula "=D27*E27*G27"
"""

import argparse
from google.oauth2 import service_account
from googleapiclient.discovery import build

SA_FILE = '/home/leoh/.config/gcp/mcp-sheets-sa.json'
SPREADSHEET_ID = '1fRcMKnx_1hehM6ZP4mr1319kSDZxN8fuEckYBSylZ8s'
SCOPES = ['https://www.googleapis.com/auth/spreadsheets']


def get_service():
    """Return an authenticated Sheets API service."""
    creds = service_account.Credentials.from_service_account_file(SA_FILE, scopes=SCOPES)
    return build('sheets', 'v4', credentials=creds)


def get_sheet_ids(service=None):
    """Return a dict mapping sheet name → sheetId."""
    svc = service or get_service()
    meta = svc.spreadsheets().get(spreadsheetId=SPREADSHEET_ID).execute()
    return {s['properties']['title']: s['properties']['sheetId'] for s in meta['sheets']}


def a1_to_index(cell: str):
    """Convert an A1 notation cell reference (e.g. 'B3') to (row_index, col_index) 0-based."""
    import re
    m = re.match(r'^([A-Za-z]+)(\d+)$', cell)
    if not m:
        raise ValueError(f"Invalid cell reference: {cell}")
    col_str, row_str = m.group(1).upper(), m.group(2)
    col = 0
    for ch in col_str:
        col = col * 26 + (ord(ch) - ord('A') + 1)
    return int(row_str) - 1, col - 1


def update_cell(sheet_name: str, cell: str, value=None, formula: str = None, service=None):
    """
    Update a single cell.

    Args:
        sheet_name: exact sheet tab name
        cell: A1 notation, e.g. 'C2'
        value: literal string or number to write
        formula: formula string to write (e.g. '=D27*E27*G27'), takes priority over value
        service: optional pre-built service (to avoid re-auth in loops)
    """
    svc = service or get_service()
    sheet_ids = get_sheet_ids(svc)
    row, col = a1_to_index(cell)

    if formula is not None:
        cell_value = {"formulaValue": formula}
    elif isinstance(value, (int, float)):
        cell_value = {"numberValue": value}
    else:
        cell_value = {"stringValue": str(value)}

    request = {
        "updateCells": {
            "range": {
                "sheetId": sheet_ids[sheet_name],
                "startRowIndex": row, "endRowIndex": row + 1,
                "startColumnIndex": col, "endColumnIndex": col + 1,
            },
            "rows": [{"values": [{"userEnteredValue": cell_value}]}],
            "fields": "userEnteredValue"
        }
    }

    svc.spreadsheets().batchUpdate(
        spreadsheetId=SPREADSHEET_ID,
        body={"requests": [request]}
    ).execute()
    print(f"Updated {sheet_name}!{cell}")


def update_cells(updates: list, service=None):
    """
    Batch update multiple cells in one API call.

    Args:
        updates: list of dicts, each with keys:
            - sheet_name (str)
            - cell (str, A1 notation)
            - value (optional)
            - formula (optional, takes priority)
        service: optional pre-built service

    Example:
        update_cells([
            {"sheet_name": "costing", "cell": "H27", "formula": "=D27*E27*G27"},
            {"sheet_name": "scoping", "cell": "O6",  "value": 0.25},
        ])
    """
    svc = service or get_service()
    sheet_ids = get_sheet_ids(svc)

    requests = []
    for u in updates:
        row, col = a1_to_index(u["cell"])
        formula = u.get("formula")
        value = u.get("value")

        if formula is not None:
            cell_value = {"formulaValue": formula}
        elif isinstance(value, (int, float)):
            cell_value = {"numberValue": value}
        else:
            cell_value = {"stringValue": str(value)}

        requests.append({
            "updateCells": {
                "range": {
                    "sheetId": sheet_ids[u["sheet_name"]],
                    "startRowIndex": row, "endRowIndex": row + 1,
                    "startColumnIndex": col, "endColumnIndex": col + 1,
                },
                "rows": [{"values": [{"userEnteredValue": cell_value}]}],
                "fields": "userEnteredValue"
            }
        })

    svc.spreadsheets().batchUpdate(
        spreadsheetId=SPREADSHEET_ID,
        body={"requests": requests}
    ).execute()
    print(f"Batch updated {len(requests)} cell(s)")


def append_row(sheet_name: str, values: list, service=None):
    """
    Append a row of values to the end of a sheet.

    Args:
        sheet_name: exact sheet tab name
        values: list of values for the row (strings or numbers)
        service: optional pre-built service
    """
    svc = service or get_service()
    svc.spreadsheets().values().append(
        spreadsheetId=SPREADSHEET_ID,
        range=sheet_name,
        valueInputOption='USER_ENTERED',
        insertDataOption='INSERT_ROWS',
        body={"values": [values]}
    ).execute()
    print(f"Appended row to {sheet_name}")


def set_dropdown_validation(sheet_name: str, cell: str, options: list, service=None):
    """
    Set a dropdown data validation on a cell.

    Args:
        sheet_name: exact sheet tab name
        cell: A1 notation
        options: list of allowed string values
        service: optional pre-built service
    """
    svc = service or get_service()
    sheet_ids = get_sheet_ids(svc)
    row, col = a1_to_index(cell)

    request = {
        "setDataValidation": {
            "range": {
                "sheetId": sheet_ids[sheet_name],
                "startRowIndex": row, "endRowIndex": row + 1,
                "startColumnIndex": col, "endColumnIndex": col + 1,
            },
            "rule": {
                "condition": {
                    "type": "ONE_OF_LIST",
                    "values": [{"userEnteredValue": o} for o in options]
                },
                "showCustomUi": True,
                "strict": True
            }
        }
    }

    svc.spreadsheets().batchUpdate(
        spreadsheetId=SPREADSHEET_ID,
        body={"requests": [request]}
    ).execute()
    print(f"Set dropdown on {sheet_name}!{cell}: {options}")


# ── CLI ───────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Write to AISSA budget spreadsheet")
    parser.add_argument("--sheet", required=True, help="Sheet tab name")
    parser.add_argument("--cell", required=True, help="Cell in A1 notation, e.g. B3")
    parser.add_argument("--value", help="Literal value to write")
    parser.add_argument("--formula", help="Formula to write, e.g. '=D27*E27*G27'")
    args = parser.parse_args()

    if not args.value and not args.formula:
        parser.error("Provide either --value or --formula")

    update_cell(
        sheet_name=args.sheet,
        cell=args.cell,
        value=args.value,
        formula=args.formula,
    )

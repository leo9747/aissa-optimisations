"""
Read all sheets from the AISSA budget spreadsheet.

Usage:
    uv run python3 scripts/read_sheets.py              # formatted values
    uv run python3 scripts/read_sheets.py --formulas   # raw formulas
"""

import argparse
from google.oauth2 import service_account
from googleapiclient.discovery import build

import os
SA_FILE = os.environ.get('GOOGLE_SA_KEY_PATH', os.path.expanduser('~/.config/gcp/mcp-sheets-sa.json'))
SPREADSHEET_ID = '1fRcMKnx_1hehM6ZP4mr1319kSDZxN8fuEckYBSylZ8s'
SCOPES = ['https://www.googleapis.com/auth/spreadsheets.readonly']

parser = argparse.ArgumentParser()
parser.add_argument('--formulas', action='store_true', help='Show raw formulas instead of computed values')
parser.add_argument('--sheet', help='Only show a specific sheet by name')
args = parser.parse_args()

render = 'FORMULA' if args.formulas else 'FORMATTED_VALUE'
truncate = 100 if args.formulas else 80

creds = service_account.Credentials.from_service_account_file(SA_FILE, scopes=SCOPES)
service = build('sheets', 'v4', credentials=creds)

meta = service.spreadsheets().get(spreadsheetId=SPREADSHEET_ID).execute()
sheets = [s['properties']['title'] for s in meta['sheets']]

if args.sheet:
    sheets = [s for s in sheets if args.sheet.lower() in s.lower()]

for name in sheets:
    print(f"\n{'='*60}")
    print(f"SHEET: {name}")
    print('='*60)
    result = service.spreadsheets().values().get(
        spreadsheetId=SPREADSHEET_ID,
        range=name,
        valueRenderOption=render
    ).execute()
    values = result.get('values', [])
    print(f"({len(values)} rows)")
    for i, row in enumerate(values, 1):
        print(f"  R{i}: {[c[:truncate] if isinstance(c, str) and len(c) > truncate else c for c in row]}")

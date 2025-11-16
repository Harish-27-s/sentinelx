#!/usr/bin/env python3
"""
gen_ps_templates.py

Generate PowerShell check templates from docs/CHECKS_CATALOG.csv.

CSV expected headers (recommended):
  check_id,title,registry_path,expected_value,severity,category,notes

If docs/CHECKS_CATALOG.csv does not exist a small example will be generated.
Templates are written to: agent/windows/checks/WIN-XXX.ps1
"""
import csv
import os
from pathlib import Path
import argparse
import sys
import textwrap

ROOT = Path(__file__).resolve().parents[2]  # sentinelx/agent/python/tools -> sentinelx/
CATALOG = ROOT / "docs" / "CHECKS_CATALOG.csv"
OUT_DIR = ROOT / "agent" / "windows" / "checks"

PS_TEMPLATE = r'''# -----------------------------------------------------
# SentinelX PowerShell Check Template: {check_id}
# Title: {title}
# Severity: {severity}
# Category: {category}
# Notes: {notes}
# -----------------------------------------------------
param(
    [string]$mode = "scan",
    [string]$backup = ""
)

function write-json($obj) {{
    $obj | ConvertTo-Json -Depth 10 -Compress
}}

$checkID = "{check_id}"
$expected = {expected_literal}

# Modes:
# - scan   -> outputs {"check_id","actual","expected","status"}
# - backup -> outputs {"previous_value": ...}
# - apply  -> attempts remediation and outputs {"result": "..."}
# - rollback -> expects -backup "<path>" and restores previous value
try {{
    if ($mode -eq "scan") {{
        # TODO: Replace the example below with the actual read command for this check.
        # Example: read a registry value:
        # $actual = Get-ItemPropertyValue -Path "HKLM:\\SOFTWARE\\..." -Name "ValueName" -ErrorAction SilentlyContinue
        $actual = "REPLACE_ME" 

        $status = if ($actual -eq $expected) {{ "PASS" }} else {{ "FAIL" }}
        write-json @{
            check_id = $checkID
            actual   = $actual
            expected = $expected
            status   = $status
        }}
        exit 0
    }} elseif ($mode -eq "backup") {{
        # Produce a JSON snapshot of current state to allow rollback
        # Replace with actual retrieval of current value
        $prev = "REPLACE_ME"
        write-json @{
            check_id = $checkID
            previous_value = $prev
            ts = (Get-Date).ToString("o")
        }}
        exit 0
    }} elseif ($mode -eq "apply") {{
        # Apply remediation. Replace with Set-ItemProperty or other commands.
        try {{
            # Example:
            # Set-ItemProperty -Path "HKLM:\\SOFTWARE\\..." -Name "ValueName" -Value $expected
            write-json @{
                check_id = $checkID
                result = "APPLIED"
            }}
        }} catch {{
            write-json @{
                check_id = $checkID
                result = "FAILED"
                error = $_.Exception.Message
            }}
            exit 1
        }}
        exit 0
    }} elseif ($mode -eq "rollback") {{
        if (-not (Test-Path $backup)) {{ write-json @{ error="no_backup" }; exit 1 }}
        $b = Get-Content -Raw -Path $backup | ConvertFrom-Json
        $prev = $b.previous_value
        # Restore previous value using $prev
        # Example:
        # Set-ItemProperty -Path "HKLM:\\SOFTWARE\\..." -Name "ValueName" -Value $prev
        write-json @{
            check_id = $checkID
            restored = $prev
        }}
        exit 0
    }} else {{
        write-json @{ error = "invalid_mode"; mode = $mode }
        exit 2
    }}
}} catch {{
    write-json @{
        check_id = $checkID
        error = $_.Exception.Message
    }}
    exit 10
}}
'''

def ensure_dirs():
    OUT_DIR.mkdir(parents=True, exist_ok=True)

def literal_for_expected(val):
    # If val is numeric produce number, otherwise quoted string
    if val is None:
        return '""'
    val = str(val).strip()
    if val == "":
        return '""'
    try:
        int(val)
        return val
    except Exception:
        try:
            float(val)
            return val
        except Exception:
            # escape quotes
            escaped = val.replace('"', '\"')
            return f'"{escaped}"'

def generate_from_catalog(csv_path: Path):
    with csv_path.open(newline='', encoding='utf-8') as fh:
        reader = csv.DictReader(fh)
        rows = list(reader)
        if not rows:
            print(f"[WARN] {csv_path} exists but has no rows.")
        for r in rows:
            check_id = r.get("check_id") or r.get("id") or r.get("CHECK_ID") or ""
            if not check_id:
                print("[WARN] skipping row without check_id:", r)
                continue
            title = r.get("title", "").strip()
            severity = r.get("severity", "Medium")
            category = r.get("category", "General")
            notes = r.get("notes", "")
            expected = r.get("expected_value", r.get("expected", ""))
            expected_literal = literal_for_expected(expected)
            out_path = OUT_DIR / f"{check_id}.ps1"
            content = PS_TEMPLATE.format(
                check_id=check_id,
                title=title,
                severity=severity,
                category=category,
                notes=notes,
                expected_literal=expected_literal
            )
            out_path.write_text(content, encoding='utf-8')
            print(f"Written {out_path}")

def generate_example_catalog(csv_path: Path):
    print("Creating example CHECKS_CATALOG.csv at", csv_path)
    csv_path.parent.mkdir(parents=True, exist_ok=True)
    headers = ["check_id","title","registry_path","expected_value","severity","category","notes"]
    example = [
        ["WIN-001","Disable Guest Account","HKLM:\\SAM\\...", "Disabled", "High", "Account Policy","Example check"],
        ["WIN-002","Enforce Password Length","HKLM:\\SYSTEM\\...","12","High","Password Policy","Example password length"]
    ]
    with csv_path.open("w", newline='', encoding='utf-8') as fh:
        w = csv.writer(fh)
        w.writerow(headers)
        w.writerows(example)
    print("Example catalog generated. Edit it and run this script again.")

def main():
    parser = argparse.ArgumentParser(description="Generate PowerShell templates from CHECKS_CATALOG.csv")
    parser.add_argument("--catalog", "-c", default=str(CATALOG), help="Path to CHECKS_CATALOG.csv")
    parser.add_argument("--out", "-o", default=str(OUT_DIR), help="Output directory for PS templates")
    args = parser.parse_args()

    csv_path = Path(args.catalog)
    global OUT_DIR
    OUT_DIR = Path(args.out)
    ensure_dirs()

    if not csv_path.exists():
        generate_example_catalog(csv_path)
        print("Populate the CSV and re-run this script.")
        return

    generate_from_catalog(csv_path)
    print("Done generating PowerShell templates.")

if __name__ == "__main__":
    main()

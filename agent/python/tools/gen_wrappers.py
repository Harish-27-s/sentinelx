#!/usr/bin/env python3
"""
gen_wrappers.py

Generate Python wrapper modules for each check defined in docs/CHECKS_CATALOG.csv.

Wrappers are written to: agent/python/wrappers/WIN-XXX.py

Each wrapper provides functions:
  - scan_check()
  - backup_check(backup_path)
  - apply_check()
  - rollback_check(backup_path)

Wrappers call the generic check_runner module (expected at agent/python/check_runner.py).
"""
import csv
from pathlib import Path
import argparse
import textwrap
import sys
ROOT = Path(__file__).resolve().parents[2]
CATALOG = ROOT / "docs" / "CHECKS_CATALOG.csv"
WRAPPERS_DIR = ROOT / "agent" / "python" / "wrappers"
PS_CHECKS_DIR = ROOT / "agent" / "windows" / "checks"

WRAPPER_TEMPLATE = textwrap.dedent("""\
    # Auto-generated wrapper for {check_id}
    # Title: {title}
    # Severity: {severity}
    # Category: {category}
    import os
    import sys
    from pathlib import Path

    # Ensure agent python package root is in sys.path
    ROOT = Path(__file__).resolve().parents[3]
    sys.path.insert(0, str(ROOT / "agent" / "python"))

    try:
        from check_runner import scan, backup, apply, rollback
    except Exception as e:
        # check_runner must be available in agent/python/
        raise ImportError("Unable to import check_runner. Ensure agent/python is on PYTHONPATH.") from e

    CHECK_ID = "{check_id}"
    PS_PATH = os.path.join("agent", "windows", "checks", "{check_id}.ps1")

    def scan_check(timeout=30):
        return scan(PS_PATH, CHECK_ID, timeout=timeout)

    def backup_check(backup_path, timeout=30):
        return backup(PS_PATH, CHECK_ID, backup_path, timeout=timeout)

    def apply_check(timeout=60):
        return apply(PS_PATH, CHECK_ID, timeout=timeout)

    def rollback_check(backup_path, timeout=60):
        return rollback(PS_PATH, CHECK_ID, backup_path, timeout=timeout)

    if __name__ == "__main__":
        import json
        res = scan_check()
        print(json.dumps(res, indent=2))
    """)

def ensure_dirs():
    WRAPPERS_DIR.mkdir(parents=True, exist_ok=True)

def generate_wrappers(csv_path: Path):
    with csv_path.open(newline='', encoding='utf-8') as fh:
        reader = csv.DictReader(fh)
        rows = list(reader)
        if not rows:
            print("[WARN] catalog is empty")
        for r in rows:
            check_id = r.get("check_id") or r.get("id")
            if not check_id:
                continue
            title = (r.get("title") or "").strip()
            severity = r.get("severity", "Medium")
            category = r.get("category", "General")
            out_file = WRAPPERS_DIR / f"{check_id}.py"
            out_file.write_text(WRAPPER_TEMPLATE.format(
                check_id=check_id,
                title=title.replace('"','\\"'),
                severity=severity,
                category=category
            ), encoding='utf-8')
            print("Written wrapper:", out_file)

def generate_example_catalog(csv_path: Path):
    csv_path.parent.mkdir(parents=True, exist_ok=True)
    with csv_path.open("w", newline='', encoding='utf-8') as fh:
        writer = csv.writer(fh)
        writer.writerow(["check_id","title","registry_path","expected_value","severity","category","notes"])
        writer.writerow(["WIN-001","Disable Guest Account","HKLM:\\SAM\\...","Disabled","High","Account Policy","Example"])
    print("Example CHECKS_CATALOG.csv created at", csv_path)

def main():
    parser = argparse.ArgumentParser(description="Generate Python wrappers for checks")
    parser.add_argument("--catalog", "-c", default=str(CATALOG), help="Path to CSV catalog")
    parser.add_argument("--out", "-o", default=str(WRAPPERS_DIR), help="Output folder for wrappers")
    args = parser.parse_args()
    csv_path = Path(args.catalog)
    global WRAPPERS_DIR
    WRAPPERS_DIR = Path(args.out)
    ensure_dirs()

    if not csv_path.exists():
        generate_example_catalog(csv_path)
        print("Edit CSV and re-run.")
        return

    generate_wrappers(csv_path)
    print("Done generating wrappers.")

if __name__ == "__main__":
    main()

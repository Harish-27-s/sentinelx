#!/usr/bin/env python3
"""
validate_check_output.py

Validates the JSON output of all PowerShell checks by running each
PS script in -mode scan and verifying required fields.

Usage:
  python validate_check_output.py [--catalog path/to/CHECKS_CATALOG.csv] [--timeout 20]

Exit code:
  0 = all good
  non-zero = failures found
"""
import csv
import json
import subprocess
import argparse
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[2]
CATALOG = ROOT / "docs" / "CHECKS_CATALOG.csv"
PS_DIR = ROOT / "agent" / "windows" / "checks"

REQUIRED_KEYS = {"check_id", "actual", "expected", "status"}

def run_ps_scan(ps_path: Path, timeout: int = 20):
    cmd = ["powershell", "-ExecutionPolicy", "Bypass", "-File", str(ps_path), "-mode", "scan"]
    try:
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        return None, "TIMEOUT"
    stdout = proc.stdout.strip()
    stderr = proc.stderr.strip()
    rc = proc.returncode
    return {"rc": rc, "stdout": stdout, "stderr": stderr}, None

def validate_json(jstr: str):
    if not jstr:
        return False, "empty_stdout"
    try:
        obj = json.loads(jstr)
    except Exception as e:
        return False, f"json_parse_error:{e}"
    missing = REQUIRED_KEYS - set(obj.keys())
    if missing:
        return False, f"missing_keys:{','.join(sorted(missing))}"
    # basic status value check
    if str(obj.get("status")).upper() not in ("PASS","FAIL","ERROR"):
        return False, f"invalid_status:{obj.get('status')}"
    return True, None

def load_catalog(csv_path: Path):
    if not csv_path.exists():
        print("Catalog not found:", csv_path)
        return []
    with csv_path.open(newline='', encoding='utf-8') as fh:
        reader = csv.DictReader(fh)
        return list(reader)

def main():
    parser = argparse.ArgumentParser(description="Validate PS check outputs")
    parser.add_argument("--catalog", "-c", default=str(CATALOG))
    parser.add_argument("--timeout", "-t", type=int, default=20)
    parser.add_argument("--max", type=int, default=0, help="Max checks to validate (0 = all)")
    args = parser.parse_args()

    catalog = load_catalog(Path(args.catalog))
    if not catalog:
        print("No checks found in catalog.")
        return 1

    total = 0
    passed = 0
    failures = []

    max_checks = args.max if args.max > 0 else len(catalog)
    for r in catalog[:max_checks]:
        check_id = r.get("check_id") or r.get("id")
        if not check_id:
            continue
        ps_file = PS_DIR / f"{check_id}.ps1"
        total += 1
        if not ps_file.exists():
            failures.append((check_id, "ps_missing"))
            print(f"[MISSING] {check_id} -> {ps_file} not found")
            continue

        print(f"[RUN] {check_id}")
        res, err = run_ps_scan(ps_file, timeout=args.timeout)
        if err:
            failures.append((check_id, err))
            print(f"[ERROR] {check_id} -> {err}")
            continue

        stdout = res["stdout"]
        if not stdout:
            failures.append((check_id, "no_stdout"))
            print(f"[FAIL] {check_id} -> no stdout (rc={res['rc']}) stderr={res['stderr']}")
            continue

        ok, why = validate_json(stdout)
        if ok:
            passed += 1
            print(f"[OK] {check_id}")
        else:
            failures.append((check_id, why))
            print(f"[INVALID] {check_id} -> {why}")

        # small throttle
        time.sleep(0.05)

    print("\nSUMMARY")
    print(" total:", total)
    print(" passed:", passed)
    print(" failed:", total - passed)
    if failures:
        print("\nFailures:")
        for f in failures:
            print(" ", f[0], "->", f[1])

    return_code = 0 if (total == passed) else 2
    sys.exit(return_code)

if __name__ == "__main__":
    main()

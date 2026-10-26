"""Offline reconciliation for synthetic workstation inventory exports."""
import argparse
import csv
import json
from collections import Counter
from datetime import date, datetime
from pathlib import Path

FIELDS = {"asset_id", "site", "assigned_to", "hostname", "os", "last_seen", "status"}

def load(path):
    with open(path, newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        if not FIELDS.issubset(reader.fieldnames or []):
            raise ValueError(f"Missing columns: {', '.join(sorted(FIELDS - set(reader.fieldnames or [])))}")
        return list(reader)

def audit(rows, as_of: date, stale_days=30):
    if stale_days < 0:
        raise ValueError("stale_days must be non-negative")
    seen_ids, seen_hosts = set(), set()
    findings = []
    for line, row in enumerate(rows, 2):
        asset = row["asset_id"].strip()
        host = row["hostname"].strip().lower()
        problems = []
        if not asset:
            problems.append("missing_asset_id")
        elif asset in seen_ids:
            problems.append("duplicate_asset_id")
        seen_ids.add(asset)
        if not row["site"].strip():
            problems.append("missing_site")
        if host and host in seen_hosts:
            problems.append("duplicate_hostname")
        if host:
            seen_hosts.add(host)
        status = row["status"].strip().lower()
        if status not in {"assigned", "spare", "repair", "retired"}:
            problems.append("invalid_status")
        if status == "assigned" and not row["assigned_to"].strip():
            problems.append("assigned_without_owner")
        if status == "retired" and row["assigned_to"].strip():
            problems.append("retired_with_owner")
        try:
            last_seen = date.fromisoformat(row["last_seen"].strip())
            if last_seen > as_of:
                problems.append("future_last_seen")
            elif status != "retired" and (as_of - last_seen).days > stale_days:
                problems.append("stale_check_in")
        except ValueError:
            problems.append("invalid_last_seen")
        for code in problems:
            findings.append({"line": line, "asset_id": asset or None, "site": row["site"].strip(), "code": code})
    return {"as_of": as_of.isoformat(), "assets": len(rows), "sites": dict(sorted(Counter(r["site"].strip() for r in rows).items())), "finding_counts": dict(sorted(Counter(f["code"] for f in findings).items())), "findings": findings}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inventory", type=Path)
    parser.add_argument("--as-of", type=date.fromisoformat, default=date.today())
    parser.add_argument("--stale-days", type=int, default=30)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    report = audit(load(args.inventory), args.as_of, args.stale_days)
    payload = json.dumps(report, indent=2, ensure_ascii=False) + "\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(payload, encoding="utf-8")
    else:
        print(payload, end="")

if __name__ == "__main__":
    main()

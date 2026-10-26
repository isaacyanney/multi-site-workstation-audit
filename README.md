# Multi-site workstation audit lab

An offline, read-only inventory reconciliation tool for a fictional two-location organisation. It identifies asset register errors before a support team plans workstation repairs, reassignment, or replacement. All data is synthetic; no Staatsbibliothek systems or devices were accessed.

## Run

Requires Python 3.10+ and no third-party packages.

```bash
python src/audit.py data/synthetic_inventory.csv --as-of 2026-10-26 --output output/audit.json
python -m unittest discover -s tests -v
```

The report includes per-site counts and line-numbered findings for duplicate asset IDs or hostnames, missing site and owner, inconsistent retirement, invalid dates and stale check-ins. `--stale-days` defaults to 30. Results are findings for a human to investigate, not automatic repair instructions.

## Support workflow

1. Export the approved inventory into a local, access-controlled workspace.
2. Validate the schema and reconcile duplicates against asset tags and handover records.
3. For stale check-ins, verify the device and user with the local site before marking it lost or retired.
4. Record the ticket, impact, diagnostic evidence, action owner and verification outcome.
5. Remove personal identifiers before sharing a portfolio example; never commit a real inventory export.

## Evidence boundary

This repository demonstrates code and a deterministic synthetic scenario. It does not claim production device management, Windows deployment, or employer infrastructure access. Next practical step: run a controlled test on the author's own Windows lab and document an anonymised outcome.

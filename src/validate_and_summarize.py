#!/usr/bin/env python3
"""Validate practice data and summarize it per architecture boundary.
Usage: python3 validate_and_summarize.py <input.csv> <output_prefix>
Exit code 0 = valid, 1 = rejected. Synthetic data only."""
import csv, sys, json
FIELDS = ["component", "environment", "requests", "storage_gb", "unit_cost"]
COMPONENTS = {"storage", "network", "compute"}
ENVS = {"local", "preview"}
BOUNDARY = {"storage": "Storage boundary", "network": "Network boundary", "compute": "Compute (inside network boundary)"}
# Documented constraints (see README)
RANGES = {"requests": (0, 1_000_000), "storage_gb": (1, 10), "unit_cost": (1, 100)}

def validate(path):
    errors, rows = [], []
    with open(path, newline="") as f:
        r = csv.DictReader(f)
        if r.fieldnames != FIELDS:
            return [f"header mismatch: expected {FIELDS}, got {r.fieldnames}"], []
        for i, row in enumerate(r, start=2):
            if row["component"] not in COMPONENTS: errors.append(f"line {i}: invalid component '{row['component']}'")
            if row["environment"] not in ENVS: errors.append(f"line {i}: invalid environment '{row['environment']}'")
            for k, (lo, hi) in RANGES.items():
                v = row[k]
                if v is None or v.strip() == "":
                    errors.append(f"line {i}: missing {k}"); continue
                try: n = int(v)
                except ValueError: errors.append(f"line {i}: {k} not an integer: '{v}'"); continue
                if not lo <= n <= hi: errors.append(f"line {i}: {k}={n} outside allowed range {lo}..{hi}")
                row[k] = n
            rows.append(row)
    if not rows and not errors:
        errors.append("no data rows: input is empty")
    return errors, rows

def summarize(rows):
    agg = {}
    for r in rows:
        k = (r["component"], r["environment"])
        a = agg.setdefault(k, {"records": 0, "requests": 0, "storage_gb": 0, "cost_sum": 0})
        a["records"] += 1; a["requests"] += r["requests"]; a["storage_gb"] += r["storage_gb"]; a["cost_sum"] += r["unit_cost"]
    out = []
    for (c, e), a in sorted(agg.items()):
        out.append({"component": c, "environment": e, "boundary": BOUNDARY[c], "records": a["records"],
                    "total_requests": a["requests"], "total_storage_gb": a["storage_gb"],
                    "avg_unit_cost": round(a["cost_sum"] / a["records"], 2)})
    return out

if __name__ == "__main__":
    path, prefix = sys.argv[1], sys.argv[2]
    errors, rows = validate(path)
    if errors:
        print("REJECTED"); [print(" -", e) for e in errors]; sys.exit(1)
    s = summarize(rows)
    with open(prefix + "-summary.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(s[0])); w.writeheader(); w.writerows(s)
    print(f"OK: {len(rows)} records validated; wrote {prefix}-summary.csv ({len(s)} groups)")

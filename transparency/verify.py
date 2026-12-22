#!/usr/bin/env python3
"""Recompute every headline number from raw cases alone.

Input: JSONL, one case per line:
  {"set": "dev"|"en_heldout"|"vi_heldout", "ticket_id": str,
   "subject": str, "body": str, "prompt": str, "raw_response": str,
   "gold_category": str, "gold_urgency": str,
   "category": str, "urgency": str, "needs_review": bool,
   "reason": str, "latency_s": float}
Usage: python3 verify.py cases.jsonl [--expect expected.json]
Exit 1 if any expected value mismatches. No network, stdlib only.
"""
import argparse, json, statistics, sys
from collections import defaultdict

def load(path):
    rows = []
    for i, line in enumerate(open(path, encoding="utf-8"), 1):
        line = line.strip()
        if not line:
            continue
        r = json.loads(line)
        for k in ("set", "ticket_id", "gold_category", "gold_urgency",
                  "category", "urgency", "needs_review"):
            if k not in r:
                raise SystemExit(f"line {i}: missing field {k}")
        rows.append(r)
    return rows

def frac(a, b):
    return f"{a}/{b}"

def compute(rows):
    by = defaultdict(list)
    for r in rows:
        by[r["set"]].append(r)
    out = {"n_total": len(rows), "sets": {}}
    for name in sorted(by):
        rs = by[name]
        crit = [r for r in rs if r["gold_urgency"] == "critical"]
        out["sets"][name] = {
            "n": len(rs),
            "urgency_correct": frac(sum(r["urgency"] == r["gold_urgency"] for r in rs), len(rs)),
            "category_correct": frac(sum(r["category"] == r["gold_category"] for r in rs), len(rs)),
            "both_correct": frac(sum(r["category"] == r["gold_category"]
                                     and r["urgency"] == r["gold_urgency"] for r in rs), len(rs)),
            "critical_recall": frac(sum(r["urgency"] == "critical" for r in crit), len(crit)),
        }
    errors = [r for r in rows if r["category"] != r["gold_category"]
              or r["urgency"] != r["gold_urgency"]]
    out["label_errors"] = len(errors)
    out["review_flagged"] = sum(bool(r["needs_review"]) for r in rows)
    out["review_flag_catches_errors"] = frac(
        sum(bool(r["needs_review"]) for r in errors), len(errors))
    lat = [r["latency_s"] for r in rows if isinstance(r.get("latency_s"), (int, float))]
    if lat:
        out["latency_s_median"] = round(statistics.median(lat), 3)
        out["latency_s_p95"] = round(sorted(lat)[max(0, int(0.95 * len(lat)) - 1)], 3)
    return out

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cases")
    ap.add_argument("--expect")
    a = ap.parse_args()
    result = compute(load(a.cases))
    print(json.dumps(result, indent=1, ensure_ascii=False))
    if a.expect:
        exp = json.load(open(a.expect, encoding="utf-8"))
        bad = []
        def walk(e, g, path=""):
            if isinstance(e, dict):
                for k, v in e.items():
                    walk(v, g.get(k) if isinstance(g, dict) else None, f"{path}.{k}")
            elif e != g:
                bad.append(f"{path}: expected {e!r} got {g!r}")
        walk(exp, result)
        if bad:
            print("MISMATCH:\n" + "\n".join(bad), file=sys.stderr)
            return 1
        print("VERIFY OK: all expected headline numbers reproduced from raw cases")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())

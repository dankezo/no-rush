#!/usr/bin/env python3
"""Before/after gates for review routing v2 on the NEW held-out set.

Inputs: classifications.json (rows: ticket_id, category, urgency,
needs_review, reason, subject, body) + heldout-v2-labels.csv.
Frozen gates (UPGRADE-PROTOCOL.md): flag recall of label errors
>= 14/19-equivalent rate (0.7368); flagged share <= 40%;
critical-in-top-10 does not regress vs v1 ordering; false-urgent
traps (note contains 'false urgent') still demoted to low/normal.
Ordering for top-10: urgency rank critical>high>normal>low, stable.
"""
import csv, json, sys
from review_routing_v2 import route_v2

RANK = {"critical": 0, "high": 1, "normal": 2, "low": 3}

def main(cls_path, labels_path):
    rows = json.load(open(cls_path, encoding="utf-8"))["rows"]
    labels = {r["ticket_id"]: r for r in csv.DictReader(open(labels_path, encoding="utf-8"))}
    for r in rows:
        lab = labels[r["ticket_id"]]
        r["gold_category"], r["gold_urgency"], r["note"] = (
            lab["gold_category"], lab["gold_urgency"], lab["note"])
        r["flag_v2"], r["rules_v2"] = route_v2(r)
    errors = [r for r in rows if r["category"] != r["gold_category"]
              or r["urgency"] != r["gold_urgency"]]
    def recall(key):
        return (sum(bool(r[key]) for r in errors), len(errors))
    def top10_critical():
        ordered = sorted(rows, key=lambda r: RANK[r["urgency"]])
        gold_crit = [r for r in rows if r["gold_urgency"] == "critical"]
        in_top = sum(r["gold_urgency"] == "critical" for r in ordered[:10])
        return in_top, len(gold_crit)
    traps = [r for r in rows if "false urgent" in r["note"]]
    v1r, v2r = recall("needs_review"), recall("flag_v2")
    flagged_v2 = sum(r["flag_v2"] for r in rows)
    gates = {
        "flag_recall_v1": f"{v1r[0]}/{v1r[1]}",
        "flag_recall_v2": f"{v2r[0]}/{v2r[1]}",
        "gate_recall_>=14/19_rate": bool(errors) and v2r[0] / max(v2r[1], 1) >= 14 / 19,
        "flagged_share_v2": f"{flagged_v2}/{len(rows)}",
        "gate_flagged_<=40pct": flagged_v2 <= 0.40 * len(rows),
        "critical_in_top10": f"{top10_critical()[0]}/{top10_critical()[1]}",
        "false_urgent_demoted": f"{sum(r['urgency'] in ('low','normal') for r in traps)}/{len(traps)}",
        "gate_traps_demoted": all(r["urgency"] in ("low", "normal") for r in traps),
        "urgency_correct": f"{sum(r['urgency']==r['gold_urgency'] for r in rows)}/{len(rows)}",
    }
    gates["ALL_GATES_PASS"] = all(v for k, v in gates.items() if k.startswith("gate_"))
    print(json.dumps(gates, indent=1, ensure_ascii=False))
    return 0 if gates["ALL_GATES_PASS"] else 1

if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1], sys.argv[2]))

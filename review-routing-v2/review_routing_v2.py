#!/usr/bin/env python3
"""Review routing v2: deterministic conflict/evidence gate AFTER model output.

Frozen 22/12/2026 per UPGRADE-PROTOCOL.md, before any v2 inference.
No prompt change. Input row: subject, body, category, urgency,
needs_review (v1 flag), reason. Output: (flag_v2, [rule names fired]).

Note: submitted classifier categories are billing/account/technical/
feature_request/other (no 'security' category), so the protocol's
security rule is implemented as security-evidence keywords instead.
"""
import re

EVIDENCE = {
    "outage": r"\b(down|outage|502|500 error|blank page|not loading|unavailable|treo|sập|lỗi toàn bộ|không vào được|không thanh toán được)\b",
    "security": r"\b(leaked|breach|unknown session|takeover|unauthorized|api keys? (leaked|posted)|đăng nhập lạ|bị hack)\b",
    "money": r"\b(charged|charge|refund|invoice|billing|payment|overcharg\w*|hoàn tiền|hóa đơn|trừ tiền|tính tiền)\b",
    "blocked": r"\b(locked out|suspended|cannot (log ?in|sign in|access|pay)|khóa|không đăng nhập được)\b",
}
TRIVIAL = r"\b(no rush|whenever|when you get a chance|someday|preference|cosmetic|typo|không vội|khi nào cũng được|thích thôi)\b"
MISSING = r"^\s*(it (does not|doesn't|stopped) work|there is a problem|nó không chạy|problem with my account)\b"

def _hit(pat, text):
    return re.search(pat, text, re.I) is not None

def route_v2(row):
    text = f"{row.get('subject','')} {row.get('body','')}"
    reason = str(row.get("reason", ""))
    urg, cat = row.get("urgency"), row.get("category")
    rules = []
    strong = any(_hit(p, text) for p in EVIDENCE.values())
    # R1: critical claimed with no outage/security/money/blocked evidence
    if urg == "critical" and not strong:
        rules.append("R1_critical_no_evidence")
    # R2: money/security evidence present but urgency low/normal (under-triage)
    if urg in ("low", "normal") and (_hit(EVIDENCE["money"], text) and
            re.search(r"\b(charged twice|duplicate|overcharg\w*|refund.*(never|missing|chưa)|tính thừa|chưa về)\b", text, re.I)
            or _hit(EVIDENCE["security"], text)):
        rules.append("R2_evidence_undertriaged")
    # R3: missing-context marker
    if _hit(MISSING, text) or len(str(row.get("body", "")).split()) <= 4:
        rules.append("R3_missing_context")
    # R4: reason contradicts urgency (trivial wording vs high/critical,
    #     or severe wording in reason vs low/normal)
    if urg in ("high", "critical") and _hit(TRIVIAL, text):
        rules.append("R4_trivial_but_urgent")
    if urg in ("low", "normal") and any(_hit(p, reason) for p in
                                        (EVIDENCE["outage"], EVIDENCE["security"], EVIDENCE["blocked"])):
        rules.append("R4_reason_severe_but_low")
    # R5: category/urgency conflict: feature_request/other at critical,
    #     billing at critical without money evidence
    if urg == "critical" and cat in ("feature_request", "other"):
        rules.append("R5_category_urgency_conflict")
    if urg == "critical" and cat == "billing" and not _hit(EVIDENCE["money"], text):
        rules.append("R5_billing_critical_no_money")
    flag = bool(row.get("needs_review")) or bool(rules)
    return flag, rules

if __name__ == "__main__":
    import csv, json, sys
    rows = list(csv.DictReader(open(sys.argv[1], encoding="utf-8")))
    for r in rows:
        r["needs_review"] = str(r.get("needs_review", "")).lower() in ("true", "1", "yes")
        flag, rules = route_v2(r)
        print(json.dumps({"ticket_id": r.get("ticket_id"), "flag_v2": flag, "rules": rules},
                         ensure_ascii=False))

# Upgrade A - transparency pack schema

`cases.jsonl`: one JSON object per line, 100 lines total
(40 `dev` + 40 `en_heldout` + 20 `vi_heldout`).

Required per case: set, ticket_id, subject, body, prompt (exact string sent),
raw_response (exact model text), gold_category, gold_urgency,
category, urgency, needs_review, reason, latency_s.

VM state 22/12/2026: `dev40-inputs-gold.jsonl` has input + gold + exact
prompt for the 40 dev cases; prediction fields are null with
`_status: PENDING export from submitted Windows run`. The 60 held-out
cases and all raw responses live with the Codex run on Danny's Windows.

Acceptance (frozen): `python3 verify.py cases.jsonl --expect expected.json`
reproduces urgency 26/40 dev, 25/40 EN, 8/20 VI, critical recall 6/7 dev,
review flag catches 9/19 label errors. Mismatch = fix the pack, not prose.
`expected.json` template is in this folder; verify.py logic was tested on
`fixture-test.jsonl` (hand fixture, not entry data): pass + mismatch exit 1.

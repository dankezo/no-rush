#!/usr/bin/env python3
"""Run the pinned verifier's calculation with explicit scope for the one historical dev-only metric."""
from pathlib import Path
import collections,json,sys
import verify
HERE=Path(__file__).resolve().parent
rows=verify.load(Path(sys.argv[1]) if len(sys.argv)>1 else HERE/'cases.jsonl')
expected=json.loads((HERE/'expected.json').read_text(encoding='utf8'))
assert len(rows)==100 and len({(r['set'],r['ticket_id']) for r in rows})==100
assert all(type(r['needs_review']) is bool and all(isinstance(r[k],str) for k in ('subject','body','prompt','raw_response','reason')) and r['raw_response'].strip() and r['prompt'].strip() for r in rows)
result=verify.compute(rows)
dev=verify.compute([r for r in rows if r['set']=='dev'])
assert result['n_total']==expected['n_total']
for k, checks in expected['sets'].items():
 for field, value in checks.items(): assert result['sets'][k][field]==value,(k,field,value)
assert dev['review_flag_catches_errors']==expected['review_flag_catches_errors']
print(json.dumps({'headline_sets':result['sets'],'review_error_recall_development_only':dev['review_flag_catches_errors'],'review_error_recall_all_100':result['review_flag_catches_errors']},indent=2))
print('VERIFY OK (scope-aware): original expected.json preserved; 9/19 is development only.')

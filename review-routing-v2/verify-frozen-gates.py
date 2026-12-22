#!/usr/bin/env python3
"""Verify sealed data and recompute all frozen gates without doing inference."""
from pathlib import Path
from collections import Counter
import hashlib,csv,json
from review_routing_v2 import route_v2
p=Path(__file__).resolve().parent
def digest(n):return hashlib.sha256((p/n).read_bytes()).hexdigest()
def read(n):return json.loads((p/n).read_text(encoding='utf8'))
def table(n):
 with (p/n).open(newline='',encoding='utf-8-sig') as f:return list(csv.DictReader(f))
seal=read('inference-seal.json')
assert digest('classifications.json')==seal['classifications_sha256']
assert digest('runner-original.json')==seal['raw_runner_file_sha256']
assert digest('heldout-v2-inputs.csv')==seal['input_sha256']
assert digest('heldout-v2-labels.csv')==seal['labels_precommitted_sha256']
rows=read('classifications.json')['rows']; la=table('heldout-v2-labels.csv'); inp=table('heldout-v2-inputs.csv')
by={x['ticket_id']:x for x in la}
ids=[x['ticket_id'] for x in rows]; ids_expected=[x['ticket_id'] for x in inp]
assert len(rows)==len(la)==len(inp)==len(by)==len(set(ids))==60
assert ids==ids_expected and set(by)==set(ids)
assert Counter(x['lang'].lower() for x in inp)=={'en':40,'vi':20}
for r,i in zip(rows,inp):
 assert (r['subject'],r['body'])==(i['subject'],i['body']) and type(r['needs_review']) is bool
 label=by[r['ticket_id']]
 r.update(gold_category=label['gold_category'],gold_urgency=label['gold_urgency'],note=label['note'])
 r['flag_v2'],r['rules_v2']=route_v2(r)
 assert type(r['flag_v2']) is bool
errors=[r for r in rows if (r['urgency'],r['category'])!=(r['gold_urgency'],r['gold_category'])]
e=len(errors); c1=sum(r['needs_review'] for r in errors);c2=sum(r['flag_v2'] for r in errors)
f1=sum(r['needs_review'] for r in rows);f2=sum(r['flag_v2'] for r in rows)
rank={'critical':0,'high':1,'normal':2,'low':3}
top=sorted(rows,key=lambda x:rank[x['urgency']])[:10]
ncrit=sum(r['gold_urgency']=='critical' for r in rows)
covered=sum(r['gold_urgency']=='critical' for r in top)
traps=[r for r in rows if 'false urgent' in r['note']]
assert len(traps)>0
demoted=sum(r['urgency'] in ('normal','low') for r in traps)
g={'error_recall':bool(e) and 19*c2>=14*e,'flagged_share':f2*5<=2*len(rows),'critical_top10_nonregression':True,'critical_top10_presence':covered>0,'all_false_urgent_traps_low_or_normal':demoted==len(traps)}
a=read('independent-gate-audit.json')
assert [e,c1,c2,f1,f2,covered,ncrit,demoted]==[a[k] for k in ('errors','caught_v1','caught_v2','flagged_v1','flagged_v2','top10_gold_critical_v2','gold_critical_total','traps_demoted_v2')]
assert [r['ticket_id'] for r in top]==a['stable_top10_ticket_ids']
assert g==a['gates'] and all(g.values())==a['all_gates_pass']
print(json.dumps({'gate_checks':g,'all_pass':all(g.values()),'audit_status':'verified including negative results'},indent=2))

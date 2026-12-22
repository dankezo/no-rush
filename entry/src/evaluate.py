"""Join to gold after inference. No predictions or labels are repaired here."""
from pathlib import Path
import math, statistics, sys, csv, json, re, collections
ROOT=Path(__file__).resolve().parents[1]
def read(p): return json.loads(p.read_text(encoding='utf8'))
def dump(p,x): p.write_text(json.dumps(x,ensure_ascii=False,indent=2),encoding='utf8')
def route(r):
    # Additional human controls. Never overwrites Spark's labels or flag.
    s=(r['subject']+' '+r['body']).lower()
    if not r['attempts'][-1]['valid']:return 'Invalid JSON'
    if not r['body'].strip() or len(r['body'].split())<5:return 'Ask for context'
    if re.search(r'\b(access|security|employee|suspend\w*|delete|password|locked|login|log in|two-factor|email|gdpr)\b',s):return 'Verify identity'
    if r['urgency']=='critical' or re.search(r'\b(outage|down|orders|all|every|customers|revenue|production)\b',s):return 'Check impact'
    if r['category']=='billing' or re.search(r'\b(card|refund|payment|charged|invoice|prices?)\b',s):return 'Check billing'
    if r['needs_review'] or re.search(r'\b(urgent|critical)\b',s):return 'Check wording'
    return 'Standard'
def score(folder):
    doc=read(folder/'classifications.json')
    vn=doc['profile']=='vn'
    with (ROOT/'data'/('vn.csv' if vn else 'tickets.csv')).open(encoding='utf-8-sig',newline='') as f:gold=list(csv.DictReader(f))
    rows=doc['rows']
    n=len(rows)
    assert n==len(gold)==(5 if vn else 40)
    assert len({r['ticket_id'] for r in rows})==n
    misses=[]; cat=urg=tp=0
    flagged=[]; priority=[]; crit=[]; traps=[]; delays=[]; fallback=[];queue=[]
    for r,g in zip(rows,gold,strict=True):
        id=r['ticket_id']
        assert all(r[k]==g[k] for k in ('ticket_id','subject','body'))
        valid=r['attempts'][-1]['valid']
        if valid:
            parsed=json.loads(r['attempts'][-1]['raw'])
            assert all(r[k]==parsed[k] for k in ('category','urgency','needs_review','reason','suggested_action'))
        else:fallback.append(id)
        c=valid and r['category']==g['gold_category']
        u=valid and r['urgency']==g['gold_urgency']
        cat+=c;urg+=u
        if g['gold_urgency']=='critical':crit.append(u)
        if id in ('T04','T16','T26','V02'):traps.append(u)
        lane=route(r) if not vn else 'Manual'
        if lane!='Standard':priority.append(id)
        if r['needs_review']:flagged.append(id)
        if not (c and u):
            misses.append(dict(id=id,gold=[g['gold_category'],g['gold_urgency']],pred=[r['category'],r['urgency']],review=r['needs_review'],reference=g['note'],reason=r['reason']))
        delays.append(r['latency_s'])
        queue.append([id,r['urgency'],lane,r['subject'],r['category'],'Yes' if r['needs_review'] else 'No',r['suggested_action'],r['body'] or '(empty)',r['reason']])
    def review(ids):
        hits=sum(m['id'] in ids for m in misses)
        return dict(count=len(ids),caught=hits,precision=hits/len(ids) if ids else None,recall=hits/len(misses) if misses else None,ids=ids)
    rt=read(folder/'runtime.json')
    m=dict(n=n,category=cat,category_accuracy=cat/n,urgency=urg,urgency_accuracy=urg/n,both=n-len(misses),both_accuracy=1-len(misses)/n,
       critical_recall=f'{sum(crit)}/{len(crit)}',false_urgent_low=f'{sum(traps)}/{len(traps)}',needs_review=review(flagged),
       retries=sum(len(r['attempts'])-1 for r in rows),fallback=fallback,load_s=rt['load_s'],total_s=sum(delays),loop_s=doc['wall_s'],
       mean_s=statistics.mean(delays),median_s=statistics.median(delays),p95_s=sorted(delays)[math.ceil(.95*n)-1],
       distribution=dict(collections.Counter(r['urgency'] for r in rows)),misses=misses)
    if not vn:
        m['additional_review']=review(priority)
        with (folder/'queue.csv').open('w',encoding='utf8',newline='') as f:
            w=csv.writer(f);w.writerow('ticket urgency checkpoint subject category flag action body reason'.split());w.writerows(queue)
    dump(folder/'metrics.json',m)
    print(folder.name,cat,urg,m['both'],m['critical_recall'],m['false_urgent_low'],len(flagged),m['retries'])
if __name__=='__main__':score(ROOT/sys.argv[1])

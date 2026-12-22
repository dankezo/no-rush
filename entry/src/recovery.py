"""Replay a damaged handoff on disposable copies of the 40-ticket policy export.
Uses only the verified local exporter. No Spark invocation or gold labels.
"""
import csv,hashlib,json,os,shutil,subprocess,sys,tempfile
from pathlib import Path
from zipfile import BadZipFile
from openpyxl import load_workbook
from evaluate import route
HERE=Path(__file__).resolve().parent
BOOK='support-triage.xlsx'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_bytes())
def check(ok,what):
    if not ok: raise ValueError(what)
def snapshot(p):
    w=load_workbook(p,read_only=True,data_only=False)
    try:
        check(w.sheetnames==['Triage','Summary','Methodology'],'sheets')
        return [[[c.value for c in row] for row in sheet.rows] for sheet in w]
    finally:w.close()
def drill(src,out):
    if not __debug__ or os.environ.get('PYTHONOPTIMIZE'):raise RuntimeError('Disable Python optimization')
    check(not out.exists(),'Choose a new destination')
    book=src/BOOK
    before={f:sha(src/f) for f in [BOOK,'queue.csv','classifications.json','verified.json']}
    check(before[BOOK]==read(src/'verified.json')['sha256'],'changed reference workbook')
    v=read(src/'classifications.json')
    check(v['profile']=='policy' and len(v['rows'])==40,'policy fixture')
    rows=[]
    for r in v['rows']:
        attempt=r['attempts'][-1]
        if attempt['valid']:
            raw=json.loads(attempt['raw'])
            check(all(raw[k]==r[k] for k in ('category','urgency','needs_review','suggested_action','reason')),'saved response mismatch')
        rows.append([r['ticket_id'],r['urgency'],route(r),r['subject'],r['category'],'Yes' if r['needs_review'] else 'No',r['suggested_action'],r['body'] or '(empty)',r['reason']])
    check(len(set(r[0] for r in rows))==40,'duplicate source')
    levels=['critical','high','normal','low']
    expected=sorted(rows,key=lambda r:(levels.index(r[1]),r[0]))
    ref=snapshot(book)
    check(ref[0][1:]==expected,'bad reference data')
    with tempfile.TemporaryDirectory(dir=HERE.parent,prefix='drill-') as name:
        stage=Path(name)
        with (stage/'queue.csv').open('x',newline='',encoding='utf8') as f:
            wr=csv.writer(f);wr.writerow('ticket urgency checkpoint subject category flag action body reason'.split());wr.writerows(rows)
        check(sha(stage/'queue.csv')==before['queue.csv'],'source queue changed')
        def execute(*args):
            subprocess.run(['node',HERE/'harness-run.mjs',stage.name,*args],check=True,cwd=HERE.parent.parent)
        def diff(p):
            try:data=snapshot(p)
            except BadZipFile:return ['BadZipFile']
            if data[1:]!=ref[1:] or data[0][0]!=ref[0][0] or len(data[0])!=41:return ['sheet mismatch']
            return [f'{i}:{k}' for i,(l,r) in enumerate(zip(data[0][1:],expected,strict=True),2) for k,(x,y) in enumerate(zip(l,r,strict=True),1) if x!=y]
        candidate=stage/BOOK
        candidate.write_bytes(book.read_bytes()[:720])
        failures={'truncated':diff(candidate)}
        w=load_workbook(book)
        s=w['Triage'];s['A3']=s['A2'].value;w.save(candidate);w.close()
        failures['duplicate']=diff(candidate)
        w=load_workbook(book);s=w['Triage']
        i=next(n for n,r in enumerate(expected,2) if r[0]=='T04')
        k=next(n for n,r in enumerate(expected,2) if r[1]!=expected[i-2][1])
        s.cell(i,2).value,s.cell(k,2).value=s.cell(k,2).value,s.cell(i,2).value
        w.save(candidate);w.close()
        failures['swap']=diff(candidate)
        check(failures=={'truncated':['BadZipFile'],'duplicate':['3:1'],'swap':[f'{n}:2' for n in sorted([i,k])]},'fault not reproduced')
        execute('--counts-only')
        for f in (BOOK,'harness-log.json','delivery-check.json'):
            (stage/f).rename(stage/('swap-'+f))
        counts=read(stage/'swap-delivery-check.json')['sheets'][0]['rows'][0]
        check(counts==read(src/'delivery-check.json')['sheets'][0]['rows'][0],'count diagnostic changed')
        execute()
        check(not diff(candidate) and sha(candidate)==read(stage/'verified.json')['sha256'],'rebuild mismatch')
        check(all(sha(src/f)==h for f,h in before.items()),'reference changed')
        proof=dict(source_sha256=before,rejected=failures,swapped=[expected[n-2][0] for n in [k,i]],sql_counts_after_swap=counts,triage_cells=40*9,all_sheet_values_matched=True,original_unchanged=True,recovered_sha256=sha(candidate),new_inference_calls=0)
        (stage/'recovery.json').write_text(json.dumps(proof,indent=2),encoding='utf8')
        out.parent.mkdir(parents=True,exist_ok=True)
        with tempfile.TemporaryDirectory(dir=out.parent) as temp:
            copy=Path(temp)/'proof'
            shutil.copytree(stage,copy)
            check(sha(copy/BOOK)==proof['recovered_sha256'],'copy changed')
            copy.rename(out)
        print('Recovery PASS',proof)
if __name__=='__main__':drill(Path(sys.argv[1]).resolve(),Path(sys.argv[2]).resolve())


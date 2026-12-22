"""Recalculate the published run with Python's standard library. No downloads."""
from pathlib import Path
import hashlib,json,sys,tempfile,shutil,subprocess,csv,statistics
from zipfile import ZipFile
import xml.etree.ElementTree as ET
here=Path(__file__).resolve().parent
out=here.parent/'output'
def read(p):return json.loads(p.read_text(encoding='utf-8'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def compare(a,b):
    x=read(a/'classifications.json')['rows']; y=read(b/'classifications.json')['rows']
    assert len(x)==len(y)==40
    assert all(r['ticket_id']==s['ticket_id'] and r['prompt']==s['prompt'] for r,s in zip(x,y))
    def changes(keys):return [r['ticket_id'] for r,s in zip(x,y) if any(r[k]!=s[k] for k in keys)]
    raw=[r['ticket_id'] for r,s in zip(x,y) if [t['raw'] for t in r['attempts']]!=[t['raw'] for t in s['attempts']]]
    return dict(n=len(x),label_changes=changes(['category','urgency']),flag_changes=changes(['needs_review']),raw_changes=raw)
def sheet(z,k):
    root=ET.fromstring(z.read('xl/worksheets/sheet%d.xml'%k))
    result=[]
    for row in root.findall('.//{*}sheetData/{*}row'):
        cells=[]
        for c in row.findall('{*}c'):
            assert c.get('t')!='e' and c.find('{*}f') is None
            cells.append(''.join(c.itertext()))
        result.append(cells)
    return result
def audit():
    if not __debug__:raise RuntimeError('Do not disable assertions')
    with tempfile.TemporaryDirectory() as t:
        d=Path(t)
        shutil.copytree(here/'data',d/'data')
        (d/'src').mkdir()
        shutil.copy(here/'src/evaluate.py',d/'src')
        for label,folder in [('base',out/'baseline'),('policy',out/'policy-first'),('vn',out/'vn'),('filmed',out)]:
            f=d/label;f.mkdir()
            for k in ('runtime.json','classifications.json'):shutil.copy(folder/k,f)
            subprocess.run([sys.executable,d/'src/evaluate.py',label],check=True)
            assert read(f/'metrics.json')==read(folder/'metrics.json')
            if label=='filmed':assert (f/'queue.csv').read_bytes()==(out/'queue.csv').read_bytes()
    with (out/'queue.csv').open(encoding='utf8',newline='') as f:rows=list(csv.reader(f))[1:]
    levels='critical high normal low'.split()
    rows.sort(key=lambda r:(levels.index(r[1]),r[0]))
    with ZipFile(out/'support-triage.xlsx') as z:
        assert sheet(z,1)[1:]==rows
        summary=sheet(z,2)[1:]
        assert len(sheet(z,3))==10
    check=read(out/'verified.json')
    assert check['sha256']==sha(out/'support-triage.xlsx')
    assert check['rows']=={r[0]:i for i,r in enumerate(rows,2)}
    counts=[]
    for level in levels:
        group=[r for r in rows if r[1]==level]
        counts.append(len(group))
        p=sum(r[2]!='Standard' for r in group)
        if group:assert [level,str(len(group)),str(sum(r[5]=='Yes' for r in group)),str(p),str(len(group)-p)] in summary
    assert read(out/'delivery-check.json')['sheets'][0]['rows'][0]==[40,40,0,sum(r[5]=='Yes' for r in rows),*counts]
    assert read(out/'negative-control.json')['sheets'][0]['rows'][0]==[39,39,0,*[sum(r[5]=='Yes' for r in rows if r[0]!='T04')],*[sum(r[1]==k and r[0]!='T04' for r in rows) for k in levels]]
    assert compare(out/'policy-first',out)==read(out/'repeat.json')
    print('PASS: raw predictions, metrics, repeat, checkpoints, 360 cells, counts, SQL and workbook SHA-256')
if __name__=='__main__':audit()

"""Offline verification. Python 3.12 standard library only."""
from pathlib import Path
import random,collections,sys,hashlib,subprocess,json
from zipfile import ZipFile
import xml.etree.ElementTree as ET
root=Path(__file__).resolve().parent
def check(ok,k):
    if not ok: raise ValueError(k)
def read(p):return json.loads((root/p).read_text(encoding='utf8'))
if not __debug__:raise SystemExit('Run without -O')
for line in (root/'SHA256SUMS.txt').read_text().splitlines():
    h,name=line.split('  ',1)
    f=(root/name).resolve()
    check(f.is_relative_to(root) and hashlib.sha256(f.read_bytes()).hexdigest()==h,name)
subprocess.run([sys.executable,'-B',root/'entry/audit.py'],check=True)
subprocess.run([sys.executable,'-B',root/'entry/check_recovery.py'],check=True)
for key,a in read('proof/scorecard.json')['data'].items():
    n=len(a)
    verdict=collections.Counter()
    for seed in range(62000,62100):
        seq=a.copy();random.Random(seed).shuffle(seq)
        def reached(col):return sum(r[2] for r in sorted(seq,key=lambda x:x[col])[:10])
        diff=reached(8)-reached(7)
        verdict['win' if diff>0 else 'loss' if diff<0 else 'tie']+=1
    print(key,'top ten vs urgency with arrival ties',dict(verdict))
    for col in [5,6]:check(sorted(r[col] for r in a)==list(range(1,n+1)),key)
    print(key,n,'category, urgency, both, critical detected, critical total:',sum(x[0] for x in a),sum(x[1] for x in a),sum(x[0]*x[1] for x in a),sum(x[2]*x[3] for x in a),sum(x[2] for x in a))
    for b in (5,10):print('first',b,[sum(r[2] for r in a if r[col]<=b) for col in (5,6)])
    print('last critical',[max(r[col] for r in a if r[2]) for col in (5,6)])
p=root/'output/support-triage.xlsx'
with ZipFile(p) as z:
    cells=[[ ''.join(c.itertext()) for c in row.findall('{*}c')] for row in ET.fromstring(z.read('xl/worksheets/sheet1.xml')).findall('.//{*}sheetData/{*}row')][1:]
ids=[x[0] for x in cells]
check(len(set(ids))==40 and len(ids)==40,'positive')
for bad in (ids[:-1],ids[:1]+ids[:1]+ids[2:]):
    check(len(bad)!=40 or len(set(bad))!=40,'negative')
    print('REJECT',len(bad),'rows',len(set(bad)),'unique IDs')
print('PASS. Development predictions checked from raw responses. Held-out counts recomputed from de-identified indicator rows only.')

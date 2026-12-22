"""Offline audit of the archived recovery drill. Standard library, no Office required."""
from pathlib import Path
import sys,html
from audit import read,sha,sheet,ZipFile
if not __debug__: raise SystemExit('Use Python without -O')
root=Path(__file__).resolve().parents[1]
out=root/'output'
rec=root/'proof/recovery'
r=read(rec/'recovery.json')
for f,h in r['source_sha256'].items():assert sha(out/f)==h
book='support-triage.xlsx'
def pages(p):
    with ZipFile(p) as z:return [sheet(z,i) for i in (1,2,3)]
a,b,c=pages(out/book),pages(rec/('swap-'+book)),pages(rec/book)
assert a==c and b[1:]==a[1:]
assert sha(rec/book)==r['recovered_sha256']==read(rec/'verified.json')['sha256']
assert sha(rec/'queue.csv')==sha(out/'queue.csv')
assert len(a[0])==41 and all(len(row)==9 for row in a[0])
def diffs(data):
    return [f'{i}:{j}' for i,(u,v) in enumerate(zip(a[0],data[0],strict=True),1)
        for j,(x,y) in enumerate(zip(u,v,strict=True),1) if x!=y]
assert diffs(b)==r['rejected']['swap']==['2:2','30:2']
assert [a[0][i][:2] for i in (1,29)]==[['T01','critical'],['T04','low']]
assert [b[0][i][1] for i in (1,29)]==['low','critical']
sql=read(out/'delivery-check.json')
for f in ('delivery-check.json','swap-delivery-check.json'):
    q=read(rec/f)
    assert q['query']==sql['query'] and q['sheets'][0]['rows']==sql['sheets'][0]['rows']==[r['sql_counts_after_swap']]
assert read(rec/'negative-control.json')['sheets'][0]['rows'][0][:3]==[39,39,0]
assert [x['operation'] for x in read(rec/'harness-log.json')]==['excel','inspect','calculate','calculate']
assert r['rejected']['duplicate']==['3:1'] and r['rejected']['truncated']==['BadZipFile']
print('PASS  Same SQL counts. Swap rejected at B2 and B30. Rebuilt all three sheets with matching values.')
page=(root/'entry/recovery-template.html').read_text(encoding='utf8')
for n,data in enumerate((a,b,c)):
    text=''
    for i in [1,29]:
        row=data[0][i]
        text+='<tr><td>B%d</td><td><strong>%s</strong> &nbsp; %s</td><td>%s</td><td class="%s">%s</td></tr>'%(i+1,row[0],html.escape(row[3]),a[0][i][1],('bad' if n==1 else 'ok'),row[1])
    page=page.replace('@rows'+str(n),text)
page=page.replace('@counts',' · '.join(map(str,r['sql_counts_after_swap'][4:])))
dest=root/'recovery.html'
if '--build' in sys.argv:dest.write_text(page,encoding='utf8',newline='\n')
else:assert page==dest.read_text(encoding='utf8')


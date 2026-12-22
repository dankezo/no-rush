"""Presentation-only formatting and an independent cell-for-cell release check."""
from evaluate import *
from openpyxl import load_workbook
from openpyxl.styles import Font,Alignment,PatternFill
from openpyxl.utils import get_column_letter
from hashlib import sha256
import textwrap
folder=Path(sys.argv[1])
book=folder/'support-triage.xlsx'
wb=load_workbook(book)
assert wb.sheetnames==['Triage','Summary','Methodology']
colors={'critical':('FFE2DE','9B262B'),'high':('FFEFCD','884707'),'normal':('E1F0FD','215783'),'low':('DAF3E9','116151')}
if sys.argv[2]=='style':
    for ws,widths,tab in zip(wb,[[12,15,23,39,22,12,42,57,54],[21,18,18,18,18],[25,100]],['087969','245278','8B6A42']):
        ws.sheet_view.showGridLines=False
        ws.sheet_properties.pageSetUpPr.fitToPage=True
        ws.page_setup.orientation='landscape'
        ws.page_setup.fitToWidth=1
        ws.page_setup.fitToHeight=0
        ws.print_title_rows='1:1'
        ws.sheet_properties.tabColor=tab
        ws.sheet_view.zoomScale=90 if ws.title=='Triage' else 100
        for j,w in enumerate(widths,1):ws.column_dimensions[get_column_letter(j)].width=w
        for i,row in enumerate(ws.rows,1):
            lines=max(len(textwrap.wrap(str(c.value),width=max(6,int(w*.85)))) for c,w in zip(row,widths))
            ws.row_dimensions[i].height=32 if i==1 else max(35,15*lines+11)
            for j,c in enumerate(row,1):
                assert c.data_type not in ('e','f')
                bg,fg=('132F46','FFFFFF') if i==1 else ('F1F6F8' if i%2==0 else 'FFFFFF','18374C')
                bold=i==1 or j==1
                if i>1 and c.value in colors:bg,fg=colors[c.value];bold=True
                if i>1 and ws.title=='Triage' and (j==3 and c.value!='Standard' or j==6 and c.value=='Yes'):fg='046455';bold=True
                c.fill=PatternFill('solid',fgColor=bg)
                c.font=Font(name='Calibri',size=11 if i==1 else 10,bold=bold,color=fg)
                c.alignment=Alignment(horizontal='right' if isinstance(c.value,int) else 'left',vertical='center',wrap_text=True,indent=1)
    wb.save(book)
else:
    with (folder/'queue.csv').open(encoding='utf8',newline='') as f: queue=list(csv.reader(f))[1:]
    levels=['critical','high','normal','low']
    expect=sorted(queue,key=lambda r:(levels.index(r[1]),r[0]))
    assert list(wb.worksheets[0].values)[1:]==list(map(tuple,expect))
    summary=[]
    for level in levels:
        subset=[r for r in queue if r[1]==level]
        if subset:
            count=sum(r[2]!='Standard' for r in subset)
            summary.append((level,len(subset),sum(r[5]=='Yes' for r in subset),count,len(subset)-count))
    assert list(wb.worksheets[1].values)[1:]==summary
    assert len(set(r[0] for r in queue))==len(queue)==40
    assert all(c.data_type not in ('e','f') for sheet in wb for row in sheet for c in row)
    gate=read(folder/'delivery-check.json')
    negative=read(folder/'negative-control.json')
    assert any(s['file']==book.name and s['sheet']=='Triage' for s in gate['sources'])
    assert negative['sheets'][0]['rows'][0][:3]==[39,39,0]
    assert gate['sheets'][0]['rows'][0]==[40,40,0,sum(r[5]=='Yes' for r in queue),*[sum(r[1]==k for r in queue) for k in levels]]
    dump(folder/'verified.json',dict(status='PASS',sha256=sha256(book.read_bytes()).hexdigest(),triage_cells=len(queue)*9,summary=summary,negative='REJECT',rows={r[0]:i for i,r in enumerate(expect,2)}))
    print('Verified',book.name,'against all source predictions and summary counts.')

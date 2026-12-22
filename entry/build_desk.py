"""Build two separate pages offline. Never attach evaluation data to the operator page."""
from pathlib import Path
import csv,json,sys
from queue_policy import safety
base=Path(__file__).resolve().parents[1]
out=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else base/'output'
p=Path(__file__).parent
data=json.loads((out/'classifications.json').read_text(encoding='utf8'))['rows']
assert len({x['ticket_id'] for x in data})==len(data)
rank=json.loads((out/'verified.json').read_text(encoding='utf8'))['rows']
items=[]
for x in sorted(data,key=lambda r:rank[r['ticket_id']]):
    y=safety(x|dict(valid=x['attempts'][-1]['valid']))
    items.append(dict(ticket=x['ticket_id'],row=rank[x['ticket_id']],subject=x['subject'],body=x['body'] or '(empty)',category=x['category'],urgency=x['urgency'],flag='Yes' if x['needs_review'] else 'No',reason=x['reason'],evidence=y['evidence'],action=y['action'].removeprefix('Human review only: '),checkpoint=y['checkpoint']))
src=(p/'desk-template.html').read_text(encoding='utf8')
def safe(d):return json.dumps(d,ensure_ascii=False).replace('<',r'\u003c')
op=src.split('<section id="lab"')[0]+'</main>\n<script>'+src.split('<script>')[1].split('function chart()')[0]+'show()\n</script></html>'
op=op.replace('C=__SCORES__,','').replace('__QUEUE__',safe(items))
op=op.replace('<button id="testTab">Queue experiment</button>','<a href="experiment.html">Queue experiment ↗</a>' if len(sys.argv)==1 else '')
if len(sys.argv)>1:
    (out/'desk.html').write_text(op.replace('output/support-triage.xlsx','support-triage.xlsx'),encoding='utf8')
else:
    (base/'desk.html').write_text(op,encoding='utf8')
    scores=json.loads((base/'proof/scorecard.json').read_text(encoding='utf8'))
    lab=src.split('<section id="desk">')[0].replace('<button id="queueTab" class="on">Review desk</button><button id="testTab">Queue experiment</button>','<a href="desk.html">← Review desk</a>')+'<section id="lab" class="panel">'+src.split('<section id="lab" class="panel" hidden>')[1].split('<script>')[0]
    lab+='<script>const C='+safe(scores['data'])+',g=id=>document.getElementById(id)\nfunction chart()'+src.split('function chart()')[1].split('function mode(t)')[0]+"g('lang').onchange=g('limit').oninput=chart;chart()</script></html>"
    (base/'experiment.html').write_text(lab,encoding='utf8')

import path from 'node:path'
import fs from 'node:fs'
import {execFileSync} from 'node:child_process'
import {loadSkillCatalog} from '../../harness/packages/core/src/skills/catalog.js'
import {StructuredSkillExecutor} from '../../harness/packages/core/src/skills/structured-executor.js'
const base=path.resolve(import.meta.dirname,'../..'), root=path.join(base,'entry',process.argv[2]||'output')
const resources=path.join(base,'harness/resources'), directory=path.join(resources,'python')
const python=path.join(base,'.venv/Scripts/python.exe')
const catalog=await loadSkillCatalog(path.join(resources,'skills'))
const skill=catalog.skills.find(s=>s.id==='edge-tables')
if(!skill)throw Error('Missing edge-tables')
const executor=new StructuredSkillExecutor({directory}), startedAt=Date.now()
const signal=new AbortController().signal, book='support-triage.xlsx'
const events=[]
function save(){
 const data=JSON.stringify(events,null,2).replaceAll(JSON.stringify(root).slice(1,-1),'.').replaceAll(root.replaceAll('\\','/'),'.')
 fs.writeFileSync(path.join(root,'harness-log.json'),data)
}
async function run(operation,parameters){
 const e={skill:skill.id,operation,parameters,utc:new Date(),access:[]}
 events.push(e);save()
 const res=await executor.execute({skill,baseDirectory:skill.directory,operation,parameters,directory:root,startedAt,python,signal,
 environment:{...process.env,PYTHONUTF8:'1',PYTHONPATH:directory},
 authorize:async({tool,targets})=>{
   for(const target of targets){
     const local=path.relative(root,path.resolve(root,target))
     if(![book,'queue.csv','delivery-check.json','negative-control.json'].includes(local))throw Error('Unexpected path '+local)
     e.access.push({tool,local})
   }
 }})
 e.result=res.result;e.done=new Date();save()
 console.log(operation,parameters.output||parameters.file,JSON.stringify(e.result).slice(0,120))
}
const rank="CASE urgency WHEN 'critical' THEN 1 WHEN 'high' THEN 2 WHEN 'normal' THEN 3 ELSE 4 END"
const spec=['## Triage','```sql',
 'SELECT ticket AS Ticket, urgency AS Urgency, checkpoint AS Checkpoint, subject AS Subject, category AS Category, flag AS Flag, action AS "Proposed action", body AS "Original message", reason AS "Spark reason" FROM queue ORDER BY '+rank+', ticket','```',
 '## Summary','```sql',
 "SELECT urgency AS Urgency, count(*) AS Tickets, count(*) FILTER (WHERE flag='Yes') AS Flagged, count(*) FILTER (WHERE checkpoint <> 'Standard') AS Priority, count(*) FILTER (WHERE checkpoint='Standard') AS Standard FROM queue GROUP BY urgency ORDER BY "+rank,'```',
 '## Methodology','| Field | How to use this queue |','|---|---|',
 '| Start here | Read critical first. Check the original message before acting. All suggestions are drafts. |',
 '| Checkpoint | A separate English rule marks the first check to make. Standard tickets still need a person. |',
 '| Flag | Spark requested review, or the response failed validation twice. No means no flag, never approval. |',
 '| Priority | All checkpoints except Standard. This includes critical, sensitive and ambiguous cases. |',
 '| Safety | Verify identity and impact. A human approves every refund, access change, deletion and reply. |',
 '| Source | Synthetic tickets.csv. Only the subject and body enter the prompt. Gold is used for scoring. |',
 '| Inference | Spark-X2.6-1.7B Q4_K_M on CPU via SparkACEHarness. Temperature 0. Details in runtime.json. |',
 '| Snapshot | edge-tables SQL at export time. Rerun for new results. No live connection or automatic actions. |',
 '| Audit | See delivery-check.json for the SQL readback and metrics.json for label errors. |'].join('\n')
const verifyOnly=process.argv[3]==='--counts-only'
if(!verifyOnly){
await run('excel',{output:book,data:['queue.csv'],spec,replace:true})
execFileSync(python,[path.join(import.meta.dirname,'finish.py'),root,'style'])
await run('inspect',{file:book})
}
const query=`SELECT count(*) AS rows_total, count(DISTINCT Ticket) AS distinct_ids,
 count(*) FILTER (WHERE coalesce(trim(Ticket),'')='' OR coalesce(trim(Subject),'')='' OR coalesce(trim("Proposed action"),'')='' OR coalesce(trim("Original message"),'')='' OR coalesce(trim("Spark reason"),'')='' OR coalesce(trim(Checkpoint),'')='' OR coalesce(Flag,'') NOT IN ('Yes','No') OR coalesce(Category,'') NOT IN ('account','billing','technical','feature_request','other') OR coalesce(Urgency,'') NOT IN ('low','normal','high','critical')) AS invalid_rows,
 count(*) FILTER (WHERE Flag='Yes') AS flagged, count(*) FILTER (WHERE Urgency='critical') AS critical, count(*) FILTER (WHERE Urgency='high') AS high, count(*) FILTER (WHERE Urgency='normal') AS normal, count(*) FILTER (WHERE Urgency='low') AS low FROM Triage`
for(const negative of (verifyOnly?[false]:[true,false])){
 const output=negative?'negative-control.json':'delivery-check.json'
 await run('calculate',{data:[book],query:query+(negative?" WHERE Ticket <> 'T04'":''),output,basis:negative?'Intentional omission in query only. Must fail.':'Reopen the delivered XLSX. Require 40 unique tickets and complete labels, actions and evidence.'})
 const [n,ids,bad]=JSON.parse(fs.readFileSync(path.join(root,output))).sheets[0].rows[0]
 const pass=n===40 && ids===40 && bad===0
 if(pass===negative || (negative&&n!==39))throw Error('Gate mismatch')
 console.log(output,pass?'PASS':'REJECT',n,ids,bad)
}
if(!verifyOnly)execFileSync(python,[path.join(import.meta.dirname,'finish.py'),root,'verify'],{stdio:'inherit'})

import path from 'node:path'
import fs from 'node:fs'
import os from 'node:os'
import {spawn} from 'node:child_process'
import {once} from 'node:events'
import {LocalModelService} from '../../harness/packages/core/src/model/local-model-service.js'
import {LlamaRuntime} from '../../harness/packages/core/src/model/llama-runtime.js'
import {importModelFile} from '../../harness/packages/core/src/model/model-files.js'
const base=path.resolve(import.meta.dirname,'../..'), root=path.join(base,'.spark')
const resources=path.join(base,'harness/resources/local-model')
const read=f=>JSON.parse(fs.readFileSync(path.join(resources,f),'utf8'))
const pin=read('runtime.json'),catalog=read('catalog.json'), model=catalog.models[0], id=model.id
const directory=path.join(resources,'runtime/win32-x64')
const output=path.join(base,'entry',process.argv[2]||'output')
fs.mkdirSync(output,{recursive:true})
const states=[]
let runtime
runtime=new LlamaRuntime({directory,root:path.join(root,'process'),pin,onChange:()=>states.push({utc:new Date(),...runtime.snapshot()})})
const service=new LocalModelService({root,catalog,runtime,settings:{read:async()=>({}),write:async()=>{}}})
try{
 await service.initialize()
 const file=model.files[0]
 if(!fs.existsSync(service.filename(model))) await importModelFile(path.join(base,file.name),service.filename(model),file,{signal:new AbortController().signal})
 await service.configure(id,{device:'none',gpuLayers:0,threads:4,contextWindow:2048,outputTokenLimit:220,idleSeconds:600,kvCache:'f16',generationAcceleration:false})
 const t=performance.now()
 await service.start(id)
 const load_s=(performance.now()-t)/1000, ep=service.endpoint(id)
 const info={utc:new Date(),harness:'9f77f678277b483671c6e49aefe53f853eefc379',node:process.version,os:os.release(),cpu:os.cpus()[0].model.trim(),logical:os.cpus().length,ram_bytes:os.totalmem(),runtime:pin.targets['win32-x64'].commit,repo:model.repository,revision:'547ea7e236a6021ff027eab8e393f1bc38b6de81',file:file.name,size:file.size,sha256:file.sha256,gateway:'LocalModelService / LocalModelGateway on 127.0.0.1',load_s,states,snapshot:runtime.snapshot()}
 fs.writeFileSync(path.join(output,'runtime.json'),JSON.stringify(info,null,2))
 console.log('SparkACEHarness',id,info.snapshot.status,load_s.toFixed(3),'s')
 const proc=spawn(path.join(base,'.venv/Scripts/python.exe'),[path.join(import.meta.dirname,'classify.py'),output,...process.argv.slice(3)],{stdio:'inherit',env:{...process.env,PYTHONUTF8:'1',SPARK_URL:ep.baseUrl,SPARK_KEY:ep.providerKey,SPARK_ID:id}})
 const [code]=await once(proc,'exit')
 if(code!==0) throw Error('Classifier failed: '+code)
} finally {await service.close()}

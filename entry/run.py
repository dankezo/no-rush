"""Windows x64. python run.py --accept-download [--all]"""
from pathlib import Path
import subprocess as sp,sys,hashlib,os,shutil,zipfile,json,time,platform,datetime
here=Path(__file__).resolve().parent
base=here/'.local'
model='Spark-X2.6-1.7B-Q4_K_M.gguf'
rev='547ea7e236a6021ff027eab8e393f1bc38b6de81'
commit='9f77f678277b483671c6e49aefe53f853eefc379'
digest='7abd9859c10924be3c583945456fa9b25d0569484876105a7b7376f7938fffb7'
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def get(name,url,check):
    p=base/name
    if not p.exists():
        temp=p.with_suffix('.part')
        sp.run(['curl.exe','-fLsS','--retry','3','-o',temp,url],check=True)
        if sha(temp)!=check:raise ValueError(name+' checksum mismatch')
        temp.replace(p)
    elif sha(p)!=check:raise ValueError(name+' checksum mismatch')
    return p
def setup():
    assert sys.platform=='win32' and sys.maxsize>2**32 and sys.version_info[:2]==(3,12)
    print('Spark Q4_K_M: 1,768,720,512 bytes from HF if uncached. Additional software from GitHub, npm and PyPI.',flush=True)
    hf=Path(os.getenv('HF_HUB_CACHE',Path(os.getenv('HF_HOME',Path.home()/'.cache/huggingface'))/'hub'))
    choices=[base/model,here/model,hf/'models--XHToken--Spark-X2.6-1.7B-GGUF'/'snapshots'/rev/model,hf/'models--XHToken--Spark-X2.6-1.7B-GGUF'/'blobs'/digest]
    cache=next((p for p in choices if p.is_file() and p.stat().st_size==1768720512 and sha(p)==digest),None)
    if not cache and '--accept-download' not in sys.argv:sys.exit('Review size above. Add --accept-download to proceed.')
    if shutil.disk_usage(here).free<5*1024**3:sys.exit('Allow at least 5 GiB of free workspace.')
    base.mkdir(exist_ok=True)
    os.chdir(base)
    if cache and cache!=base/model:shutil.copyfile(cache,base/model)
    if not cache:get(model,f'https://huggingface.co/XHToken/Spark-X2.6-1.7B-GGUF/resolve/{rev}/{model}',digest)
    harness=base/'harness'
    archive=get('harness.zip','https://codeload.github.com/XHToken/spark-ace-harness/zip/'+commit,'b0778b3811c407ba44b88d9e8296c10230627da8177dab9a9a8b77d0e069d908')
    with zipfile.ZipFile(archive) as z:
        for n in z.namelist():
            if n.endswith('/'):continue
            p=harness/n.split('/',1)[1]
            assert p.resolve().is_relative_to(harness)
            p.parent.mkdir(parents=True,exist_ok=True)
            p.write_bytes(z.read(n))
    runtime=get('runtime.zip','https://github.com/XHToken/spark-ace-harness/releases/download/runtime-v1/sparkaceharness-runtime-win32-x64.zip','ffee0456cdedf496a567ec07362069dc31032588b11d207207915b26d38159cf')
    with zipfile.ZipFile(runtime) as z:z.extractall(harness/'resources/local-model/runtime/win32-x64')
    sp.run([shutil.which('npx.cmd'),'-y','pnpm@11.25.0','install','--frozen-lockfile'],cwd=harness,check=True)
    py=base/'.venv/Scripts/python.exe'
    if not py.exists():sp.run([sys.executable,'-m','venv','.venv'],check=True)
    sp.run([py,'-m','pip','install','--disable-pip-version-check','-r',here/'requirements.txt'],check=True)
    for name in ('data','src'):shutil.copytree(here/name,base/'entry'/name,dirs_exist_ok=True)
    return py
def run(py,folder,profile):
    path=base/'entry'/folder
    path.mkdir(exist_ok=True)
    start=time.perf_counter()
    with (path/'inference.log').open('w',encoding='utf8') as f:
        with sp.Popen(['node','entry/src/spark.mjs',folder,profile],stdout=sp.PIPE,stderr=sp.STDOUT,encoding='utf8',errors='replace') as proc:
            for line in proc.stdout:
                f.write(line.replace(str(base),'.'));f.flush()
                if line.startswith(('T','V','Spark')):print(line.strip(),flush=True)
        if proc.returncode:sys.exit('Check '+str(path/'inference.log'))
    sp.run([py,'entry/src/evaluate.py',folder],check=True)
    if profile=='policy':sp.run(['node','entry/src/harness-run.mjs',folder],check=True)
    (path/'elapsed.json').write_text(json.dumps(dict(pipeline_s=time.perf_counter()-start)))
    return path
if __name__=='__main__':
    os.environ['PYTHONUTF8']='1'
    if '--drill' in sys.argv:
        py=base/'.venv/Scripts/python.exe'
        if not (py.exists() and (base/'harness/packages/core/src/skills/catalog.js').exists()):
            py=setup()
        else:
            shutil.copytree(here/'src',base/'entry/src',dirs_exist_ok=True)
        dest=here/'runs'/datetime.datetime.now().strftime('%Y%m%d-%H%M%S-recovery')
        sp.run([py,'-B',base/'entry/src/recovery.py',here.parent/'output',dest],check=True)
        print('Drill results',dest)
        sys.exit(0)
    py=setup()
    if '--setup-only' in sys.argv:sys.exit(0)
    dest=here/'runs'/datetime.datetime.now().strftime('%Y%m%d-%H%M%S')
    dest.mkdir(parents=True)
    for profile in (['base','policy','vn'] if '--all' in sys.argv else ['policy']):
        path=run(py,dest.name+'-'+profile,profile)
        if profile=='policy':sp.run([py,'-B',here/'build_desk.py',path],check=True)
        shutil.copytree(path,dest/profile)
    print('Results:',dest)


"""Windows regression: a concurrent trace reader holds an open handle for 250 ms."""
import sys,json,time,tempfile,threading
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent/'src'))
sys.argv=[sys.argv[0],'.']
import classify
def trial(retry):
    with tempfile.TemporaryDirectory() as temp:
        folder=classify.OUT=Path(temp)
        name='classifications.json'
        target=folder/name
        target.write_text('{"rows":31}')
        lock=threading.Event()
        def reader():
            with target.open() as handle:
                lock.set()
                time.sleep(.25)
        th=threading.Thread(target=reader);th.start()
        lock.wait()
        start=time.perf_counter()
        try:
            if retry:classify.save(name,{'rows':32})
            else:
                tmp=target.with_suffix('.tmp')
                tmp.write_text('{"rows":32}')
                tmp.replace(target)
            result='OK'
        except PermissionError as ex:result='WinError '+str(ex.winerror)
        elapsed=time.perf_counter()-start
        th.join()
        return dict(retry=retry,status=result,seconds=elapsed,rows=json.loads(target.read_text())['rows'])
if __name__=='__main__':
    a=trial(False);b=trial(True)
    print(json.dumps([a,b],indent=2))
    assert b['rows']==32 and b['status']=='OK'

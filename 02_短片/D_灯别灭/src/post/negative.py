"""Concurrent, bounded film processing. Follow only the current local take."""
import time,sys,json,os,datetime,shutil,subprocess as sub,math
from statistics import median
from pathlib import Path
src=Path(__file__).resolve().parent
os.chdir(src.parents[1])
neg=Path('work/render/KEEP_4K')
log=neg/'frames.jsonl'
stage=neg.parent/'KEEP_4K_stage'
pause=neg/'PAUSE'
def closed():
    return {int(p.stem) for p in neg.glob('*.exr') if p.stem.isdigit()}
def stats():
    complete=closed()
    recs={r['frame']:r for r in [json.loads(x) for x in log.read_text().splitlines() if x.strip()]}
    hero=lambda i:16<=i<=32 or 132<=i<=145 or 211<=i<=234
    pending=[i for i in range(1,235) if i not in complete and not 175<=i<=210]
    normal=[x['seconds'] for x in recs.values() if x['max_samples']==64]
    high=[x['seconds'] for x in recs.values() if x['max_samples']==88]
    rate=[median(normal or [23.]),median(high or [29.])]
    # Derive the cadence from negative timestamps (includes journal, IO and cooling).
    rows=[(neg/f'{k:04d}.exr').stat().st_mtime for k in recs]
    gaps=[b-a-r['seconds'] for r,a,b in zip(list(recs.values())[1:],rows,rows[1:]) if 0.<=b-a-r['seconds']<=36.]
    wait=median(gaps[-25:]) if len(gaps)>5 else 6.
    remain=sum(wait+rate[int(hero(i))] for i in pending)
    if rows and pending:
        remain-=max(0.,min(65.,time.time()-rows[-1]))
    rate_hrs=round(remain/3600,2)
    now=datetime.datetime.now()
    return dict(finished=len(complete),left=len(pending),graded=len(list(stage.glob('*.tif'))),sequence_to=pending[0]-1 if pending else 234,
                waiting_s=round(wait,1),last=list(recs)[-3:],seconds_per_frame=[round(n,1) for n in rate],eta_hrs=rate_hrs,
                local=now.strftime('%H:%M:%S'),approx_end=(now+datetime.timedelta(seconds=remain)).strftime('%H:%M'),
                logged_seconds=round(sum(v['seconds'] for v in recs.values())),disk_GiB=round(shutil.disk_usage(neg).free/1024**3,2))
def follow():
    last=closed()
    last_change=time.monotonic()
    while True:
        res=sub.run([sys.executable,'-B',str(src/'finish.py'),'--ready'])
        if res.returncode:raise RuntimeError('Film processing interrupted')
        status=stats()
        print(json.dumps(status),flush=True)
        if status['finished']==198 and status['graded']==240:return
        if pause.exists():print('PAUSED',flush=True);return
        last=closed()
        while True:
            if pause.exists():return
            if time.monotonic()-last_change>900:raise RuntimeError('No completed EXRs for 15 minutes.')
            time.sleep(10)
            now=closed()
            if now!=last or len(now)==198:
                last_change=time.monotonic()
                break
if __name__=='__main__':
    if '--follow' in sys.argv:follow()
    else:print(json.dumps(stats()))


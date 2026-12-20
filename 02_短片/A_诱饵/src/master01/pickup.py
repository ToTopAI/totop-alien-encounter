"""Replace a bounded range of completed negatives and preserve the previous take."""
from pathlib import Path
import json,os,shutil,hashlib,OpenEXR,argparse
root=Path(__file__).resolve().parents[2];os.chdir(root)
def sha(p):
    with p.open('rb') as fp:return hashlib.file_digest(fp,'sha256').hexdigest()
def verify(p,n):
    with OpenEXR.File(str(p),header_only=True) as fr:
        hdr=fr.header()
        assert int(hdr['Frame'])==n
        start,end=hdr['dataWindow']
        assert list(start)==[0,0] and list(end)==[2159,3839]
    with OpenEXR.File(str(p)) as f:
        import numpy as np
        assert np.isfinite(f.channels()['RGB'].pixels).all()
def replace(name,seq):
    assert name.isidentifier() and name.startswith('pickup')
    here=Path('work/render')
    dest=here/'FETCH_4K'
    picked=here/name
    archive=here/('pre_'+name)
    if archive.exists():raise FileExistsError(archive)
    record='frames.jsonl'
    def table(folder):return {r['frame']:r for r in (json.loads(z) for z in (folder/record).read_text().splitlines())}
    orig=table(dest);alt=table(picked)
    assert sorted(orig)==list(range(1,235)) and sorted(alt)==seq
    audit={}
    for n in seq:
        assert all(orig[n][k]==alt[n][k] for k in ('width','height','max_samples','min_samples','noise'))
        p=Path(f'{n:04d}.exr')
        verify(picked/p,n)
        audit[n]={'before':sha(dest/p),'replacement':sha(picked/p)}
    archive.mkdir()
    shutil.copy2(dest/record,archive/record)
    replace_rows=orig.copy()
    for n in seq:
        p=Path(f'{n:04d}.exr')
        shutil.copy2(dest/p,archive/p)
        assert sha(archive/p)==audit[n]['before']
        replace_rows[n]=dict(alt[n],take=name)
    for n in seq:
        p=Path(f'{n:04d}.exr')
        tmp=dest/(p.name+'.pickup')
        shutil.copy2(picked/p,tmp)
        assert sha(tmp)==audit[n]['replacement']
        tmp.replace(dest/p)
    tmp=dest/'new.jsonl'
    tmp.write_text(''.join(json.dumps(r)+'\n' for r in replace_rows.values()),encoding='utf8')
    tmp.replace(dest/record)
    (Path('review/master01')/(name+'.json')).write_text(json.dumps(audit,indent=2))
    print('INSERTED',name,seq,flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('take');p.add_argument('first',type=int);p.add_argument('last',type=int)
    a=p.parse_args();replace(a.take,list(range(a.first,a.last+1)))


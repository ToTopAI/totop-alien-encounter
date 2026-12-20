"""Promote three verified files and export two uncaptioned stills. All operations are local."""
from pathlib import Path
import json,shutil,os,subprocess as sub
from conform import sha,dump,ROOT,DEST,NEG,OUT,SPECS,REF,REV,AUDIO,verify_basic
from finish import source_sig,current
master=Path('master')
def read(p):return json.loads(p.read_text(encoding='utf8'))
def keep(p,s,digest):
    if p.is_file():
        if sha(p)!=digest:raise FileExistsError(f'Existing version differs, preserved {p}')
        return
    temp=p.with_suffix(p.suffix+'.verified_copy')
    shutil.copy2(s,temp)
    assert digest==sha(temp)
    temp.rename(p)
def export_hero(n,fn):
    src=DEST/f'{n:04d}.tif'
    dest=master/'封面'/fn
    dest.parent.mkdir(parents=True,exist_ok=True)
    candidate=REF/fn
    cmd=['ffmpeg','-hide_banner','-loglevel','error','-y','-nostdin','-i',str(src),'-frames:v','1',
         '-vf','scale=in_range=full:out_range=full:out_color_matrix=bt601:flags=accurate_rnd+full_chroma_int,format=yuvj444p',
         '-q:v','1','-update','1',str(candidate)]
    sub.run(cmd,check=True)
    assert candidate.stat().st_size>115000
    keep(dest,candidate,sha(candidate))
    return dest
def run():
    master.mkdir(exist_ok=True)
    result=[];pre=read(REF/'conform.json')
    assert pre['grade']==REV and pre['stereo']==sha(AUDIO)
    assert all(current(i,source_sig(i)) for i in range(1,241))
    for k,d in SPECS.items():
        folder=REF/k
        validation=read(folder/'validation.json')
        summary=read(folder/'delivery.json')
        stats=read(folder/'fidelity.json')
        encoding=read(folder/'encoding.json')
        candidate=OUT/d['file']
        assert encoding['conform']==sha(REF/'conform.json')
        label=sha(candidate)
        assert validation['sha256']==encoding['sha256']==summary['sha256']==stats['sha256']==label
        assert validation['passed'] and validation['checks']['full_decode'] and summary['passed']
        assert stats['frames']==240 and stats['active']==198
        assert stats['ssim_y']>.968 and stats['psnr_y']>37
        assert summary['picture']['black']==list(range(175,211))+list(range(235,241))
        p=master/candidate.name
        if p.is_file() and sha(p)!=label:raise FileExistsError(f'Existing version preserved {p}')
        result.append(dict(role=k,path=p.as_posix(),bytes=candidate.stat().st_size,sha256=label,
                           lufs=summary['loudness']['integrated'],true_peak=summary['loudness']['peak'],
                           ssim_y=stats['ssim_y'],psnr_y=stats['psnr_y']))
    checks=[]
    for item in result:
        dest=Path(item['path'])
        keep(dest,OUT/dest.name,item['sha256'])
        assert item['sha256']==sha(dest)
        verify_basic(dest,SPECS[item['role']])
        checks.append(f"{item['sha256']}  {dest.name}")
    stills=[]
    for n,name in [(23,'KEEP_IT_ON_Cargo_07.jpg'),(137,'KEEP_IT_ON_Doorway.jpg')]:
        dest=export_hero(n,name)
        stills.append(dict(source_frame=n,path=dest.as_posix(),sha256=sha(dest)))
        checks.append(f"{stills[-1]['sha256']}  {dest.relative_to(master).as_posix()}")
    (master/'SHA256.txt').write_text('\n'.join(checks)+'\n',encoding='utf8')
    data=dict(english_title="KEEP IT ON",fps=24,duration_s=10,frames=240,active=198,
              source_scene_sha256=sha('project/KEEP_IT_ON_Release.blend'),negative_summary=sha(NEG/'frames.jsonl'),films=result,stills=stills)
    dump(REF/'master.json',data)
    print(json.dumps(result,indent=2))
if __name__=='__main__':run()


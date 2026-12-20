"""Compare the encoded pictures in native YUV against the same 16-bit film-out."""
from pathlib import Path
from conform import sub,DEST,REF,SPECS,OUT,scale,sha,dump
from quality import TEST,PROOF,dark
import os,sys,tempfile,math,argparse,statistics
def read_stats(path,col):
    vals=[]
    with open(path) as fp:
        for ln in fp:
            d=dict(s.split(':',1) for s in ln.split() if ':' in s)
            assert int(d['n'])==len(vals)+1
            vals.append(float(d[col]))
    return vals
def measure(k,proof,stage):
    output=TEST if proof else OUT
    a=SPECS[k];v=output/a['file']
    dest=(TEST if proof else REF)/k
    seq=PROOF if proof else list(range(1,241))
    graph=(f"[0:v]settb=1/24,setpts=PTS-STARTPTS,split=2[xp][xs];"
           f"[1:v]{scale(a)},settb=1/24,setpts=PTS-STARTPTS,split=2[rp][rs];"
           f"[xp][rp]psnr=stats_file={(dest/'psnr.txt').as_posix()}[ps];"
           f"[xs][rs]ssim=stats_file={(dest/'ssim.txt').as_posix()}[ss]")
    cmd=['ffmpeg','-nostdin','-hide_banner','-xerror','-nostats','-threads:v','5','-i',str(v),
         '-threads:v','2','-framerate','24','-start_number','1','-i',str(stage/'%04d.tif'),
         '-filter_complex_threads','5','-filter_complex',graph,'-map','[ps]','-map','[ss]','-an','-f','null','-']
    with (dest/'fidelity.log').open('wb') as f:sub.run(cmd,stdout=f,stderr=sub.STDOUT,check=True)
    y=read_stats(dest/'ssim.txt','Y')
    err=read_stats(dest/'psnr.txt','mse_y')
    assert len(y)==len(err)==len(seq),(len(y),len(err))
    active=[i for i,n in enumerate(seq) if not dark(n)]
    mse=statistics.mean(err[i] for i in active)
    psnr=10*math.log10(float((1023 if k=='mezzanine' else 255)**2)/max(1.e-10,mse))
    result=dict(file=v.name,sha256=sha(v),frames=len(seq),active=len(active),ssim_y=round(statistics.mean(y[i] for i in active),6),
                min_ssim_y=min(y[i] for i in active),lowest_ssim_frame=seq[min(active,key=lambda i:y[i])],
                psnr_y=round(psnr,3),worst_error_frame=seq[max(active,key=lambda i:err[i])])
    print(k,result,flush=True)
    dump(dest/'fidelity.json',result)
    assert result['min_ssim_y']>.89 and result['ssim_y']>.968 and psnr>37,('Review compression',result)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--proof',action='store_true')
    p.add_argument('--only',nargs='+',choices=list(SPECS))
    o=p.parse_args()
    if o.proof:
        with tempfile.TemporaryDirectory(dir=TEST,prefix='rate_') as temp:
            d=Path(temp)
            for i,n in enumerate(PROOF,1):os.link(DEST/f'{n:04d}.tif',d/f'{i:04d}.tif')
            for k in o.only or SPECS:measure(k,True,d)
    else:
        for k in o.only or SPECS:measure(k,False,DEST)


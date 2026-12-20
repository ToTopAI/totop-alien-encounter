"""Checks for all three deliverables. Decode the actual encoded video and stereo."""
import os,sys,json,subprocess as sub,math,hashlib,argparse
from pathlib import Path
import numpy as np,cv2 as cv,av,soundfile as sf
from fractions import Fraction
from conform import ROOT,DEST,REF,SPECS,OUT,AUDIO,sha,probe,dump,verify_basic,scale
from finish import rgb,dark
cv.setNumThreads(3)
TEST=Path('work/temp/codec_proof')
SELECTION=[1,8,13,19,24,28,31,36,46,57,64,71,85,96,105,117,124,131,135,138,141,144,151,161,166,170,174,175,198,210,211,214,219,228,234,235]
PROOF=[23,106,137,211,218,235]
def small_read(p):
    return cv.imdecode(np.fromfile(p,np.uint8),cv.IMREAD_COLOR)
def savejpg(p,im,q=95):
    p.parent.mkdir(parents=True,exist_ok=True)
    cv.imencode('.jpg',im,[cv.IMWRITE_JPEG_QUALITY,q,cv.IMWRITE_JPEG_SAMPLING_FACTOR,cv.IMWRITE_JPEG_SAMPLING_FACTOR_444])[1].tofile(p)
def sheet(path,seq,imgs,w=144,cols=6):
    h=round(w*16/9)
    pad=2
    top=19
    board=np.full((math.ceil(len(seq)/cols)*(h+top+pad),cols*(w+pad),3),12,np.uint8)
    for i,n in enumerate(seq):
        y=(h+top+pad)*(i//cols);x=(w+pad)*(i%cols)
        frame=imgs[n] if isinstance(imgs,dict) else small_read(imgs/f'frame_{n:04d}.jpg')
        board[y+top:y+top+h,x:x+w]=cv.resize(frame,(w,h),interpolation=cv.INTER_AREA)
        cv.putText(board,f'{n:03}  {(n-1)/24:.2f}s',(x+3,y+13),cv.FONT_HERSHEY_SIMPLEX,.35,(198,190,171),1,cv.LINE_AA)
    savejpg(path,board,96)
def detect(v,tag,expected,bag,illustrate=False):
    ss=SPECS[tag]
    deep=ss['codec']=='prores'
    wt=4 if deep else 1
    typ=np.uint16 if deep else np.uint8
    sw=2 if deep else 1
    uid=set();black=[];frames=[];prev=None;amps=[]
    imgs={}
    pts=[]
    with av.open(str(v)) as cont:
        stream=cont.streams.video[0]
        stream.codec_context.thread_count=5
        assert stream.codec_context.profile==('HQ' if deep else 'High')
        assert Fraction(stream.average_rate)==24
        for i,fr in enumerate(cont.decode(video=0)):
            n=expected[i]
            assert Fraction(fr.pts*fr.time_base)==Fraction(i,24),('time',n,fr.pts,fr.time_base)
            assert fr.format.name==ss['pixel'] and fr.width==ss['width'] and fr.height==ss['height']
            plane=fr.planes[0]
            y=np.ndarray((fr.height,fr.width),typ,buffer=plane,strides=(plane.line_size,sw))
            mini=cv.resize(y,(270,480),interpolation=cv.INTER_AREA).astype(np.float32)
            mini=(mini/(wt*1.)-16.)*(255./219.)
            lum=round(float(mini.mean()),3)
            change=round(float(cv.absdiff(mini,prev).mean()),3) if prev is not None else None
            prev=mini
            high=int(y.max())
            # At the cut MPEG or ProRes rounding allows a few code values of dither.
            if lum<.4 and high<=(16+4)*wt:black.append(n)
            if not dark(n):
                code=hashlib.sha256(y.tobytes()).hexdigest()
                if code in uid:raise AssertionError(('repeated image',n))
                uid.add(code)
            pts.append(float(fr.pts*fr.time_base))
            frames.append(dict(frame=n,seconds=pts[-1],luma_255=lum,change_255=change,brightest_code=high))
            if illustrate:
                # Explicit BT.709 interpretation. No OpenCV implicit SD Y'CbCr matrix.
                sm=fr.reformat(width=360,height=640,format='bgr24',src_colorspace=1,interpolation='LANCZOS')
                pix=sm.to_ndarray()
                imgs[n]=pix
                if len(expected)>6:savejpg(bag/'stills'/f'{n:04d}.jpg',pix,94)
    assert len(frames)==len(expected) and black==[n for n in expected if dark(n)],black
    assert len(uid)==len([n for n in expected if not dark(n)])
    if illustrate:
        if len(expected)<=6:sheet(bag/'proofs.jpg',expected,imgs,189,3)
        else:
            sheet(bag/'story.jpg',SELECTION,imgs)
            sheet(bag/'tail.jpg',list(range(12,36)),imgs,180,6)
            sheet(bag/'investigate.jpg',list(range(76,124,2)),imgs,180,6)
            sheet(bag/'fault.jpg',list(range(145,181)),imgs,144,6)
            sheet(bag/'reveal.jpg',list(range(201,237)),imgs,144,6)
            sheet(bag/'talons.jpg',list(range(119,155)),imgs,144,6)
            sheet(bag/'cut.jpg',[230,231,232,233,234,235,236,240],imgs,183,4)
    dump(bag/'decoded.json',frames)
    active=[r for r in frames if not dark(r['frame'])]
    lag=sorted(active[1:],key=lambda r:r['change_255'])
    return dict(frames=len(frames),distinct_visible=len(uid),black=black,first_pts=pts[0],last_pts=round(pts[-1],6),
                minimum_average_luma=min(r['luma_255'] for r in active),largest_motion=lag[-1],smallest_motion=lag[0])
def sound(v,num):
    args=['ffmpeg','-loglevel','error','-nostdin','-i',str(v),'-map','0:a:0','-f','f32le','-acodec','pcm_f32le','-']
    raw=sub.run(args,check=True,capture_output=True).stdout
    audio=np.frombuffer(raw,'<f4').reshape((-1,2)).astype(float)
    src,sr=sf.read(AUDIO)
    n=num*2000
    assert n<=len(audio)<=n+1023,('duration',len(audio),n)
    audio=audio[:n];src=src[:n]
    corr=[float(np.corrcoef(src[:,i],audio[:,i])[0,1]) for i in range(2)]
    diff=audio-src
    snr=[round(float(-10.*np.log10(max(1e-13,np.sum(diff[:,i]**2)/np.sum(src[:,i]**2)))),2) for i in range(2)]
    assert min(corr)>.986
    tail=None
    if n==480000:
        tail=round(20.*math.log10(max(1.e-9,np.abs(audio[469024:]).max())),3)
        assert tail< -65,('audio after cut',tail)
    return dict(played_samples=n,correlation=corr,snr_db=snr,postcut_peak_db=tail)
def validation(v,tag,bag,workbench):
    a=SPECS[tag]
    cmd=[sys.executable,'-B',str(workbench),'validate',str(v),'--report',str(bag/'validation.json'),
         '--width',str(a['width']),'--height',str(a['height']),'--codec',a['codec'],'--pixel-format',a['pixel'],
         '--duration','10','--duration-tolerance','.002','--fps','24','--audio-rate','48000',
         '--subtitle-streams','0','--audio-streams','1','--lufs','-16','--true-peak','-1']
    with (bag/'validate.log').open('wb') as fp:
        sub.run(cmd,stdout=fp,stderr=sub.STDOUT,check=True)
    data=json.loads((bag/'validation.json').read_text())
    assert data['passed'] and data['checks']['full_decode']
    lu=data['loudness']
    assert float(lu['input_tp'])<=-1. and abs(float(lu['input_i'])+16)<.5
    return dict(integrated=float(lu['input_i']),peak=float(lu['input_tp']),range=float(lu['input_lra']))
def check(tag,test=False,workbench=None):
    src=TEST if test else OUT
    spec=SPECS[tag];v=src/spec['file']
    bag=(TEST if test else REF)/tag
    bag.mkdir(parents=True,exist_ok=True)
    label=sha(v)
    assert json.loads((bag/'encoding.json').read_text())['sha256']==label
    seq=PROOF if test else list(range(1,241))
    data=verify_basic(v,spec,len(seq))
    info=dict(file=v.name,bytes=v.stat().st_size,sha256=label)
    if not test:info['loudness']=validation(v,tag,bag,workbench)
    info['picture']=detect(v,tag,seq,bag,illustrate=tag in ('phone','preview') or test)
    info['stereo']=sound(v,len(seq))
    info['passed']=True
    dump(bag/'delivery.json',info)
    print('PASSED',tag,json.dumps(info['stereo']),info.get('loudness',''),flush=True)
    return info
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--workbench',type=Path)
    ap.add_argument('--proof',action='store_true')
    ap.add_argument('--only',nargs='+',choices=list(SPECS))
    o=ap.parse_args()
    if not o.proof and not o.workbench:ap.error('Provide the path to video_workbench.py')
    for k in o.only or SPECS:check(k,o.proof,o.workbench)


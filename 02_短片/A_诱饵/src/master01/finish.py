"""Linear optical effects, AgX show look and 16-bit film-out for FETCH.
Numbering starts at 1 and transfer out is full-range, display-referred RGB.
Examples: python -B src/master01/finish.py --proof 80 106 220
          python -B src/master01/finish.py --ready
          python -B src/master01/finish.py --complete
"""
import argparse,json,hashlib,time,os,shutil
from pathlib import Path
from view import ROOT,rgb,develop,cv,np
W,H=2160,3840
NEG=Path("work/render/FETCH_4K")
DEST=NEG.parent/'stage'
REF=Path('review/master01')
TRK=Path('edit/master01/track.json')
track=json.loads(TRK.read_text(encoding='utf8'))
REV=hashlib.sha256(Path(__file__).read_bytes()+Path(__file__).with_name("view.py").read_bytes()+TRK.read_bytes()).hexdigest()
def smooth(f,a,b):
    t=float(np.clip((f-a)/(b-a),0,1))
    return t*t*(3.-2.*t)
def blur(x,s):
    return cv.GaussianBlur(x,(0,0),sigmaX=s,borderType=cv.BORDER_REFLECT_101)
def shrink(x,n):
    return cv.resize(x,(W//n,H//n),interpolation=cv.INTER_AREA)
def add_scatter(x):
    # Scatter only from specular and practical sources. Preserve source chroma.
    lite=shrink(x,4)
    y=cv.transform(lite,np.array([[.251,.635,.114]],dtype='float32'))
    # Shoulder the contribution of the brightest fluorescents.
    w=np.clip((y-.39)/.87,0,1)
    w=w*w*(3.-2.*w)/(1.+.113*y)
    lite*=w[...,None]
    med=blur(lite,4.1)
    far=blur(shrink(lite,12),6.2)
    for plate,factor in ((blur(lite,1.3),.0182),(med,.0087),(far,.00408)):
        plate*=factor
        for c in range(3):
            x[...,c]+=cv.resize(plate[...,c],(W,H),interpolation=cv.INTER_LINEAR)
    return x
def tracer(x,f):
    # The lamp normal is sampled on the packed case, not inferred from the screen path.
    # Bounce on the orange rim survives on the reverse; keep the hot core on the front.
    if f not in range(90,98) and f not in range(143,155):return
    brightness=np.interp(f,[89,91,94,96,98,142,145,148,151,153,154,155],[0,.53,.89,.86,0,0,.98,1.,.86,.6,.18,0])
    u=track[str(f)]
    dot=u['incidence']
    front=smooth(dot,-.19,.65)
    power=np.clip(float(u['energy'])/.053,0,1)
    center=np.array(u['center']);lamp=np.array(u['lamp'])
    z=max(.63,center[2])
    weight=.06+.85*front
    cx,cy=(lamp*weight+center*(1.-weight))[:2]*(W,H)
    # The case is only a handful of pixels on a phone as it comes out of the mist.
    ring=(H*.00335/z+3.1)
    a,b=max(0,int(cx-17*ring)),min(W,int(cx+17*ring+1))
    c,d=max(0,int(cy-17*ring)),min(H,int(cy+17*ring+1))
    if a>=b or c>=d:return
    yy,xx=np.ogrid[c:d,a:b]
    r2=(((xx-cx)**2+(yy-cy)**2)/(ring*ring)).astype('float32')
    core=np.exp(-r2*.58)
    glint=.64*np.exp(-r2*.11)+.25*np.exp(-r2*.011)
    disc=x[c:d,a:b]
    scale=brightness*(.33+.34*front+.35*power)
    disc+=scale*(core[...,None]*np.array([1.34,.56,.154],np.float32)+glint[...,None]*np.array([.9,.146,.022],np.float32))
    np.minimum(disc,1.24,out=disc)
class Lens:
    def __init__(self):
        x=np.linspace(-1.,1.,W,dtype=np.float32)[None,:]
        y=np.linspace(-1.,1.,H,dtype=np.float32)[:,None]
        rr=(x*x*.57+y*y)*.5
        self.vig=np.clip(1.046-.225*rr-.357*rr**2,.584,1.)
        self.dx=(x*(1.+rr*.00176)+1.)*((W-1)*.5)
        self.dy=(y*(1.+rr*.00113)+1.)*((H-1)*.5)
    def expose(self,f,src):
        e=develop(add_scatter(src))
        tracer(e,f)
        # Recover the slight, continuous tilt-up matte used in the editorial cut.
        margin=.055*smooth(f,204,214)
        if margin:
            scale=1./(1.-margin)
            tx=np.array([[scale,0.,-.5*(W-1)*(scale-1.)],[0.,scale,-(H-1)*(scale-1.)]],dtype=np.float64)
            e=cv.warpAffine(e,tx,(W,H),flags=cv.INTER_CUBIC,borderMode=cv.BORDER_REFLECT_101)
        e[...,2]=cv.remap(e[...,2],self.dx,self.dy,cv.INTER_LINEAR,borderMode=cv.BORDER_REFLECT_101)
        # A modest local contrast pass on midtones, without etching sharp emissive lines.
        y=cv.transform(e,np.array([[.223,.674,.103]],dtype=np.float32))
        edge=np.clip(y-blur(y,1.53),-.089,.089)*.224
        edge+=np.clip(y-blur(y,4.28),-.107,.107)*.138
        edge*=np.clip(.23+3.5*y,.08,1.)
        close=smooth(f,207,217)
        sat=1.182-.151*close
        e*=sat
        e+=(y*(1.-sat)+edge)[...,None]
        r,g,b=e[...,0],e[...,1],e[...,2]
        g*=1.043
        orange=np.clip((r-.194)*5.21,0.,1.)*np.clip((r-b-.04)*6.,0.,1.)*np.clip((r-g-.033)*5.,0.,1.)
        r+=orange*((.9-r)*.268)
        g+=orange*.079
        del orange,edge,r,g,b
        e-=.198
        e*=1.077
        e+=.196
        e*=1.019-close*.012
        e*=self.vig[...,None]
        np.maximum(e,0.,out=e)
        for k in range(3):
            chan=e[...,k]
            mask=chan>.804
            chan[mask]=.804+.196*np.tanh((chan[mask]-.804)/.196)
        e*=.989
        e+=.007
        # Density-dependent mono grain, with a weak correlated component for 2:1 downsizing.
        noise=np.random.default_rng(7100+f).standard_normal((H,W),dtype=np.float32)
        noise=.79*noise+.99*blur(noise,.835)
        noise*=np.clip(y*.014+.00235,.0022,.0072)
        e+=noise[...,None]
        e*=65535.
        e+=.5
        return np.clip(e,0.,65535.,out=e).astype(np.uint16)

def read_negative(i):
    import OpenEXR
    p=NEG/f'{i:04d}.exr'
    with OpenEXR.File(str(p),header_only=True) as hdr:
        assert int(hdr.header()['Frame'])==i,('frame mismatch',i)
    raw=rgb(p)
    if raw.shape!=(H,W,3) or not np.isfinite(raw).all():raise ValueError(f'bad negative {i}')
    return raw

def write_graded(i,e,sig):
    assert e.dtype==np.uint16
    p=DEST/f'{i:04d}.tif'
    if shutil.disk_usage(str(DEST)).free<10_000_000_000:raise IOError('Low space')
    ok,b=cv.imencode('.tif',cv.cvtColor(e,cv.COLOR_RGB2BGR),[cv.IMWRITE_TIFF_COMPRESSION,1,cv.IMWRITE_TIFF_ROWSPERSTRIP,128])
    if not ok:raise IOError('TIFF failure')
    tmp=p.with_suffix('.tmp')
    b.tofile(tmp)
    tmp.replace(p)
    meta=dict(frame=i,revision=REV,negative=sig,sha256=hashlib.sha256(b).hexdigest(),bytes=p.stat().st_size)
    (DEST/f'{i:04d}.json').write_text(json.dumps(meta,indent=2))
def display_proof(i,e,width=720):
    pix=cv.resize(e,(width,width*16//9),interpolation=cv.INTER_AREA)
    s8=cv.convertScaleAbs(pix,alpha=1./257.)
    cv.imencode('.jpg',cv.cvtColor(s8,cv.COLOR_RGB2BGR),[cv.IMWRITE_JPEG_QUALITY,96,cv.IMWRITE_JPEG_SAMPLING_FACTOR,cv.IMWRITE_JPEG_SAMPLING_FACTOR_444])[1].tofile(REF/f'frame_{i:04d}.jpg')
def source_sig(i):
    if i>234:return 'black'
    p=NEG/f'{i:04d}.exr'
    return str(p.stat().st_size)+':'+str(p.stat().st_mtime_ns)
def current(i,sig):
    p=DEST/f'{i:04d}.tif'
    side=p.with_suffix('.json')
    if not side.exists() or not p.is_file():return False
    a=json.loads(side.read_text())
    return a['revision']==REV and a['negative']==sig and a['bytes']==p.stat().st_size and a['frame']==i
def run(seq,proof=False,width=720,ready=False):
    lens=None
    made=0
    for f in seq:
        if not 1<=f<=240:raise ValueError('out of range')
        if ready and f<=234 and not (NEG/f'{f:04d}.exr').is_file():continue
        sig=source_sig(f)
        if not proof and current(f,sig):continue
        if lens is None:lens=Lens()
        t=time.perf_counter()
        if f>234:pic=np.zeros((H,W,3),dtype=np.uint16)
        else:pic=lens.expose(f,read_negative(f))
        if sig!=source_sig(f):raise IOError('Negative changed during read')
        if not proof:write_graded(f,pic,sig)
        if proof:display_proof(f,pic,width)
        else:
            display_proof(f,pic,360)
        print(f'{"PROOF" if proof else "GRADED"} {f:04d} {time.perf_counter()-t:.2f}s',flush=True)
        del pic
        made+=1
    return made
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    g=ap.add_mutually_exclusive_group(required=True)
    g.add_argument('--ready',action='store_true',help='develop the finished EXRs')
    g.add_argument('--complete',action='store_true',help='require all frames')
    g.add_argument('--proof',nargs='+',type=int)
    ap.add_argument('--width',type=int,default=720)
    opt=ap.parse_args()
    DEST.mkdir(exist_ok=True);REF.mkdir(exist_ok=True,parents=True)
    if opt.complete:
        for i in range(1,235):source_sig(i)
    total=run(opt.proof or range(1,241),proof=bool(opt.proof),width=opt.width,ready=opt.ready)
    print('UPDATED',total,REV[:9],flush=True)


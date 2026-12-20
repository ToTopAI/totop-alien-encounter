"""Editorial film-out for the 24 fps preview. No scaling or synthetic inbetweens."""
import numpy as np,cv2 as c,subprocess,sys,os,json
from pathlib import Path
os.chdir(Path(__file__).resolve().parent.parent)
c.setNumThreads(4)
short_lower='--short-lower' in sys.argv
if short_lower:sys.argv.remove('--short-lower')
version='v02B' if short_lower else 'v02'
tag='anim01'
render=Path('work/preview')/tag
new=Path('work/preview/anim02')
short=Path('work/preview/anim02B')
change_A=set(range(82,144)) | set(range(192,235))
change_B=set(range(96,125)) | set(range(204,235))
track=json.loads(Path('edit/light.json').read_text())
def emission(im,f):
    # Lens bloom from a locator on the animated circular safety lamp.
    if str(f) not in track:return im
    power=np.interp(f,[89,91,94,98,101,102,142,144,146,150,153,154,155,156],[0,.46,.82,.79,.42,0,0,.7,1.,.82,.79,.18,0,0])
    if power<.01:return im
    p,q,e,u=track[str(f)]
    # back-face spill gets closer to the silhouette when the beacon rotates
    x0,y0=(.56*p[0]+.44*q[0])*W,(.56*p[1]+.44*q[1])*H
    r=H*.0036/max(.7,p[2])+.92
    yy,xx=np.ogrid[:H,:W]
    r2=(((xx-x0)**2+(yy-y0)**2)/(r*r)).astype('float32')
    core=np.exp(-r2*.55)
    glow=.62*np.exp(-r2*.107)+.226*np.exp(-r2*.0088)
    im+=power*(core[:,:,None]*np.array([.24,.59,1.42],np.float32)+glow[:,:,None]*np.array([.017,.13,1.11],np.float32))
    return np.clip(im,0.,1.)
img=c.imdecode(np.fromfile(render/'0001.png',np.uint8),1)
H,W=img.shape[:2]
x,y=np.meshgrid(np.linspace(-1,1,W,dtype='float32'),np.linspace(-1,1,H,dtype='float32'))
falloff=np.sqrt(.74*x*x+.97*y*y)
rad=(x*x*.57+y*y)*.5
vignette=np.clip(1.046-.225*rad-.357*rad**2,.584,1.)[:,:,None]
def read(f):
    folder=short if short_lower and f in change_B else (new if f in change_A else render)
    path=folder/('%04d.png'%f)
    if not path.exists():raise FileNotFoundError(f'Missing preview frame {path}, refusing to mix versions')
    b=c.imdecode(np.fromfile(path,np.uint8),c.IMREAD_COLOR)
    assert b is not None and b.shape==img.shape
    return b.astype('float32')/255.
def blur(im,sigma):return c.GaussianBlur(im,(0,0),sigma)
def resize(im,w,h):return c.resize(im,(int(w),int(h)),interpolation=c.INTER_LINEAR)
def grade(f):
    if f>234:return np.zeros_like(img)
    src=emission(read(f),f)
    if f>204:
        # Preserve vertical overscan as the POV rocks back.
        q=float(np.clip((f-204)/10,0,1))
        margin=round(H*.055*q*q*(3-2*q))
        if margin:
            half=round(margin*W/H/2)
            src=c.resize(src[margin:,half:W-half],(W,H),interpolation=c.INTER_CUBIC)
    # chromatic fringe, subpixel only
    src[:,:,0]=c.remap(src[:,:,0],(x*(1+rad*.00291)+1)*((W-1)*.5),(y*(1+rad*.00203)+1)*((H-1)*.5),c.INTER_LINEAR,borderMode=c.BORDER_REFLECT)
    # Scattered light. Retain emissive color and isolated rivets.
    emit=np.maximum(src-.486,0)**1.66
    soft=resize(emit,W//3,H//3)
    wide=resize(blur(resize(soft,W//8,H//8),W*.0061),W,H)
    halo=blur(emit,2.1)*.334+resize(blur(soft,4.1),W,H)*.367+wide*.63
    halo[:,:,2]+=.178*resize(blur(soft[:,:,2],7),W,H)
    edge=src-blur(src,1.21)
    x1=src+.246*edge
    val=(.103*x1[:,:,0]+.674*x1[:,:,1]+.223*x1[:,:,2])[:,:,None]
    hero=float(np.clip((f-207)/10,0,1))
    sat=1.182-.151*hero
    x1=val+(x1-val)*sat
    # Cool metal, warm optics. Lift the alarm surface independently of the surrounding black leather.
    x1[:,:,1]=x1[:,:,1]*1.043
    r=x1[:,:,2];g=x1[:,:,1];b=x1[:,:,0]
    orange=np.clip((r-.194)*5.21,0.,1.)*np.clip((r-b-.04)*6.,0.,1.)*np.clip((r-g-.033)*5.,0.,1.)
    r+=orange*((.9-r)*.268);g+=orange*.079
    x1=np.clip((x1-.198)*1.077+.196,0.,1.)
    x1=x1*(1.019-hero*.012)+halo
    x1=x1*vignette
    # one-stop roll-off, shoulder and camera grain
    x1=np.maximum(x1,0.)
    x1=np.minimum(x1,.804+.196*np.tanh((x1-.804)/.196))
    x1=x1*.989+.007
    n=np.random.default_rng(7100+f).standard_normal((H,W),dtype=np.float32)
    x1+=n[:,:,None]*np.clip(val*.019+.0033,.003,.0095)
    return np.clip(x1*255+.49,0.,255.).astype('uint8')
if __name__=='__main__':
    if len(sys.argv)>1:
        for k in sys.argv[1:]:
            c.imencode('.png',grade(int(k)))[1].tofile(f'review/{version}_{int(k):03d}.png')
    else:
        for f in range(1,235):
            base=short if short_lower and f in change_B else (new if f in change_A else render)
            if not (base/f'{f:04d}.png').exists():raise FileNotFoundError(str(base/f'{f:04d}.png'))
        cmd=['ffmpeg','-hide_banner','-loglevel','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-framerate','24','-i','-','-i','edit/FETCH_mix.wav','-map','0:v:0','-map','1:a:0','-vf','scale=out_color_matrix=bt709:in_range=pc:out_range=tv,format=yuv420p','-af','volume=-0.93dB','-c:v','libx264','-threads','6','-preset','fast','-crf','15','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-ar','48000','-b:a','256k','-movflags','+faststart',f'edit/candidate_{version}.mp4']
        Path(f'edit/encode_{version}.json').write_text(json.dumps(cmd,indent=2))
        p=subprocess.Popen(cmd,stdin=subprocess.PIPE)
        for k in range(1,241):
            p.stdin.write(grade(k).tobytes())
        p.stdin.close()
        assert p.wait()==0


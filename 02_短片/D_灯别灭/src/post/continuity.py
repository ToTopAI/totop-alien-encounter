"""Measure temporal continuity on developed frames. Restrict flow residuals to salient, trackable areas."""
import numpy as np,cv2 as cv,json,sys
from pathlib import Path
from finish import REF,dark
cv.setNumThreads(3)
def load(f):
    im=cv.imdecode(np.fromfile(f,dtype=np.uint8),cv.IMREAD_GRAYSCALE)
    return cv.GaussianBlur(im,(3,3),.63)
def measure(a,b):
    YY,XX=np.mgrid[0:a.shape[0],0:a.shape[1]].astype(np.float32)
    F=cv.calcOpticalFlowFarneback(b,a,None,.5,4,17,4,5,1.25,0)
    x=XX+F[:,:,0];y=YY+F[:,:,1]
    res=cv.remap(a,x,y,cv.INTER_LINEAR,borderMode=cv.BORDER_REFLECT_101)
    delta=cv.absdiff(a,b)
    mask=(b>14)|(res>14)
    good=mask&(x>=1)&(x<b.shape[1]-1)&(y>=1)&(y<b.shape[0]-1)
    t=lambda x:float(np.round(x,3))
    r=cv.absdiff(res,b)[good]
    return dict(mean_change=t(delta.mean()),motion_p95=t(np.percentile(np.linalg.norm(F[good],axis=1),95)) if r.size else None,
                flow_residual=t(r.mean()) if r.size else None,flow_peak=t(np.percentile(r,98.5)) if r.size else None,
                lightstep=t(b.mean()-a.mean()))
def segment(start,end):
    seq=[];prev=None
    for f in range(start,end+1):
        p=REF/f'frame_{f:04d}.jpg'
        if not p.exists():break
        a=load(p)
        row={'frame':f,'luma':round(float(a.mean()),4),'max':int(a.max())}
        if prev is not None:
            data=measure(prev,a);assert data['mean_change']>0.02,f
            row.update(data)
        seq.append(row);prev=a
    if len(seq)>2:
        print(f"{start} to {seq[-1]['frame']}",len(seq),'frames')
        for k in ['mean_change','flow_residual','lightstep']:
            f=max(seq[1:],key=lambda o:abs(o[k] or 0));print(f"  largest {k} = {f[k]} / frame {f['frame']}")
        (REF/f'continuity_{start:04d}.json').write_text(json.dumps(seq,indent=2))
    return seq
if __name__=='__main__':
    if len(sys.argv)==3:segment(*map(int,sys.argv[1:]))
    else:
        for a,b in [(1,41),(42,90),(91,120),(121,160),(161,174),(211,234)]:segment(a,b)


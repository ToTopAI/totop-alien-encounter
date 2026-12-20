"""Decoded proof sheets. No authored imagery is used as a QA proxy for the encode."""
from pathlib import Path
import sys,cv2,numpy as np,json
from grid import grid,save
x=Path(sys.argv[1]);dst=Path('review')/sys.argv[2]/'decoded';dst.mkdir(parents=True,exist_ok=True)
clip=cv2.VideoCapture(str(x))
assert clip.isOpened() and clip.get(cv2.CAP_PROP_FPS)==24
stats=[];i=0;last=None;small=[]
while True:
    ok,frame=clip.read()
    if not ok:break
    i+=1
    a=cv2.resize(frame,(360,640),interpolation=cv2.INTER_AREA)
    y=cv2.cvtColor(a,cv2.COLOR_BGR2GRAY)
    delta=float(cv2.absdiff(last,y).mean()) if last is not None else 0.
    stats.append([i,round(float(y.mean()),3),int(y.max()),round(delta,4)])
    last=y
    if not (175<=i<=210 or i>=235):assert y.max()>5 and (i==1 or delta>.05),i
    else:
        assert y.mean()<.13 and y.max()<=5,(i,y.mean(),y.max())
    f=dst/f'{i:04d}.jpg'
    save(f,a,96);small.append(f)
clip.release()
assert len(stats)==240
(dst/'motion.json').write_text(json.dumps(stats))
print('Brightest pixel in black frames',max(l[2] for l in stats if 175<=l[0]<=210 or l[0]>=235),'darkest active',min(l[1:] for l in stats if l[0]<=174 or 211<=l[0]<235))
for name,key,w,c in [
    ('summary',[1,10,19,26,30,36,48,57,70,87,97,111,122,133,138,142,151,161,166,171,175,193,210,211,216,219,226,232,234,235],187,6),
    ('tail',range(13,37),153,8),('look',range(59,129,3),164,8),('claws',range(130,146),175,8),
    ('fault',range(158,178),155,5),('face',range(209,237),166,7)]:
    grid([small[k-1] for k in key],w,c,dst.parent/(name+'.jpg'))


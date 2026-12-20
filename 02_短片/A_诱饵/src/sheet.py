"""Contact sheets for editorial review; accepts a directory of numbered frames or a movie."""
from pathlib import Path
import numpy as np,cv2 as c,sys
name=sys.argv[1]
src=Path(name)
if not src.exists():src=Path('work/preview')/name
out='review/'+src.stem+'-review.jpg'
w,n=map(int,sys.argv[2:4]);h=round(w*16/9)
select=sys.argv[4] if len(sys.argv)>4 else 'all'
if select!='all': select={int(s) for s in select.split(',')}
def stream(src):
    if src.is_dir():
        for fn in sorted(src.glob('*.png')):
            if fn.stem.isnumeric() and (select=='all' or int(fn.stem) in select):
                yield int(fn.stem),c.imdecode(np.fromfile(fn,dtype='uint8'),1)
    else:
        cap=c.VideoCapture(str(src));i=0
        while cap.isOpened():
            ok,b=cap.read()
            if not ok:break
            i+=1
            if select=='all' or i in select:yield i,b
        cap.release()
frames=[]
for i,im in stream(src):
    an=c.resize(im,(w,h),interpolation=c.INTER_AREA)
    c.rectangle(an,(0,0),(33,18),(0,0,0),-1)
    c.putText(an,str(i),(3,14),c.FONT_HERSHEY_SIMPLEX,.43,(246,237,220),1,c.LINE_AA)
    frames.append(an)
while len(frames)%n:frames.append(np.zeros_like(frames[0]))
sheet=np.vstack([np.hstack(frames[i:i+n]) for i in range(0,len(frames),n)])
c.imencode('.jpg',sheet,[1,93])[1].tofile(out)


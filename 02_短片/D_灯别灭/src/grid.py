from pathlib import Path
import cv2, numpy as np,sys
def load(f,w):
    a=cv2.imdecode(np.fromfile(f,dtype=np.uint8),cv2.IMREAD_COLOR)
    return cv2.resize(a,(w,round(a.shape[0]/a.shape[1]*w)),interpolation=cv2.INTER_AREA)
def save(f,a,q=94):
    cv2.imencode(f.suffix,a,[cv2.IMWRITE_JPEG_QUALITY,q])[1].tofile(f)
def grid(paths,w,cols,dst):
    images=[]
    for f in paths:
        x=load(f,w)
        cv2.putText(x,f.stem[-4:],(6,17),0,.49,(210,220,228),1,cv2.LINE_AA)
        images.append(cv2.copyMakeBorder(x,1,1,1,1,cv2.BORDER_CONSTANT,value=(45,45,45)))
    while len(images)%cols:images.append(np.zeros_like(images[0]))
    save(dst,np.vstack([np.hstack(images[i:i+cols]) for i in range(0,len(images),cols)]))
if __name__=='__main__':
    k=Path(sys.argv[1]);w=int(sys.argv[2]);cols=int(sys.argv[3])
    fs=sorted(list(k.glob('*.png'))+list(k.glob('*.jpg')))
    if len(sys.argv)>4:fs=[p for p in fs if p.stem[-4:].isdigit() and int(p.stem[-4:]) in list(map(int,sys.argv[4].split(',')))]
    grid(fs,w,cols,Path('review')/(k.name+'_grid.jpg'))


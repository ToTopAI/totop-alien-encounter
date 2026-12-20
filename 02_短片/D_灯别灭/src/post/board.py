"""A contact sheet of six frames of the actual 4K cut. Text and timecode in the margins only."""
import os,subprocess as sub
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from io import BytesIO
import numpy as np, cv2 as cv
from finish import ROOT,REF,DEST,source_sig,current
def main():
    base=Path(os.environ['SystemRoot'])/'Fonts'
    def face(f,p):
        fallback='arialbd.ttf' if 'Bold' in f else 'arial.ttf'
        font=base/f
        return ImageFont.truetype(str(font if font.exists() else base/fallback),p)
    head=face('DINNextLTPro-Bold.ttf',112);subhead=face('DINNextLTPro-Medium.ttf',31)
    time=face('consola.ttf',22);micro=face('consolab.ttf',23)
    dull=(139,154,161);warm=(238,170,67);ink=(225,233,235)
    photos=[(1,'Routine patrol'),(23,'Cargo 07'),(106,'All clear'),(137,'The doorframe'),(161,'Before the blackout'),(211,'Light returns')]
    left=58;gap=22;w=540;h=960;top=189;meta=85;bottom=36
    W=left*2+3*w+gap*2;H=top+2*(h+meta)+bottom
    pic=Image.new('RGB',(W,H),(13,16,18));d=ImageDraw.Draw(pic)
    d.text((left-3,87),'KEEP IT ON',font=head,anchor='lm',fill=ink)
    d.text((W-left,69),'CAMERA    /    01     •     POV',font=micro,anchor='rm',fill=warm)
    d.text((W-left,113),'2160 × 3840    /    24 FPS    /    10 S',font=time,anchor='rm',fill=dull)
    d.line((left,156,W-left,156),fill=(60,70,77),width=2)
    for k,(n,tag) in enumerate(photos):
        assert current(n,source_sig(n))
        x=left+(k%3)*(gap+w);y=top+(k//3)*(h+meta)
        f=DEST/f'{n:04d}.tif'
        a=cv.imdecode(np.fromfile(f,np.uint8),cv.IMREAD_UNCHANGED)
        assert a.shape==(3840,2160,3)
        a=cv.resize(a,(w,h),interpolation=cv.INTER_AREA)
        thumb=Image.fromarray(((a[:,:,::-1].astype(np.uint32)+128)//257).astype(np.uint8))
        pic.paste(thumb,(x,y))
        d.text((x,y+h+31),f'{k+1:02d}',font=micro,anchor='lm',fill=warm)
        d.text((x+52,y+h+30),tag,font=subhead,anchor='lm',fill=ink)
        d.text((x+w,y+h+31),f'00:00:{(n-1)//24:02}:{(n-1)%24:02}',font=time,anchor='rm',fill=dull)
    dst=ROOT/'分镜';dst.mkdir(exist_ok=True)
    pic.save(dst/'KEEP_IT_ON_关键帧.jpg',quality=96,subsampling=0,optimize=True)
    pic.resize((W//3,H//3),Image.Resampling.LANCZOS).save(REF/'board.jpg',quality=92)
if __name__=='__main__':main()


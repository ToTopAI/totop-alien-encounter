"""Recreate the AgX display transform in the same version of the local show config."""
from pathlib import Path
import os,sys,numpy as np
os.environ['OPENCV_IO_ENABLE_OPENEXR']='1'
import cv2 as cv,PyOpenColorIO as ocio
ROOT=Path(__file__).resolve().parents[2]
os.chdir(ROOT)
cv.setNumThreads(5)
config_path=os.environ.get('KEEP_OCIO',r'C:\Program Files\Blender Foundation\Blender 5.2\5.2\datafiles\colormanagement\config.ocio')
config=ocio.Config.CreateFromFile(config_path)
def display(look='AgX - Medium High Contrast'):
    g=ocio.GroupTransform()
    cs=config.getColorSpace('scene_linear').getName()
    if look:
        l=ocio.LookTransform()
        l.setSrc(cs);l.setDst(cs);l.setLooks(look)
        g.appendTransform(l)
    d=ocio.DisplayViewTransform()
    d.setSrc(cs);d.setDisplay('sRGB');d.setView('AgX')
    g.appendTransform(d)
    return config.getProcessor(g).getDefaultCPUProcessor()
proc=display()
def develop(rgb,exposure=.3):
    result=np.ascontiguousarray(rgb*(2.**exposure),dtype='float32')
    proc.applyRGB(result)
    return result
def rgb(path):
    if Path(path).suffix.lower()=='.exr':
        import OpenEXR
        with OpenEXR.File(str(path)) as x:
            return x.channels()['RGB'].pixels.astype(np.float32)
    b=cv.imdecode(np.fromfile(path,dtype='uint8'),cv.IMREAD_UNCHANGED)
    assert b is not None and b.ndim==3 and b.shape[2]==3,path
    return cv.cvtColor(b,cv.COLOR_BGR2RGB)

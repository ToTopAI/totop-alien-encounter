"""Sample the actual subdivision cage at fractional time. Distance to the flat
puck and button, in mm, including overlap at nominal integer display frames."""
import bpy as b,numpy as np,json
from pathlib import Path
scene=b.context.scene;db=b.data;dgraph=b.context.evaluated_depsgraph_get()
p=db.objects['LURE / throw']
glove=db.objects['PILOT / left hand']
digits=['index','middle','ring','little','opposed thumb','metacarpal glove']
report={}
for f in [*np.arange(85.,88.,.125),*np.arange(88.,89.,.0625),*np.arange(89.,90.751,.0625),91.,92.]:
    scene.frame_set(int(f),subframe=float(f%1))
    puck=glove.matrix_world.inverted()@p.matrix_world
    palm_pos=(np.array(puck.translation,dtype=float)*1000).round(1).tolist()
    measurements=[]
    for dig in digits:
        ev=db.objects['EVA / '+dig].evaluated_get(dgraph)
        a=np.array(p.matrix_world.inverted()@ev.matrix_world);q=np.empty(len(ev.data.vertices)*3,np.float32)
        ev.data.vertices.foreach_get('co',q);pts=(q.reshape(-1,3)@a[:3,:3].T+a[:3,3])*1000
        def sdf(r,ymin,ymax,dx=0):
            x,y,z=pts.T
            dr=np.sqrt((x-dx)**2+z*z)-r
            dy=np.maximum(ymin-y,y-ymax)
            return np.hypot(np.maximum(0,dy),np.maximum(0,dr))+np.minimum(0,np.maximum(dr,dy))
        val=np.minimum(sdf(54.8,-13.17,13.2),sdf(16.9,-(db.objects['Button'].location.z*1000.+2.062),-14.,8))
        measurements.append(round(float(val.min()),2))
    print('GAP',f,palm_pos,measurements,flush=True)
    report[str(f)]={'local_center_mm':palm_pos,'finger_gaps_mm':measurements}
(Path(__file__).resolve().parents[2]/'review'/'v03'/'release.json').write_text(json.dumps(report,indent=1))


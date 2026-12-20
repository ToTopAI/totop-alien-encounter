"""Evaluate collisions in the puck's local frame. Inspect the rig after subdivision."""
import bpy as b,numpy as np
from pathlib import Path
p=b.data.objects['LURE / throw'];scene=b.context.scene
digits=['index','middle','ring','little','opposed thumb','metacarpal glove']
allresults={}
for f in [69,74,76,77,78,79,80,81,82,83,84,85,86,87,88,89,90,91,92]:
    scene.frame_set(f)
    deps=b.context.evaluated_depsgraph_get()
    results=[]
    for dig in digits:
        h=b.data.objects['EVA / '+dig];ev=h.evaluated_get(deps)
        a=np.array(p.matrix_world.inverted()@ev.matrix_world);q=np.empty(len(ev.data.vertices)*3,np.float32)
        ev.data.vertices.foreach_get('co',q);pts=(q.reshape(-1,3)@a[:3,:3].T+a[:3,3])*1000.
        def sdf(r,ymin,ymax,dx=0):
            x,y,z=pts.T
            r0=np.sqrt((x-dx)**2+z*z)-r
            d=np.maximum(ymin-y,y-ymax)
            return np.hypot(np.maximum(0,d),np.maximum(0,r0))+np.minimum(0,np.maximum(r0,d))
        body=sdf(54.8,-13.17,13.2)
        button=sdf(16.9,-(b.data.objects['Button'].location.z*1000.+2.062),-14.,8)
        if f in (76,80,85,89):print('PENETRATION',f,dig,pts[body.argmin()].round(2))
        results.append((round(float(body.min()),2),round(float(button.min()),2)))
        if dig=='opposed thumb' and f in (76,80,83):print('pad',f,pts[button.argmin()].round(2))
    print('HIT',f,results)
    allresults[f]=results
import json
(Path(__file__).resolve().parents[2]/'review'/'puck_clearance03.json').write_text(json.dumps(allresults,indent=1))


"""Evaluate real world contacts and rig lengths on a packed shot."""
import bpy as b, numpy as np, json
from pathlib import Path
from mathutils import Vector as V
root=Path(__file__).resolve().parents[2]
o=b.data.objects
sc=b.context.scene
def xyz(q):
    q=q.evaluated_get(b.context.evaluated_depsgraph_get())
    points=np.empty(len(q.data.vertices)*3,np.float32)
    q.data.vertices.foreach_get('co',points)
    a=np.array(q.matrix_world)
    return (points.reshape(-1,3)@a[:3,:3].T+a[:3,3])
def point(x):return [round(float(z),4) for z in x]
def nearest(q):
    pts=np.concatenate([xyz(t) for t in q.children_recursive if t.type=='MESH'])
    return min(pts[:,2])
hands=['SK / dactyl','SK / dactyl.001']
feet=['SK / instep','SK / instep.001']
limb=[u for u in o if any(u.name.startswith(n) for n in ['SK / forearm','SK / deltoid','SK / calf','SK / femur'])]
results={}
for f in range(95,124):
    sc.frame_set(f)
    ground=[nearest(o[t]) for t in hands+feet]
    scale=[float(t.scale.z) for t in limb]
    pos=[point(o[t].matrix_world.translation) for t in hands+feet]
    results[f]={'lowest_mm':[round(float(k)*1000,1) for k in ground],'length_max':round(max(scale),3),'length_min':round(min(scale),3),'pads':pos}
    print('POSE',f,results[f]['lowest_mm'],results[f]['length_max'],pos if f in (101,104,106,109,112) else '')
for f in [75,79,80,84,89]:
    sc.frame_set(f)
    a=o['LURE / throw'].matrix_world.inverted()
    for name in ['Thumb tip','Thumb tip.001','Thumb root','Digit 1','Digit 4']:
        q=o.get(name)
        if q:print('HAND',f,name,point(a@q.matrix_world.translation))
(root/'review'/('motion_'+Path(b.data.filepath).stem+'.json')).write_text(json.dumps(results,indent=2))


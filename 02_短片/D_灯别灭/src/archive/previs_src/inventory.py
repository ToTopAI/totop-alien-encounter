import bpy as b
from pathlib import Path
from mathutils import Vector as V
sc=b.context.scene;D=b.data
rt=Path(__file__).resolve().parents[1]
def q(v):return tuple(round(x,4) for x in v)
t=[]
for c in D.collections:
    print('COL',c.name,len(c.objects),[o.name for o in c.objects][:5])
    for o in c.objects:t.append(c.name+' : '+o.name)
(rt/'review'/'layout.txt').write_text('\n'.join(t),encoding='utf8')
for m in D.materials:
    if not m.node_tree:continue
    for n in m.node_tree.nodes:
        if n.type=='EMISSION': print('EMISSION',m.name)
        if n.type=='BSDF_PRINCIPLED':
            s=n.inputs['Emission Strength']
            if s.is_linked or s.default_value>.0 or (m.node_tree.animation_data and m.node_tree.animation_data.action):print('EMIT',m.name,s.default_value,s.is_linked)
sc.frame_set(220);cam=sc.camera;h=D.objects["SUTURE / macro station"];g=D.objects['PILOT / left hand']
print('camera',q(cam.location),q(cam.rotation_euler),cam.data.lens,cam.data.dof.focus_distance,cam.data.dof.aperture_fstop)
print('lens',q(cam.rotation_quaternion),cam.data.sensor_fit, cam.data.sensor_height,cam.data.shift_y)
print('h',q(h.location),q(h.rotation_euler),q(h.scale))
print('rel',cam.matrix_world.inverted() @ h.matrix_world)
print('gp',g.parent,g.rotation_mode)
print('spot',q(D.objects['Torch'].matrix_world.translation))
print('Mats',[m.name for m in D.materials if m.name[:3] not in ['Eid','SUT']])


from pathlib import Path
import bpy,mathutils,math
D=bpy.data;sc=bpy.context.scene
head=D.objects['SUTURE / macro station']
v=mathutils.Vector
def rnd(x):return [round(z,3) for z in x]
for f in (183,188,189,190,191):
    sc.frame_set(f)
    print('pose',f,rnd(head.location),rnd(head.scale),rnd(head.rotation_euler),head.rotation_mode)
for x in sorted([o for o in sc.objects if o.type=='LIGHT'],key=lambda o:(o.matrix_world.translation-v((.16,.0,1))).length)[:21]:
    print(x.name,x.data.type,x.data.energy,rnd(x.matrix_world.translation),getattr(x.data,'size',0),getattr(x.data,'size_y',0))
sc.frame_set(190)
pts=[ob.matrix_world@v(p) for ob in head.children_recursive if ob.type in ('MESH','CURVE') for p in ob.bound_box]
print('extent',[(min(p[i] for p in pts),max(p[i] for p in pts)) for i in range(3)])
print('frac',sc.render.motion_blur_shutter,sc.render.motion_blur_position)


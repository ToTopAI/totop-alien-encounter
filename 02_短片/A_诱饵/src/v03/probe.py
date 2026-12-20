from mathutils import Vector
import bpy
import sys
s=bpy.context.scene
cam=s.camera
f=int(sys.argv[sys.argv.index('--')+1])
s.frame_set(f)
dep=bpy.context.evaluated_depsgraph_get()
r=cam.data.view_frame(scene=s)
def ray(x,y):
    if f>=214:
        x=(x-270)*.945+270
        y=y*.945+53
    q=Vector(((x-270)*.0375,(480-y)*.0375,-cam.data.lens))
    d=cam.matrix_world.to_3x3()@q
    hit,p,n,i,o,m=s.ray_cast(dep,cam.matrix_world.translation,d.normalized())
    if hit:return o.name
    return 'no hit'
if f==220:
    for y in range(726,797,4):print('R',y,' / '.join(ray(x,y) for x in [289,306,313,336,355,378,401]))
    for y in (12,42,62,122,191):print('Top',y,ray(190,y))
if f==114:
    for y in range(308,372,4):print('R',y,' / '.join(ray(x,y) for x in [288,302,312,320,329,343,350]))


import bpy, math
from pathlib import Path
from mathutils import Vector as V
s=bpy.context.scene
c=s.camera
for f in [100,102,104,105,106,107,110,112]:
    s.frame_set(f)
    print(f,[round(e,4) for e in c.matrix_world.translation],[round(math.degrees(e),3) for e in c.matrix_world.to_euler()],c.data.lens)
    if f==106:print(c.matrix_world)


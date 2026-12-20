"""Export tracked light coordinates from the animated prop. No rendering."""
import bpy as B
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector as V
from pathlib import Path
import json
root=Path(__file__).resolve().parent.parent
sc=B.context.scene;camera=sc.camera
beacon=B.data.objects['LURE / throw']
data={}
for f in [*range(89,103),*range(142,157)]:
    sc.frame_set(f)
    def screen(p):
        v=world_to_camera_view(sc,camera,p)
        return [v.x,1-v.y,v.z]
    pts=[]
    for p in [(0,0,0),(0.,-.014,.033),(.04,0,0),(0,0,.04)]:
        pts.append(screen(beacon.matrix_world@V(p)))
    print(f,[tuple(round(j,3) for j in q) for q in pts[0:1]])
    data[f]=pts
(root/'edit'/'light.json').write_text(json.dumps(data,indent=2))


"""Release shot metadata, from the packed master only."""
from pathlib import Path
import bpy, json
from mathutils import Vector as V
from bpy_extras.object_utils import world_to_camera_view
rt=Path(__file__).resolve().parents[2]
D=bpy.data;sc=bpy.context.scene;cam=sc.camera;body=D.objects['LURE / case']
assert Path(D.filepath).stem in ['FETCH_master01','FETCH_Film','FETCH_Release']
def uv(p):
    a=world_to_camera_view(sc,cam,p);return [a.x,1.-a.y,a.z]
report={'file':Path(D.filepath).name,'fps':sc.render.fps,'size':[sc.render.resolution_x,sc.render.resolution_y],
        'images':{item.name:bool(item.packed_file) for item in D.images if item.source=='FILE' and item.users},
        'objects':len(sc.objects),'view':sc.view_settings.view_transform,'look':sc.view_settings.look,
        'exposure':sc.view_settings.exposure,'notes':'Aperture, focal length, focus in metres, shutter in frames. Projected positions from top left.'}
track={}
for f in range(1,235):
    sc.frame_set(f)
    P=body.matrix_world@V((0,.033,.016))
    dot=(body.matrix_world.to_3x3()@V((0,0,1))).normalized().dot((cam.matrix_world.translation-P).normalized())
    entry={'center':uv(body.matrix_world.translation),'lamp':uv(P),'incidence':dot,
           'energy':D.objects['LED'].data.energy,
           'optics':[cam.data.dof.aperture_fstop,cam.data.lens,cam.data.dof.focus_distance,sc.render.motion_blur_shutter]}
    track[f]=entry
    if f in [80,89,90,91,92,93,96,106,145,152,154,155,181,220]:print('F',f,'normal',round(dot,3),'aperture',round(entry['optics'][0],3),'lamp',[round(x,4) for x in entry['lamp']])
for name,data in [('metadata.json',report),('track.json',track)]:
    target=rt/'edit'/'master01'/name
    if name=='track.json' and target.exists() and Path(D.filepath).stem=='FETCH_Release':
        prev=json.loads(target.read_text(encoding='utf8'))
        check=json.loads(json.dumps(data))
        if prev!=check:
            import numpy as np
            worst=max(float(np.max(np.abs(np.asarray(v)-np.asarray(prev[i][key])))) for i,item in check.items() for key,v in item.items())
            assert worst<.0001,worst
            print('Previous solve still valid. Max delta',worst)
        continue
    target.write_text(json.dumps(data,indent=2,ensure_ascii=False),encoding='utf8')
print(report)
assert len(report['images'])==3 and all(report['images'].values())


"""Audit a packed Blender preview without modifying or rendering the source file."""
from pathlib import Path
import json, bpy as b
root=Path(__file__).resolve().parent.parent
p=Path(b.data.filepath)
sc=b.context.scene
audit={'file':p.name, 'frame':sc.frame_current, 'fps':sc.render.fps, 'objects':len(sc.objects),
       'size':[sc.render.resolution_x,sc.render.resolution_y], 'spp':sc.cycles.samples,
       'textures':[Path(i.filepath).name for i in b.data.images if i.packed_file],
       'missing':[i.name for i in b.data.images if i.source=='FILE' and not i.packed_file and i.filepath],
       'upper_fangs':sum(o.name.startswith('Fang / dorsal') for o in sc.objects),
       'lower_fangs':sum(o.name.startswith('Fang / ventral') for o in sc.objects),
       'close_tusks':sum(o.name.startswith('Sickle | hollow tusk') for o in sc.objects),
       'camera':sc.camera.name,'keyframe_count':sc.frame_end-sc.frame_start+1}
print('AUDIT',audit)
assert not audit['missing'] and len(audit['textures'])==3
assert audit['fps']==24 and audit['size']==[540,960] and audit['spp']==6
assert audit['keyframe_count']==240 and not audit['upper_fangs']
assert audit['close_tusks']==audit['lower_fangs']==(0 if p.stem.endswith('B') else 2)
(root/'review'/(p.stem+'_audit.json')).write_text(json.dumps(audit,ensure_ascii=False,indent=2),encoding='utf8')

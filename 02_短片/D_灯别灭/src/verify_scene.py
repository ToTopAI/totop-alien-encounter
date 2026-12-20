"""Audit the actual stock blend again after saving. Blender 5.2, read-only."""
import bpy,os,json,hashlib
from pathlib import Path
import numpy as np
from mathutils import Vector as V
from bpy_extras.object_utils import world_to_camera_view
root=Path(__file__).resolve().parents[1]
os.chdir(root)
D=bpy.data;sc=bpy.context.scene;cam=sc.camera
def sha(p):
    with Path(p).open('rb') as fp:return hashlib.sha256(fp.read()).hexdigest()
def view(obj):
    p=world_to_camera_view(sc,cam,obj.matrix_world.translation)
    return [p[0],1-p[1],p[2]]
assert Path(D.filepath).stem=='KEEP_IT_ON_Release'
assert not bpy.utils.blend_paths(absolute=True,packed=False,local=True) or all(Path(k).is_file() for k in bpy.utils.blend_paths(absolute=True,packed=False,local=True)),bpy.utils.blend_paths(absolute=True,packed=False,local=True)
torch=D.objects['F11 • sole light'];grip=D.objects['F11 • hand held inspection torch'];head=D.objects['SUTURE / macro station']
claw=D.objects['Suture / central hook'];tail=D.objects['Suture / streamlining of the tail']
bezel=next(n for n in D.materials['F11 / diffuse return within the bezel'].node_tree.nodes if n.type=='EMISSION')
other=[]
for m in D.materials:
    if not m.node_tree or not m.users:continue
    for node in m.node_tree.nodes:
        if node.type not in ('BSDF_PRINCIPLED','EMISSION'):continue
        sock=node.inputs['Emission Strength'] if node.type=='BSDF_PRINCIPLED' else node.inputs['Strength']
        if sock.is_linked or sock.default_value>0.0:other.append(m.name)
assert not set(other)-{'F11 / diffuse return within the bezel'},other
assert [o.name for o in sc.objects if o.type=='LIGHT']==[torch.name]
assert sc.world.node_tree.nodes['Background'].inputs['Strength'].default_value==0.
assert (sc.frame_start,sc.frame_end,sc.render.fps,sc.render.fps_base)==(1,240,24,1.)
assert (sc.render.resolution_x,sc.render.resolution_y,sc.render.resolution_percentage)==(2160,3840,100)
assert len(sc.timeline_markers)>=17
images={i.name:bool(i.packed_file) for i in D.images if i.users and i.source=='FILE'}
assert len(images)>0 and all(images.values())
info={'file':Path(D.filepath).name,'sha256':sha(D.filepath),'lens':'Camera -Z, world +Z is up. Distances in metres. Raster coordinate origin at top left.',
      'packed':images,'blender':bpy.app.version_string,'frames':240,'fps':24,'markers':{t.name:t.frame for t in sc.timeline_markers},
      'illuminant':'F11 torch and internal bezel return. All other practicals and world disabled.',
      'objects':len(sc.objects),'materials':len(D.materials)}
track={};black=[]
for f in range(1,241):
    sc.frame_set(f);e=torch.data.energy;scatter=bezel.inputs['Strength'].default_value
    if e<=1e-8:
        assert abs(scatter)<1.e-9
        black.append(f)
    if f<175:
        assert (grip.matrix_world.translation-torch.matrix_world.translation).length<1.e-4
        axis=grip.matrix_world.to_quaternion()@V((0,1,0))
        assert (axis-torch.matrix_world.to_quaternion()@V((0,0,-1))).length<.0005
    dist=(head.matrix_world.translation-cam.matrix_world.translation).length
    if 211<=f<=234:assert .276<dist<.409 and e>0
    elif f<175:assert dist>5
    if f in (23,26,29):assert not tail.hide_render
    if f in (105,119):assert tail.hide_render and claw.hide_render
    if f in (135,138,141):assert not claw.hide_render
    track[f]=dict(cam=cam.location[:],aim=cam.rotation_quaternion[:],mm=cam.data.lens,aperture=cam.data.dof.aperture_fstop,
        focus=cam.data.dof.focus_distance,shutter=sc.render.motion_blur_shutter,head=dist,torch=view(torch),energy=e,bezel=scatter)
assert black==list(range(175,211))+list(range(235,241)),black
info['dark']=black
for name,data in [('verify_scene',info),('motion',track)]:
    Path('review/'+name+'.json').write_text(json.dumps(data,indent=2,ensure_ascii=False),encoding='utf8')
print('VERIFIED',len(track),'FRAMES;',len(black),'DARK; PACKED',images,'FILE SHA256',info['sha256'])


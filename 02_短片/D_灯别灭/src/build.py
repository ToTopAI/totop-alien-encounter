"""KEEP IT ON / light and blocking. Starts with the packed sets, glove and portrait from FETCH."""
import bpy as B,math,os,sys,json,random,time,argparse
from pathlib import Path
from mathutils import Vector as V,Quaternion as Q,Euler,Matrix
from math import sin,cos,sqrt,exp,pi,radians as rad,atan2,acos
import numpy as np
C=B.context;D=B.data;sc=C.scene;cam=sc.camera;r=sc.render;cy=sc.cycles
ROOT=Path(__file__).resolve().parents[1];os.chdir(ROOT)
S=ROOT/'src'
p=argparse.ArgumentParser()
p.add_argument('--save',default='')
p.add_argument('--shell',action='store_true')
p.add_argument('--tag',default='block')
p.add_argument('--frames',default='')
p.add_argument('--width',type=int,default=288)
p.add_argument('--samples',type=int,default=5)
p.add_argument('--blur',action='store_true')
p.add_argument('--oidn',action='store_true')
p.add_argument('--dark',action='store_true')
args=p.parse_args(sys.argv[sys.argv.index('--')+1:])
assert Path(D.filepath).name=='FETCH_Release.blend'
C.preferences.filepaths.temporary_directory=str(ROOT/'work'/'temp')
C.preferences.filepaths.save_version=0
C.preferences.edit.keyframe_new_interpolation_type='LINEAR'
def src(n):
    path=S/(n+'.py');exec(compile(path.read_text(encoding='utf-8-sig'),str(path),'exec'),globals())
def group(n):
    global col
    col=D.collections.new(n);sc.collection.children.link(col)
def key(x,name,f,val):
    setattr(x,name,val);x.keyframe_insert(data_path=name,frame=f)
def pose(x,f,loc=None,rot=None):
    if loc is not None:key(x,'location',f,loc)
    if rot is not None:
        if isinstance(rot,Q):
            x.rotation_mode='QUATERNION'
            if x.rotation_quaternion.dot(rot)<0:rot=-rot
            key(x,'rotation_quaternion',f,rot)
        else:
            x.rotation_mode='XYZ';key(x,'rotation_euler',f,rot)
def obj(name,data=None,parent=None,loc=(0,0,0)):
    x=D.objects.new(name,data);col.objects.link(x);x.location=loc
    if parent:x.parent=parent
    if data is None:x.empty_display_size=.04
    return x
def metal(n,color,metal=.35,rough=.3,coat=.0):
    m=D.materials.new(n);m.use_nodes=True
    b=m.node_tree.nodes['Principled BSDF']
    for k,v in [('Base Color',(*color,1)),('Metallic',metal),('Roughness',rough),('Coat Weight',coat),('Coat Roughness',.126)]:b.inputs[k].default_value=v
    return m
def mesh(n,v,faces,m,par=None,smooth=True,sd=0):
    me=D.meshes.new(n);me.from_pydata(v,[],faces);me.update()
    if smooth:me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),dtype=bool))
    x=obj(n,me,par)
    if m:me.materials.append(m)
    if sd:
        mod=x.modifiers.new('Limit surface','SUBSURF');mod.levels=1;mod.render_levels=sd
    return x
def pipe(n,pts,rad0,m,par=None,closed=False,res=4,ring=2):
    c=D.curves.new(n,'CURVE');c.dimensions='3D';c.bevel_depth=1.;c.resolution_u=res;c.bevel_resolution=ring;c.use_fill_caps=True
    s=c.splines.new('BEZIER');s.bezier_points.add(len(pts)-1);s.use_cyclic_u=closed
    for j,(a,v) in enumerate(zip(s.bezier_points,pts)):
        a.co=v;a.radius=rad0 if isinstance(rad0,(float,int)) else rad0[j]
        a.handle_left_type='AUTO';a.handle_right_type='AUTO'
    x=obj(n,c,par);c.materials.append(m);return x
def box(n,loc,size,m,bev=0,par=None,rot=(0.,0.,0.)):
    pts=[(a*size[0]*.5,b*size[1]*.5,c*size[2]*.5) for c in [-1,1] for a,b in ((-1,-1),(1,-1),(1,1),(-1,1))]
    fs=[(0,3,2,1),(4,5,6,7)]+[(i,(i+1)%4,4+(i+1)%4,i+4) for i in range(4)]
    x=mesh(n,pts,fs,m,par,False);x.location=loc;x.rotation_euler=rot
    if bev:
        a=x.modifiers.new('Machined edges','BEVEL');a.width=bev;a.segments=3;a.harden_normals=True
        a=x.modifiers.new('Normals','WEIGHTED_NORMAL')
    return x
def clamp(t,a=0.,b=1.):return max(a,min(b,t))
def smooth(x):
    x=clamp(x);return x*x*(3.-2.*x)
def ramp(f,i,j):return smooth((f-i)/(j-i))
def spline(f,items):
    if f<=items[0][0]:return list(items[0][1:])
    if f>=items[-1][0]:return list(items[-1][1:])
    for i,(a,b) in enumerate(zip(items[:-1],items[1:])):
        if a[0]<=f<=b[0]:
            p=items[max(0,i-1)];q=items[min(len(items)-1,i+2)]
            span=b[0]-a[0];t=(f-a[0])/span;u=1-t
            def slope(a,b,c,j):
                d=(b[j]-a[j])/max(.0001,b[0]-a[0]);e=(c[j]-b[j])/max(.0001,c[0]-b[0])
                return 2*d*e/(d+e) if d*e>0 else 0.
            return [a[j]*u*u*(1.+2*t)+b[j]*t*t*(1.+2*u)+span*(t*u*u*slope(p,a,b,j)-t*t*u*slope(a,b,q,j)) for j in range(1,len(a))]
def value(f,items):return spline(f,items)[0]
def nxyz(p):return [round(float(x),5) for x in p]
def qview(yaw,pitch,roll):
    return Q((0,0,1),rad(yaw))@Q((1,0,0),pi*.5+rad(pitch))@Q((0,0,1),rad(roll))
TAU=2*pi
sc.frame_set(220);sc.name='KEEP IT ON    /    Night watch'
sc.frame_start=1;sc.frame_end=240
cam.animation_data_clear();cam.data.animation_data_clear()
r.fps=24;r.fps_base=1.;r.resolution_percentage=100;r.resolution_x=2160;r.resolution_y=3840
r.engine='CYCLES';r.filepath='//../work/render/single/';r.use_motion_blur=True
sc.animation_data_clear();cy.use_animated_seed=False
sc.world.node_tree.nodes['Background'].inputs['Strength'].default_value=0.
cam.data.dof.use_dof=True;cam.data.dof.focus_object=None
cam.data.sensor_fit='VERTICAL';cam.data.sensor_height=36.;cam.data.clip_start=.01
cam.data.lens=21.8;cam.data.shift_y=0
sc.view_settings.exposure=.35
db=D.objects;ma=D.materials
hero=db['07 Cargo.001'];face=db['SUTURE / macro station'];glove=db['PILOT / left hand']
fore=db['EVA / forearm']
hero.location=(-.807,-.8,.002)
glove.parent=None;glove.animation_data_clear();glove.scale=(1.,)*3;glove.location=(0,0,40)
fore.animation_data_clear()
for o in glove.children_recursive:
    if o.type=='MESH' and o.data.shape_keys:
        k=o.data.shape_keys;k.animation_data_clear()
        for b in list(k.key_blocks)[1:]:b.value=0.
obsolete=[]
for c in list(D.collections):
    for x in list(c.objects):
        if x.type=='LIGHT' or c.name[:2] in ('06','08','10','11') or (c.name[:2]=='12' and not x.name.startswith(('Palate','Palatine','Throat','Oral','Bristle','Lacrima')) and not x in face.children_recursive) or x.name=='Head / inertial reference':
            obsolete.append(x)
for x in obsolete:D.objects.remove(x,do_unlink=True)
for c in list(D.collections):
    if len(c.objects)==0:D.collections.remove(c)
for m in ma:
    if not m.node_tree:continue
    m.node_tree.animation_data_clear()
    for b in m.node_tree.nodes:
        if b.type=='BSDF_PRINCIPLED':
            sock=b.inputs['Emission Strength']
            for l in list(sock.links):m.node_tree.links.remove(l)
            sock.default_value=0.
        if b.type=='EMISSION':b.inputs['Strength'].default_value=0.
haze=[k for k in ma['Haze'].node_tree.nodes if k.type=='VOLUME_SCATTER'][0]
haze.inputs['Density'].default_value=.0065
haze.inputs['Anisotropy'].default_value=.19
face.animation_data_clear();face.scale=(.883,)*3
for t in (0,194):pose(face,t,(.12,1.,9.2),(0.,0.,0.))
face['art note']='Short enamel, no sabres. Reflectance only.'
group('13 • Night watch / single source')
src('blocking')
src('beam')
src('geometry')
if not args.shell:
    for part in ['tail','claws','instrument','atmosphere','breath']:
        if (S/(part+'.py')).exists():src(part)
def purge_unused():
    for _ in range(4):D.orphans_purge(do_local_ids=True,do_linked_ids=False,do_recursive=True)
purge_unused()
assert len([x for x in sc.objects if x.type=='LIGHT'])==1
sc.timeline_markers.clear()
for t,n in [(1,'Routine sweep'),(23,'Loose cable?'),(31,'Gone'),(43,'Double take'),(57,'Step I'),(70,'Step II'),(92,'Around cargo 07'),(105,'Nothing'),(122,'Back to patrol'),(135,'Jamb'),(143,'Release'),(164,'Falter'),(175,'Black'),(179,'Press I'),(190,'Press II'),(198,'Slap'),(211,'Face'),(215,'Recoil'),(235,'Out')]:
    sc.timeline_markers.new(n,frame=t)
sc.frame_set(23)
r.use_sequencer=False
sc['Delivery']='KEEP IT ON / 2160 x 3840 • 24 fps • 240 frames'
sc['Sound']='../edit/KEEP_IT_ON.wav  /  48 kHz 24-bit stereo, start on frame 1'
sc['Original set']='FETCH / service deck'
for screen in D.screens:
    for ar in screen.areas:
        if ar.type=='VIEW_3D':
            sp=ar.spaces.active
            sp.region_3d.view_perspective='CAMERA'
            sp.region_3d.view_camera_zoom=-13
            sp.region_3d.view_camera_offset=(0,0)
            sp.overlay.show_overlays=False
            sp.shading.type='SOLID';sp.shading.color_type='MATERIAL'
            sp.clip_start=.012

print('BUILT',len(sc.objects),len(D.materials),[(i.name,bool(i.packed_file)) for i in D.images if i.source=='FILE'],flush=True)
if args.save:
    assert args.save.isidentifier()
    cy.samples=64;cy.use_adaptive_sampling=True;cy.adaptive_threshold=.027;cy.adaptive_min_samples=16;cy.volume_bounces=0;cy.max_bounces=6
    cy.device='GPU';cy.use_denoising=True;cy.denoiser='OPENIMAGEDENOISE'
    B.ops.wm.save_as_mainfile(filepath=str(ROOT/'project'/(args.save+'.blend')),compress=True)
if args.frames:src('quick')


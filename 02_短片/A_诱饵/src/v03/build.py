"""FETCH | Parametric production scene and motion. Run inside Blender 5.2."""
import bpy as B, math, random, os, sys, argparse, time
from mathutils import Vector as V, Quaternion as Q, Euler, Matrix
from math import pi,sin,cos,sqrt,exp,atan2,asin,tan,radians as rad
from pathlib import Path
import numpy as np
ROOT=Path(__file__).absolute().parents[2]
os.chdir(ROOT)
S=ROOT/'src'/'v03'
co=B.context
D=B.data
P=argparse.ArgumentParser()
P.add_argument('--frames',default='230')
P.add_argument('--stage',default='face')
P.add_argument('--width',type=int,default=360)
P.add_argument('--samples',type=int,default=4)
P.add_argument('--tag',default='test')
P.add_argument('--short-lower',action='store_true',help='V02B, small teeth on both arches')
P.add_argument('--save',action='store_true')
P.add_argument('--blur',action='store_true')
P.add_argument('--exr',action='store_true')
P.add_argument('--skip',action='store_true')
P.add_argument('--denoise',default='OPTIX')
a=P.parse_args(sys.argv[sys.argv.index('--')+1:])
B.ops.wm.read_factory_settings(use_empty=True)
sc=co.scene
sc.name='FETCH  //  Freight 7'
sc.frame_start=1; sc.frame_end=240;sc.render.fps=24
sc.render.engine='CYCLES'
sc.render.resolution_x=a.width
sc.render.resolution_y=round(16*a.width/9)
sc.render.resolution_percentage=100
sc.render.use_persistent_data=True
sc.render.use_motion_blur=a.blur
sc.render.motion_blur_shutter=.314
sc.render.film_transparent=False
sc.render.image_settings.file_format='OPEN_EXR' if a.exr else 'PNG'
sc.render.image_settings.color_mode='RGB'
sc.render.image_settings.color_depth='16' if a.exr else '8'
if a.exr: sc.render.image_settings.exr_codec='ZIP'
else: sc.render.image_settings.compression=10
co.preferences.filepaths.temporary_directory=str(ROOT/'work/temp')
co.preferences.filepaths.save_version=0
co.preferences.edit.keyframe_new_interpolation_type='LINEAR'
pr=co.preferences.addons['cycles'].preferences
pr.compute_device_type='OPTIX'; pr.refresh_devices()
for device in pr.devices: device.use=device.type=='OPTIX'
sc.cycles.device='GPU'
sc.cycles.samples=a.samples
sc.cycles.preview_samples=12
sc.cycles.use_adaptive_sampling=False
sc.cycles.max_bounces=4; sc.cycles.diffuse_bounces=1;sc.cycles.glossy_bounces=2
sc.cycles.transmission_bounces=3;sc.cycles.volume_bounces=0
sc.cycles.transparent_max_bounces=6
sc.cycles.caustics_reflective=False;sc.cycles.caustics_refractive=False
sc.cycles.sample_clamp_indirect=3
sc.cycles.use_denoising=True;sc.cycles.denoiser=a.denoise
if hasattr(sc.cycles,'denoising_use_gpu'):sc.cycles.denoising_use_gpu=True
sc.cycles.use_preview_denoising=True
sc.view_settings.view_transform='AgX'
sc.view_settings.look='AgX - Medium High Contrast'
sc.view_settings.exposure=.3
sc.world=D.worlds.new('Subzero')
sc.world.use_nodes=True
sc.world.node_tree.nodes['Background'].inputs[0].default_value=(.04,.055,.085,1)
sc.world.node_tree.nodes['Background'].inputs[1].default_value=.12
random.seed(714)
rng=random.uniform
TAU=2*pi; v0=(0,0,0)
def clamp(x,lo=0.,hi=1.):return max(lo,min(hi,x))
def smooth(x):
    s=clamp(x);return s*s*(3-2*s)
def mix(x,y,t):return x+(y-x)*t
def lerpkeys(f,k,s=True):
    for (i,u),(j,v) in zip(k,k[1:]):
        if f<=j:
            t=clamp((f-i)/(j-i))
            return mix(u,v,smooth(t) if s else t)
    return k[-1][1]
def group(n):
    global col
    col=D.collections.new(n);sc.collection.children.link(col)
group('00 • Lens')
def obj(n,d=None,parent=None,loc=v0,rot=v0):
    o=D.objects.new(n,d);col.objects.link(o)
    if parent is not None:o.parent=parent
    o.location=loc
    if isinstance(rot,Q):o.rotation_mode='QUATERNION';o.rotation_quaternion=rot
    else:o.rotation_euler=rot
    if d is None:o.empty_display_size=.045
    return o
def key(o,attr,f,value=None):
    if value is not None:setattr(o,attr,value)
    o.keyframe_insert(data_path=attr,frame=f)
def pose(o,f,loc=None,rot=None,sz=None):
    if loc is not None:key(o,'location',f,loc)
    if rot is not None:
        if isinstance(rot,Q):
            if o.rotation_mode=='QUATERNION' and o.rotation_quaternion.dot(rot)<0:rot=-rot
            o.rotation_mode='QUATERNION';key(o,'rotation_quaternion',f,rot)
        else:key(o,'rotation_euler',f,rot)
    if sz is not None:key(o,'scale',f,(sz,)*3 if isinstance(sz,(int,float)) else sz)
def axis(vec):return V(vec).normalized().to_track_quat('Z','Y')
def view(dir):return V(dir).to_track_quat('-Z','Y')
def addmesh(n,verts,faces,m,p=None,loc=v0,rot=v0,sm=True):
    me=D.meshes.new(n)
    me.from_pydata(verts,[],faces);me.update()
    if m:me.materials.append(m)
    if sm:me.polygons.foreach_set('use_smooth',np.ones(len(faces),dtype=bool))
    return obj(n,me,p,loc,rot)
def sub(o,n=1):
    mod=o.modifiers.new('Flow','SUBSURF');mod.levels=n;mod.render_levels=n
    return o
def bevel(o,b,seg=3):
    if b>0:
        mod=o.modifiers.new('Tool radius','BEVEL');mod.width=b;mod.segments=seg;mod.harden_normals=True
        mod.limit_method='ANGLE';mod.angle_limit=.48
        mod=o.modifiers.new('Weighted','WEIGHTED_NORMAL');mod.keep_sharp=True
    return o
def box(n,c,sz,m,b=0,p=None,rot=v0,seg=3):
    x,y,z=[v*.5 for v in sz]
    vv=[(i*x,j*y,k*z) for k in (-1,1) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))]
    return bevel(addmesh(n,vv,[(3,2,1,0),(4,5,6,7)]+[(i,(i+1)%4,4+(i+1)%4,4+i) for i in range(4)],m,p,c,rot,False),b,seg)
def grid(n,rows,m,p=None,wrap=True,cap=True,rev=False,subd=0,sm=True):
    h,w=len(rows),len(rows[0])
    fs=[(j*w+i,j*w+(i+1)%w,(j+1)*w+(i+1)%w,(j+1)*w+i) for j in range(h-1) for i in range(w if wrap else w-1)]
    if cap:fs+=[list(reversed(range(w))),list(range((h-1)*w,h*w))]
    if rev:fs=[f[::-1] for f in fs]
    o=addmesh(n,[q for row in rows for q in row],fs,m,p,sm=sm)
    if subd:sub(o,subd)
    return o
def lathe(n,c,rings,m,p=None,rot=v0,N=32,cap=True):
    rows=[[(r*cos(t*TAU/N),r*sin(t*TAU/N),z) for t in range(N)] for z,r in rings]
    o=grid(n,rows,m,p,cap=cap)
    o.location=c
    if isinstance(rot,Q):o.rotation_mode='QUATERNION';o.rotation_quaternion=rot
    else:o.rotation_euler=rot
    return o
def cyl(n,c,r,h,m,b=0,p=None,rot=v0,N=28):
    o=lathe(n,c,[(-h/2,r),(h/2,r)],m,p,rot,N)
    for i in (-1,-2):o.data.polygons[i].use_smooth=False
    return bevel(o,b,2)
def ball(n,c,r,m,p=None,rot=v0,N=24,L=None):
    L=L or max(6,N//2)
    o=lathe(n,c,[(sin((j/L-.5)*pi),max(.0002,cos((j/L-.5)*pi))) for j in range(L+1)],m,p,rot,N)
    o.scale=(r,r,r) if isinstance(r,(int,float)) else r
    return o
def pipe(n,pts,r,m,p=None,closed=False,ring=3,steps=4):
    cu=D.curves.new(n,'CURVE');cu.dimensions='3D';cu.bevel_depth=1.;cu.resolution_u=steps;cu.bevel_resolution=ring;cu.use_fill_caps=not closed
    sp=cu.splines.new('BEZIER');sp.bezier_points.add(len(pts)-1);sp.use_cyclic_u=closed
    for j,(b,x) in enumerate(zip(sp.bezier_points,pts)):
        b.co=x;b.handle_left_type='AUTO';b.handle_right_type='AUTO';b.radius=r[j] if isinstance(r,(list,tuple,np.ndarray)) else r
    cu.materials.append(m)
    return obj(n,cu,p)
def tube(n,pts,rr,m,p=None,N=14,sd=1,ref=(1,0,0),form=None):
    ps=[V(u) for u in pts];rows=[];v=V(ref)
    for j,(q,r) in enumerate(zip(ps,rr)):
        t=(ps[min(j+1,len(ps)-1)]-ps[max(0,j-1)]).normalized()
        if abs(v.dot(t))>.999:v=t.orthogonal().normalized()
        v=(v-t.dot(v)*t).normalized();w=t.cross(v).normalized()
        s,h=r if isinstance(r,(list,tuple)) else (r,r)
        row=[]
        for i in range(N):
            a=i*TAU/N
            row.append(q+(v*(s*cos(a))+w*(h*sin(a)))*(form(j,a) if form else 1))
        rows.append(row)
    return grid(n,rows,m,p,subd=sd)
def tor(n,c,R,r,m,p=None,rot=v0,N=40,nr=10):
    o=lathe(n,c,[(r*sin(i*TAU/nr),R+r*cos(i*TAU/nr)) for i in range(nr+1)],m,p,rot,N,False)
    return o
def lamp(n,kind,loc,power,color,size,target=None,p=None,wide=None):
    d=D.lights.new(n,kind);d.energy=power;d.color=color
    if kind=='AREA':
        d.shape='RECTANGLE' if wide else 'DISK';d.size=size
        if wide:d.size_y=wide
    else:d.shadow_soft_size=size
    o=obj(n,d,p,loc)
    if target is not None:o.rotation_euler=view(V(target)-V(loc)).to_euler()
    return o
def area(n,loc,target,power,color,w,h=None,p=None):
    return lamp(n,'AREA',loc,power,color,w,target,p,h)
def rgba(c):return (*c,1.) if not isinstance(c,(float,int)) else (c,c,c,1.)
def node(m,ty,x=0,y=0):
    nd=m.node_tree.nodes.new('ShaderNode'+ty);nd.location=(x,y)
    return nd
def feed(m,s,d):
    if isinstance(s,B.types.NodeSocket):m.node_tree.links.new(s,d)
    else:d.default_value=s
def mathnode(m,op,x,y):
    u=node(m,'Math',-200,-280);u.operation=op
    feed(m,x,u.inputs[0]);feed(m,y,u.inputs[1])
    return u.outputs[0]
def ramp(m,s,keys,x=-340,y=110):
    r=node(m,'ValToRGB',x,y);r.color_ramp.elements.remove(r.color_ramp.elements[1])
    for i,(t,c) in enumerate(keys):
        e=r.color_ramp.elements[0] if i==0 else r.color_ramp.elements.new(t)
        e.position=t;e.color=rgba(c)
    feed(m,s,r.inputs[0])
    return r.outputs[0]
def noise(m,scale,detail=4,rough=.62,distort=0,vec=None,x=-740,y=0):
    t=node(m,'TexNoise',x,y)
    if vec is None:vec=node(m,'TexCoord',x-210,y).outputs['Object']
    feed(m,vec,t.inputs['Vector'])
    for k,v in [('Scale',scale),('Detail',detail),('Roughness',rough),('Distortion',distort)]:t.inputs[k].default_value=v
    return t.outputs[0]
def bump(m,b,s,dist,strength=.3,prev=None):
    k=node(m,'Bump',-110,-360);k.inputs['Distance'].default_value=dist;k.inputs['Strength'].default_value=strength
    if prev:feed(m,prev,k.inputs['Normal'])
    feed(m,s,k.inputs['Height'])
    feed(m,k.outputs[0],b.inputs['Normal'])
    return k.outputs[0]
def base(n,c,mt=.0,r=.4,coat=0,cr=.13,em=None,strength=1):
    m=D.materials.new(n);m.diffuse_color=rgba(c);m.use_nodes=True
    b=m.node_tree.nodes.get('Principled BSDF')
    for k,t in [('Base Color',rgba(c)),('Metallic',mt),('Roughness',r),('Coat Weight',coat),('Coat Roughness',cr)]:
        b.inputs[k].default_value=t
    if em:
        b.inputs['Emission Color'].default_value=rgba(em);b.inputs['Emission Strength'].default_value=strength
    return m,b
def mat(*args,**kw):return base(*args,**kw)[0]
def loadfile(name):
    f=S/name if (S/name).exists() else S.parent/name
    exec(compile(f.read_text('utf-8-sig'),name,'exec'),globals())
cam=obj('POV',D.cameras.new('Lens / spherical'))
sc.camera=cam
cam.data.sensor_fit='VERTICAL';cam.data.sensor_height=36;cam.data.lens=21
cam.data.clip_start=.017;cam.data.clip_end=75
cam.rotation_euler=(pi/2,0,0)
loadfile('animal.py')
if a.stage=='face':
    skull=obj('OSSA • helm')
    face(skull)
    cam.location=(0,-DREF,.0);cam.data.lens=22.8
    portrait_light(skull)
else:loadfile('ship.py')
if 'checkHand' in a.tag:exec(compile((S/'glove_check.py').read_text('utf-8-sig'),'glove_check.py','exec'),{'__file__':str(S/'glove_check.py')})
if a.save:
    filename=str(ROOT/'project'/('FETCH_study03.blend' if a.stage=='study' else ('FETCH_glove03.blend' if a.stage=='palm' else 'FETCH_v03.blend')))
    sc.render.filepath='//../work/preview/shot_'
    sc.frame_set(79 if a.stage=='palm' else 106)
    for block in D.screens:
        for slot in block.areas:
            if slot.type=='VIEW_3D':
                sp=slot.spaces.active
                sp.region_3d.view_perspective='CAMERA'
                sp.overlay.show_overlays=False
                sp.clip_start=.012
                sp.shading.color_type='MATERIAL'
    B.ops.file.pack_all()
    B.ops.wm.save_as_mainfile(filepath=filename,compress=True)
    print('SAVED',filename)
def render():
    if a.frames=='none':return
    frames=[]
    for tok in a.frames.split(','):
        if '-' in tok:
            i,j,*step=map(int,tok.split('-'));frames.extend(range(i,j+1,step[0] if step else 1))
        else:frames.append(int(tok))
    out=ROOT/'work'/'preview'/a.tag
    out.mkdir(parents=True,exist_ok=True)
    print('BUILD',len(sc.objects),'objects',flush=True)
    for f in frames:
        target=out/('%04d.%s'%(f,'exr' if a.exr else 'png'))
        if a.skip and target.is_file():continue
        sc.frame_set(f);sc.render.filepath=str(target)
        t=time.time()
        B.ops.render.render(write_still=True)
        print('FETCH',f,round(time.time()-t,2),'s',flush=True)
render()


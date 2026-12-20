"""Changes for the approved take. Geometry additions are anchored in object space."""
import math,random,numpy as np
from math import pi,sin,cos,exp,sqrt
V=Vector
db=D.objects
cam=sc.camera
def ease(f,pts):
    if f<=pts[0][0]:return pts[0][1]
    for (a,b),(c,d) in zip(pts,pts[1:]):
        if f<=c:
            t=(f-a)/(c-a);return b+(d-b)*t*t*(3.-2*t)
    return pts[-1][1]
def keyshot(item,attr,f,v):
    setattr(item,attr,v);item.keyframe_insert(data_path=attr,frame=f)
def group(n):
    gc=D.collections.new(n);sc.collection.children.link(gc);return gc
def link(n,me,parent,mat=None):
    x=D.objects.new(n,me);details.objects.link(x)
    if parent is not None:x.parent=parent
    if mat is not None:me.materials.append(mat)
    return x
def mesh(n,vertices,faces,parent,ma,sub=0):
    me=D.meshes.new(n);me.from_pydata(vertices,[],faces);me.update()
    ob=link(n,me,parent,ma)
    me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),dtype=bool))
    if sub:
        m=ob.modifiers.new('Contour','SUBSURF');m.levels=1;m.render_levels=sub
    return ob
def filament(name,pp,rr,material,parent):
    cu=D.curves.new(name,'CURVE');cu.dimensions='3D';cu.bevel_depth=1.;cu.resolution_u=5;cu.bevel_resolution=2;cu.use_fill_caps=True
    sp=cu.splines.new('BEZIER');sp.bezier_points.add(len(pp)-1)
    for i,(b,v) in enumerate(zip(sp.bezier_points,pp)):
        b.co=v;b.radius=rr[i];b.handle_left_type='AUTO';b.handle_right_type='AUTO'
    return link(name,cu,parent,material)
def runpart(name):
    file=Path(__file__).resolve().parent/name
    exec(compile(file.read_text(encoding='utf-8-sig'),str(file),'exec'),globals())
# The practical on the frame, spill and mounting move together, clear of the crown.
for n in ('05 Emergency.003','Red spill.002','Red edge.002'):
    db[n].location+=V((.21,0,.201))
# A little more DOF on the control surface, and on the long forelimb as it takes weight.
# Keep the original camera path, sound cues and focus pulls.
def optics():
    dof=cam.data.dof
    priors=[]
    for f in range(242):
        sc.frame_set(f);priors.append((dof.aperture_fstop,dof.focus_distance))
    for f,(fst,dist) in enumerate(priors):
        scale=ease(f,[(0,1),(64,1),(72,1.2),(82,1.2),(88,1.38),(90,1.68),(94,1.19),(100,1.41),(106,1.82),(111,1.56),(122,1.),(144,1.),(155,1.31),(169,1.),(201,1.),(212,1.035),(218,1.31),(234,1.27)])
        keyshot(dof,'aperture_fstop',f,fst*scale)
        adjust=ease(f,[(0,0.),(69,0.),(74,-.004),(80,-.0027),(84,0.),(86,0.),(87,-.033),(88,-.049),(89,-.031),(90,.005),(92,0.),(100,0.),(106,.026),(112,0.),(209,0.),(216,.004),(226,.004),(234,.004)])
        keyshot(dof,'focus_distance',f,dist+adjust)
    for f,val in [(0,.28),(45,.273),(58,.302),(70,.284),(77,.21),(81,.21),(84,.243),(88,.181),(89,.15),(90,.153),(94,.198),(98,.169),(103,.097),(106,.083),(108,.101),(111,.138),(119,.21),(130,.296),(142,.276),(151,.224),(155,.169),(162,.239),(174,.291),(202,.304),(212,.245),(218,.216),(240,.244)]:
        keyshot(r,'motion_blur_shutter',f,val)
    sc.frame_set(106)
optics()
details=group('12 • Wet surface / film')
# Subtle film of fine pits on shell, tooth enamel, flexors and fabric.
def refine(m,scale,fine,weight,dist,coat,rough):
    mat=D.materials.get(m)
    if mat is None:return
    nt=mat.node_tree;bs=nt.nodes['Principled BSDF']
    def node(t,x,y):
        k=nt.nodes.new('ShaderNode'+t);k.location=(x,y);return k
    def join(socket,dest):
        nt.links.new(socket,dest)
    uv=node('TexCoord',-1570,-840)
    dent=node('TexNoise',-1330,-840);dent.label='Dermal microrelief'
    dent.inputs['Scale'].default_value=scale;dent.inputs['Detail'].default_value=fine
    dent.inputs['Roughness'].default_value=.684;dent.inputs['Distortion'].default_value=.24
    join(uv.outputs['Object'],dent.inputs['Vector'])
    height=node('ValToRGB',-1030,-904)
    height.color_ramp.elements[0].position=.313;height.color_ramp.elements[1].position=.698
    join(dent.outputs['Fac'],height.inputs[0])
    add=node('Bump',-290,-780)
    add.inputs['Distance'].default_value=dist;add.inputs['Strength'].default_value=weight
    join(height.outputs['Color'],add.inputs['Height'])
    normal=bs.inputs['Normal']
    if normal.is_linked:join(normal.links[0].from_socket,add.inputs['Normal'])
    join(add.outputs['Normal'],normal)
    bs.inputs['Coat Weight'].default_value=coat
    rou=bs.inputs['Roughness']
    if rou.is_linked:
        a=node('Math',-630,-1005);a.operation='MULTIPLY_ADD'
        a.inputs[1].default_value=rough;a.inputs[2].default_value=1.-rough*.465
        join(height.outputs[0],a.inputs[0])
        b=node('Math',-379,-1080);b.operation='MULTIPLY'
        join(rou.links[0].from_socket,b.inputs[0]);join(a.outputs[0],b.inputs[1]);join(b.outputs[0],rou)
    if m.startswith('Eidolon') and 'armoured' not in m and 'keratin' not in m:
        for socket in ('Base Color','Emission Color'):
            s=bs.inputs[socket]
            if s.is_linked:
                mul=node('MixRGB',-442,370 if socket=='Base Color' else 625)
                mul.blend_type='MULTIPLY';mul.inputs[0].default_value=.215
                join(s.links[0].from_socket,mul.inputs[1]);join(height.outputs[0],mul.inputs[2]);join(mul.outputs[0],s)
for n,settings in {
    'armoured vault':(116,5.,.42,.00143,.291,.604),
    'abdominal keel':(118,4.3,.435,.0016,.209,.726),
    'intercostal folds':(103,5.,.392,.00134,.191,.438),
    'rib edge':(151,4.3,.485,.00112,.257,.465),
    'wet carbon':(107,4.7,.45,.0011,.238,.668),
    'ligaments':(104,4.8,.513,.00138,.203,.581),
    'crural ligaments':(88,4.3,.41,.00139,.206,.618),
    'keratin':(209,4.1,.3,.00045,.318,.465),
    'abraded scutes':(138,5.,.373,.00156,.269,.647),
    'vascular webs':(116,4.,.422,.00146,.256,.549)}.items():refine('Eidolon • '+n,*settings)
refine('SUTURE / black nacre',169,5.,.32,.00062,.134,.458)
refine('SUTURE / lip',253,5.,.348,.00036,.248,.39)
refine('SUTURE / operculum',237,4.,.31,.00042,.191,.49)
refine('SUTURE / cusp',481,4.,.237,.000153,.229,.38)
refine('EVA / oiled oxhide',412,4.,.283,.00026,.138,.309)
# No oversized teeth. Late changes are restricted to the wet subtleties inside the cavity.
runpart('palate.py')
runpart('puddles.py')
sc.frame_set(106)


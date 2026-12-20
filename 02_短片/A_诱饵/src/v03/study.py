"""Private character camera tests. All angles share the same character geometry."""
loadfile('camera_study.py')
cam_pose(106,*path(106))
cam.data.lens=19.9596214294
cam.data.dof.use_dof=True
cam.data.dof.focus_distance=2.094
cam.data.dof.aperture_fstop=3.61
cam.data.dof.aperture_blades=7
B.context.view_layer.update()
REF=cam.matrix_world.copy()
LENS=cam.data.lens*1672/36
def ray_at(u,v):
    return REF.to_3x3()@V((((u-470.5)*.938+17.5)/LENS,((836-v)*.936-1)/LENS,-1))
def at(u,v,d):return REF.translation+ray_at(u,v)*d
def floor_d(u,v,z=0):return (z-REF.translation.z)/ray_at(u,v).z
def land_at(u,v,z=.001):
    return at(u,v,floor_d(u,v,z))
def uv_at(pos):
    a0=REF.inverted()@pos
    return ((a0.x*LENS/-a0.z-17.5)/.938+470.5,836-(a0.y*LENS/-a0.z+1)/.936)
def depth_at(pos):return -(REF.inverted()@pos).z
group('10 • Eidolon / study A')
loadfile('surface03.py')
loadfile('core03.py')
loadfile('limbs03.py')
loadfile('rig03.py')
loadfile('kinetics03.py')
if 'bone' not in a.tag and 'clay' not in a.tag:loadfile('water03.py')
pose(torch,106,rot=(rad(2),rad(-1.1),0))
torch.data.energy=4.4
fill.data.energy=.085
loadfile('bolts.py')
for name,loc,target,color,energy,size,wide in [
    ('Scapular rim',(-.542,2.838,1.793),(.15,2.12,1.135),(.56,.76,1.),12.85,.35,.685),
    ('Red rim',(1.825,2.404,1.51),(.81,1.94,1.295),(1,.071,.026),10.53,.135,.786),
    ('Booklight',(.186,.233,1.367),(.607,2.114,1.146),(.93,.95,1),2.11,.526,.197)]:
    area(name,loc,target,energy,color,size,wide)
if 'clay' in a.tag or 'bone' in a.tag:
    clay=mat('Clay inspection / grey (.42)',(.223,.21,.188),0,.649,.02)
    for volume0 in list(creature.children_recursive):
        if volume0.type in ['MESH','CURVE']:
            volume0.data.materials.clear();volume0.data.materials.append(clay)
    if 'bone' in a.tag:
        cam.data.lens=16.48;cam.data.dof.use_dof=False
        for ob in list(sc.objects):
            if ob.type not in ('LIGHT','CAMERA') and ob not in set(creature.children_recursive) and ob!=creature:ob.hide_render=True
        darkgray=mat('Study / ground',(.033,.036,.041),0,.68)
        box('Matte floor',(.5,3,-.12),(103.,109.,.239),darkgray)
        sc.world.node_tree.nodes['Background'].inputs[0].default_value=(.49,.54,.62,1.)
        sc.world.node_tree.nodes['Background'].inputs[1].default_value=.376
        for ob in list(sc.objects):
            if ob.type=='LIGHT':ob.hide_render=True
        area('Wrap',(-2.,.36,3.99),(.5,1.71,.77),193,(.92,.98,1.),2.55,1.61)
        area('Edge',(2.,3.65,2.75),(.55,1.77,.94),145,(.93,.92,.895),1.4,1.08)
        area('Eye',(.8,-.7,.85),(.55,1.77,.94),15,(.95,.919,.92),1.84)
sc.frame_end=128
sc.frame_start=101
sc.frame_set(106)

if 'check' in a.tag:loadfile('reach03.py')

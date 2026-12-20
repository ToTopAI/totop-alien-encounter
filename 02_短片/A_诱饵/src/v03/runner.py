"""Shooting rig. Reference basis is used once to build static vertex data."""
sc.frame_set(106)
co.view_layer.update()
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
loadfile('back03.py')
loadfile('stride03.py')
loadfile('spray_run.py')
for name,loc,target,color,energy,size,wide in [
    ('Scapular rim',(-.542,2.838,1.793),(.15,2.12,1.135),(.56,.76,1.),12.85,.35,.685),
    ('Red rim',(1.825,2.404,1.51),(.81,1.94,1.295),(1,.071,.026),10.53,.135,.786),
    ('Booklight',(.186,.233,1.367),(.607,2.114,1.146),(.93,.95,1),2.11,.526,.197)]:
    lk=area(name,loc,target,energy,color,size,wide)
    for f,m in [(90,0),(98,.32),(104,1),(109,1),(116,.519),(126,0)]:key(lk.data,'energy',f,energy*m)
for f,d in [(90,.314),(98,.185),(103,.131),(111,.133),(119,.207),(127,.314)]:
    key(sc.render,'motion_blur_shutter',f,d)

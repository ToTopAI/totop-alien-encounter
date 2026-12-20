import bpy,collections
d=bpy.data;s=bpy.context.scene
def fp(p):return [round(x,4) for x in p]
s.frame_set(106);c=s.camera
for x in d.objects:
    if x.name.startswith(('Scapular rim','Red rim','Red edge','Booklight','Red spill','05 Emergency','04 Luminaire','Baffle bounce','BalLast')) and -4<x.location.y<7 or x.name in ('Splay / airborne droplets','E / cranial hinge'):
        print('source',x.name,fp(x.location),x.parent and x.parent.name)
for k in d.collections:
    print('grp',k.name,len(k.objects))
print('cam keys',len(c.data.animation_data.action.layers))
print('scene keys',len(s.animation_data.action.layers))
for o in s.animation_data.action.layers[0].strips[0].channelbags[0].fcurves:
    print(o.data_path,len(o.keyframe_points))
for o in c.data.animation_data.action.layers[0].strips[0].channelbags[0].fcurves:
    print(o.data_path,len(o.keyframe_points))
for x in d.objects:
    if x.parent==d.objects.get('SUTURE / macro station') and x.name in ('01 / vault','05 / resonating cavity','04 / gingiva','02 / recurved edge','03 / jawline'):
        print(x.name,len(x.data.vertices),len(x.data.polygons))
for x in d.materials:
    if x.name.startswith(('Eidolon','SUTURE','EVA','Spray','Bilge','Haze')):print('Mat',x.name)
for f in [35,80,106,111,120,145,190,201,211,216,220,234]:
    s.frame_set(f)
    print('time',f,fp(c.location),c.data.dof.focus_distance,c.data.dof.aperture_fstop,s.render.motion_blur_shutter,fp(d.objects['LURE / throw'].location))


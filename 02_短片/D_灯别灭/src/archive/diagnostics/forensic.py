import bpy as b,mathutils
D=b.data;C=b.context;sc=C.scene;cam=sc.camera
for f in [161,211,219,234]:
    sc.frame_set(f)
    ctx=C.evaluated_depsgraph_get()
    q=cam.matrix_world.to_quaternion();o=cam.location
    w=cam.data.sensor_height/cam.data.lens
    def test(u,v):
        d=q@mathutils.Vector(((u-.5)*w*.5625,(.5-v)*w,-1))
        yes,hit,_,face,ob,m=sc.ray_cast(ctx,o,d)
        if not yes:return 'none'
        x=ob.evaluated_get(ctx);idx=x.data.polygons[face].material_index if x.type=='MESH' and face>=0 and face<len(x.data.polygons) else 0
        return ob.name+' '+str(tuple(round(c,3) for c in hit))+' '+(x.material_slots[idx].material.name if len(x.material_slots)>idx else 'empty')
    print('POSE',f,flush=True)
    for v in ([.76,.8,.84,.88,.92,.96] if f==161 else [.01,.1,.27,.51,.525,.535,.548,.57,.61,.99]):
        print('RAY',v,*[test(u,v) for u in ([.18,.245,.31] if f==161 else [.53,.565,.607])],flush=True)


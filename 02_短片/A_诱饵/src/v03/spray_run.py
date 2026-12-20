"""Deck contacts in the crossing. Thin gravity waves and small ballistic spray."""
def spray03():
    film,fs=base('Bilge water / specular',(.016,.027,.035),.24,.136,.35,.087)
    fs.inputs['Transmission Weight'].default_value=.31
    fs.inputs['IOR'].default_value=1.332
    spray,sp=base('Spray / specular',(.157,.297,.434),.24,.076,.64,.047,em=(.21,.445,.68),strength=.131)
    sp.inputs['Transmission Weight'].default_value=.39
    sp.inputs['IOR'].default_value=1.331
    foam=mat('Spray / scatter',(.24,.38,.485),.13,.156,.35,.143,em=(.398,.539,.631),strength=.547)
    salt=mat('Spray / fine scatter',(.53,.63,.706),.12,.185,.56,.096,em=(.674,.793,.905),strength=.961)
    rr=random.Random(31415)
    rand=rr.uniform
    specs=[];idx=[];faces=[]
    # one combined mesh with sparse sampled ballistic paths
    base_shape=np.array([[0,0,1],[.81,0,.19],[0,.83,.25],[-.85,0,.16],[0,-.78,.182],[0,0,-1]],float)
    events=[]
    for i in range(4):
        bone=limb03[i][2][2]; c0=limb03[i][-1]
        for t,h,p0,r0 in pins03[i]:
            if 97<=t<=121:events.append((i,bone,t,h,p0,r0,c0))
    for which,ob,strike,stance,landing,orient,bindc in events:
        for j,rest in enumerate(claw_ends[ob]):
            pt=landing+orient@(rest-bindc)
            for k in range(4):
                a0=rand(0,TAU)
                size=rand(.022,.061)*(1.52 if k==0 else 1.)
                if k==0:size=.0097
                span=rand(2.3,5.9)
                pts=[];radii=[]
                for jj in range(44):
                    t=jj/43;ang=a0+t*span
                    r=size*(1+.056*cos(13*ang)+.086*sin(4*ang))
                    pts.append(pt+V((r*cos(ang),r*sin(ang),.00124+.00145*sin(4*ang+1))))
                    radii.append(.00012+.0026*sin(t*pi)**.6*(.712+.26*sin(17*ang)))
                wave=pipe('Splay / capillary ring',pts,radii,film if k!=0 else spray,creature,ring=1,steps=2)
                # Successive capillary fronts spread away from a planted claw.
                t=strike+size*18
                pose(wave,t-.85,(0,0,-.0068));pose(wave,t,(0,0,.0005))
                pose(wave,t+1.7,(0,0,0));pose(wave,t+5.4,(0,0,-.0063))
            for n in range([108,84,55,69][which]):
                ang=rand(0,TAU)
                az=V((cos(ang),sin(ang),0))
                start=pt+az*rand(.001,.057)
                size=rand(.00039,.00341)*(1.11 if n%27==0 else 1.)
                t0=rand(-.007,.038)+(100-strike)/24.
                vz=rand(.268,1.317)*(2.31 if n%11==0 else 1.)
                v=az*rand(.126,1.374)+UP*vz
                specs.append((tuple(start),tuple(v),t0,size,rand(.8,1.9)))
                idx.extend([int(rr.choices([0,1,2],[.483,.427,.09])[0])]*8)
                l=6*(len(specs)-1)
                for q in range(4):
                    h=l+1+q;g=l+1+(q+1)%4
                    faces.extend([(l,h,g),(l+5,g,h)])
    pos=np.array([e[0] for e in specs])
    vel=np.array([e[1] for e in specs])
    t0=np.array([e[2] for e in specs])
    sz=np.array([e[3] for e in specs]);heights=np.array([e[4] for e in specs])
    def ballistic(f):
        t=t0+(f-100)/24.
        p=pos+vel*t[:,None]
        p[:,2]-=4.905*t*t
        p[:,2]=np.clip(p[:,2],-.049,1.)
        base=base_shape[None,:,:]*sz[:,None,None]
        base[:,:,2]*=heights[:,None]
        return (p[:,None,:]+base).reshape(-1,3).astype(np.float32)
    drops=addmesh('Splay / airborne droplets',ballistic(94),faces,spray,creature)
    drops.data.materials.append(foam);drops.data.materials.append(salt)
    drops.data.polygons.foreach_set('material_index',np.array(idx,dtype=np.int32))
    drops.shape_key_add(name='Touchdown',from_mix=False)
    for f in range(95,135):
        k=drops.shape_key_add(name='Spray %03d'%f,from_mix=False)
        k.data.foreach_set('co',ballistic(f).reshape(-1))
        key(k,'value',f-1,0.);key(k,'value',f,1.)
        if f<134:key(k,'value',f+1,0.)
    # Small drops on the creature are attached to the rigid parts in local space.
    wet_areas=[k for k in creature.children_recursive if k.type=='MESH' and k.name.startswith(('Vault / rostrum','Skull / crown','Near scapula','Cervical sickle','Flexor / radius','Triceps / outer','Ventral costal','Bearing','Triceps','Metacarpal /','Ulna /','Anterior thigh'))]
    for holder in wet_areas:
        parent=holder.parent
        if parent not in pivots:continue
        count=94 if holder.name.startswith(('Skull','Near scapula','Flexor /')) else 18
        vs=[];fs0=[]
        for h in range(count):
            vert=rr.choice(holder.data.vertices)
            v=vert.co;no=vert.normal
            w=rand(.00076,.00322)
            if no.y>.56 or no.z<-.6:continue
            vt=no.orthogonal().normalized();vb=no.cross(vt).normalized()
            start=len(vs)
            vs.append(v+no*(w*.972))
            for jj in range(7):
                th=TAU*jj/7
                vs.append(v+vt*(w*cos(th))+vb*(w*1.31*sin(th))+no*w*.014)
                fs0.append((start,start+1+jj,start+1+(jj+1)%7))
        if vs:addmesh('Surface condensate',vs,fs0,spray,parent)
spray03()


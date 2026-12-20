"""A second, low fan of moving droplets, timed to each foot's deck contact."""
def skim():
    body=db['EIDOLON / motion']
    R=random.Random(94786);rng=R.uniform
    spr=D.materials['Spray / specular'];white=D.materials['Spray / scatter']
    light=D.materials['Spray / fine scatter']
    zfloor=-.00147
    up=V((0,0,1))
    events=[('near • hand',100.9,102,1.28),('far • hand',105.77,106,1.),
            ('near • foot',99.32,101,.65),('far • foot',103.27,105,.74),
            ('near • hand',112.45,113,.9),('near • foot',111.26,112,.83),
            ('far • foot',114.43,116,.64),('far • hand',118.92,120,.7)]
    def getfloor(o):
        ev=o.evaluated_get(C.evaluated_depsgraph_get())
        pos=min((ev.matrix_world@vx.co for vx in ev.data.vertices),key=lambda x:x.z)
        pos.z=zfloor
        return pos
    for limb,start,frame,power in events:
        sc.frame_set(frame)
        bone=db['E / '+limb+' / tarsus']
        pts=[getfloor(oo) for oo in bone.children if oo.name.startswith(('Talon','Spur'))]
        verts=[];faces=[];groups=[]
        specs=[];baseverts=[(0.,0.,-1.),(.85,0.,-.28),(0.,.85,.04),(-.85,0.,-.1),(0.,-.85,.18),(0.,0.,1.)]
        for toe,pt in enumerate(pts):
            # Water displaced by a claw is directional. Each set of six vertices
            # follows the same trajectory. Larger drops are stretched by velocity.
            for k in range(7):
                angle=rng(0,2*pi);w=rng(.01,.038);dx=rng(.57,1.49)
                intensity=rng(.26,1.15)*power
                for j in range(int(17*power)):
                    az=angle+rng(-.45,.45)
                    dr=V((cos(az),sin(az),0.))
                    point=pt+dr*(w+rng(-.005,.014))
                    vel=(dr*dx*rng(.37,1.12)+V((-.153,.055,0)))+up*(rng(.435,2.15)*intensity)
                    size=rng(.00082,.00321)*(1.19 if j%5==0 else 1.)
                    delay=rng(-.019,.042)+.0036*j
                    stretch=rng(.81,1.97)
                    specs.append((list(point),list(vel),size,delay,stretch))
                    old=6*(len(specs)-1)
                    for q in range(4):
                        h=old+1+q;l=old+1+(q+1)%4
                        faces.extend(((old,l,h),(old+5,h,l)))
                    index=R.choices([0,1,2],[.34,.51,.15])[0];groups.extend([index]*8)
            # Split crescents rise above the deck, break up, and recede.
            for k in range(3):
                p0=pt+V((rng(-.008,.008),rng(-.008,.008),.0004))
                ang0=rng(0,2*pi);span=rng(.92,2.65)
                vs=[];fs=[]
                for j in range(23):
                    w=j/22;ang=ang0+span*w
                    d=V((cos(ang),sin(ang),0.))
                    h=.003+power*max(0.,sin(pi*w))**.623*rng(.012,.028)*(.68+.19*sin(6*ang)+.23*cos(14*ang))
                    for r0,z in [(.022,-.0036),(.034,h*.64),(.043,h),(.045,h*1.01),(.046,h*.61),(.039,-.0033)]:
                        vs.append(d*(r0*(.84+sin(8*ang)*.087+.059*cos(11*ang)))+up*z)
                    for m in range(5):
                        if j>0:
                            n=6*(j-1)+m
                            fs.append((n,n+6,n+7,n+1))
                sheet=mesh('Talon / wet crown',vs,fs,body,spr,1)
                sheet.location=p0;t=start+.33*k+rng(.012,.672)
                h=rng(.67,1.23)
                for dv,wd,ht,zz in [(-1.1,.126,.044,-.02),(-.41,.386,.39,-.004),(0.,.614,.924,0.),(1.,1.11,1.,0.),(2.18,1.56,.51,-.0011),(3.8,2.12,.146,-.003),(5.1,2.23,.085,-.013)]:
                    keyshot(sheet,'scale',t+dv,(wd,wd,ht*h))
                    keyshot(sheet,'location',t+dv,p0+up*zz)
        pos=np.array([x[0] for x in specs]);vel=np.array([x[1] for x in specs])
        sizes=np.array([x[2] for x in specs]);offsets=np.array([x[3] for x in specs])
        heights=np.array([x[4] for x in specs]);local=np.array(baseverts)[None,:,:]*sizes[:,None,None]
        local[:,:,2]*=heights[:,None]
        def sim(f):
            t=(f-start)/24.-offsets
            objpos=pos+vel*t[:,None];objpos[:,2]-=4.905*t*t
            objpos[:,2]=np.maximum(objpos[:,2],-.053)
            q=local+objpos[:,None,:]
            return q.reshape(-1,3).astype('float32')
        f0=int(start)-2;f1=f0+22
        drops=mesh('Contact fan / '+limb,sim(f0),faces,body,spr)
        drops.data.materials.append(white);drops.data.materials.append(light)
        drops.data.polygons.foreach_set('material_index',np.array(groups,dtype=np.int32))
        drops.shape_key_add(name='Before contact',from_mix=False)
        for f in range(f0+1,f1+1):
            k=drops.shape_key_add(name='T%03d'%f,from_mix=False)
            k.data.foreach_set('co',sim(f).ravel())
            for df,val in [(-1,0.),(0,1.),(1,0.)]:keyshot(k,'value',f+df,val)
skim()


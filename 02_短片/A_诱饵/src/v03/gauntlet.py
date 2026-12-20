"""Left EVA work glove, millimetres. Four dorsal panels, articulated continuous
phalanges, an opposable padded thumb, thumb saddle and a separately aimed forearm."""
def mm(p):return V(p)*.001
def leather03(name,shade=1.,weave=False):
    m,b=base(name,(.035,.031,.026),.025,.394,.168,.153)
    p=node(m,'TexCoord',-1680,280).outputs['Object']
    n=noise(m,88.,5.3,.67,.24,vec=p)
    g=noise(m,531,3.4,.68,.14,vec=p,y=370)
    a=noise(m,1247,2.2,.61,.17,vec=p,y=560)
    val=mathnode(m,'ADD',mathnode(m,'MULTIPLY',n,.51),mathnode(m,'MULTIPLY',g,.49))
    cols=[(.22,(.002,.0028,.0035)),(.43,(.0125,.0135,.0145)),(.56,(.024,.021,.019)),(.654,(.086,.063,.044)),(.754,(.24,.16,.094))]
    feed(m,ramp(m,val,[(x,tuple(q*shade for q in c)) for x,c in cols]),b.inputs['Base Color'])
    feed(m,ramp(m,g,[(.21,.22),(.53,.351),(.76,.54)]),b.inputs['Roughness'])
    z=bump(m,b,n,.00042,.39)
    if weave:
        waves=[]
        for d in ['X','Z']:
            nd=node(m,'TexWave',-580,420);nd.bands_direction=d
            feed(m,p,nd.inputs[0]);nd.inputs['Scale'].default_value=260.;nd.inputs['Distortion'].default_value=.7
            waves.append(nd.outputs['Fac'])
        z=bump(m,b,mathnode(m,'MULTIPLY',*waves),.00035,.72,z)
    else:
        vo=node(m,'TexVoronoi',-620,-500);vo.feature='DISTANCE_TO_EDGE'
        feed(m,p,vo.inputs['Vector']);vo.inputs['Scale'].default_value=662
        z=bump(m,b,vo.outputs[0],.00021,.33,z)
    z=bump(m,b,g,.00037,.61,z);bump(m,b,a,.00011,.37,z)
    return m
hide03=leather03('EVA / oiled oxhide')
weft03=leather03('EVA / ballistic backing',.53,True)
welt03=leather03('EVA / chafed welts',1.98)
tone03=leather03('EVA / thumb grip',.38)
thread03=mat('EVA / flax',(.183,.108,.051),.05,.51)
brass03=mat('EVA / oxidised fittings',(.129,.097,.054),.72,.32)
def gauss(x,c,k):return exp(-((x-c)/k)**2)
def strap(t):return math.copysign(abs(t)**.766,t)
def make_gauntlet(parent):
    left=obj('PILOT / left hand',parent=parent)
    # on the upturned LEFT palm the thumb is on the screen-left edge.
    # The object origin coincides with the axis of the 110 mm emergency puck.
    keys=[]
    def contact_fit(v,press=0.):
        # Smooth local compression against the puck, including its rubber switch.
        xx=np.array(v,dtype=float)*1000.
        for radius,lo,hi,dx,rounding in [(54.85,-13.24,13.24,0.,.37),(17.4,-18.84+2.*press,-12.,8.,.3)]:
            X,Y,Z=xx.T
            r=np.maximum(.001,np.hypot(X-dx,Z))
            center=(lo+hi)*.5
            dr=r-radius+rounding;dh=np.maximum(lo-Y,Y-hi)+rounding
            sdist=np.hypot(np.maximum(0,dr),np.maximum(0,dh))+np.minimum(0,np.maximum(dr,dh))-rounding
            # rounded corner normal, with a compliant pad instead of an abrupt fold
            ax=np.maximum(.0001,dr+.465);ay=np.maximum(.0001,dh+.465)
            deep=np.maximum(dr,dh)<.09
            ax[deep]=np.exp(.805*(dr[deep]-dh[deep]))
            ay[deep]=1.
            norm=np.hypot(ax,ay)
            margin=.184+(1.285 if radius>50 else .23)*np.exp(-((dr-dh)/6.55)**2)
            fix=np.logaddexp(0.,(margin-sdist)*1.832)/1.832
            fix+=np.exp(-((dr-dh)/3.8)**2)*np.minimum(fix*.928,1.461)
            xx[:,0]+=fix*ax/norm*((X-dx)/r)
            xx[:,1]+=fix*ay/norm*np.sign(Y-center)
            xx[:,2]+=fix*ax/norm*(Z/r)
        return np.ascontiguousarray(xx*.001,dtype=np.float32)
    def deform(o,states):
        o.shape_key_add(name='Hold',from_mix=False)
        dest=[]
        for n,pts in zip(('Trigger','Let go','Underhand','Run','Recovery'),states):
            k=o.shape_key_add(name=n,from_mix=False)
            co=np.array(pts,dtype=np.float32).reshape(-1)
            assert len(co)==3*len(k.data)
            k.data.foreach_set('co',co)
            dest.append(k)
        keys.append(dest)
    palm=[(-132,-23,39,34,26),(-104,-21,40,35,28),(-88,-19,42,37,27),(-74,-14,42,41,26.3),(-60,-11,41.9,47,26),(-44,-8,42.5,51.5,25.3),(-20,-6,42,53.2,24),(-8,-4,42,54,23),(3,-3,42,52,22),(10,-6,42,47,19),(16,-12,42,34,13),(20,-15,41,21,4)]
    pa=[]
    for j,(z,x,y,u,w) in enumerate(palm):
        row=[]
        for i in range(60):
            th=TAU*i/60
            v=1+.018*sin(6*th+j*.83)+.011*cos(9*th-.64*j)
            row.append(mm((x+u*strap(cos(th))*v,y+w*strap(sin(th))*v,z+1.6*sin(th*3+j*.52))))
        pa.append(row)
    grid('EVA / metacarpal glove',pa,hide03,left,subd=2)
    def cord(n,pts,r,m=thread03,p=left):
        return pipe(n,[mm(v) for v in pts],[f*.001 for f in r] if isinstance(r,list) else r*.001,m,p,ring=2,steps=4)
    # Shaped palm chamois overlays and pre-bent creases, avoiding the back of the prop.
    for j in range(4):
        z=-23-5.8*j
        cord('EVA / grip fold',[(-43,24.5,z+9),(-32,17.6,z+2),(-11,17.2,z-2),(10,18.1,z+1),(32,20.3,z+5),(43,28,z+4)],[.19,.88,1.15,1.22,.83,.18],tone03)
    for side in [-1,1]:
        p=[(x+side*u*.905,y-.708*w,z) for z,x,y,u,w in palm[2:-1]]
        cord('EVA / key welt',p,1.74,welt03)
        for j in range(len(p)-1):
            a0=V(p[j]);d=V(p[j+1])-a0
            for t in (.1,.58):
                cord('EVA / key stitch',[a0+t*d+V((0,-1.5,0)),a0+(t+.24)*d+V((0,-1.5,0))],.39)
    # grip, trigger and open poses described by anatomical sections. Each finger has
    # a single surface from the interdigital web to the rolled nail cap.
    closed=[
      [(-41,43,-10),(-47,40,9),(-51,32,27),(-51,16,43),(-48,0,51),(-40,-15,53),(-31,-24,49),(-26,-26,46)],
      [(-17,43,-3),(-17,42,21),(-14,39,46),(-11,26,61),(-7,8,67),(-4,-10,66),(.5,-20,61),(2,-23,57)],
      [(11,44,-7),(14,43,17),(19,36,39),(24,24,54),(26,7,60),(29,-9,56),(30,-21,50),(30,-24,44)],
      [(34,42,-15),(42,40,3),(50,33,18),(55,19,28),(56,4,29),(54,-11,29),(50,-21,26),(45,-26,23)],
      [(-43,33,-56),(-59,23,-54),(-64,2,-52),(-60,-16,-48),(-49,-31,-43),(-29,-40,-32),(-12,-43,-16),(3,-42,-4)]]
    # Curled against the fabric during the run, fingers follow staggered arcs.
    origins=[V(v[0]) for v in closed]
    def fingers_open(i,mode):
        if i==4:
            return {
             'out':[(-40,33,-56),(-54,24,-51),(-68,17,-41),(-81,12,-31),(-94,10,-21),(-104,9,-5),(-111,6,9),(-117,2,21)],
             'launch':[(-43,33,-56),(-59,24,-53),(-73,17,-42),(-85,12,-31),(-97,10,-21),(-106,9,-5),(-113,6,9),(-118,2,21)],
             'free':[(-40,33,-56),(-55,21,-53),(-62,4,-49),(-73,-11,-45),(-83,-18,-33),(-89,-20,-21),(-88,-20,-6),(-85,-22,7)],
             'run':[(-40,33,-56),(-54,22,-47),(-60,4,-32),(-58,-13,-20),(-49,-26,-14),(-32,-34,-4),(-16,-35,2),(-3,-34,4)],
             'curl':[(-40,33,-56),(-54,23,-51),(-65,12,-41),(-75,2,-29),(-78,-6,-14),(-78,-10,0),(-77,-14,15),(-71,-18,26)]
            }[mode]
        conf={'out':([.046,.124,.16,.259],[.096,.182,.28,.38],[.115,.226,.34,.466]),
              'free':([.141,.145,.213,.352],[.426,.35,.43,.54],[.326,.37,.46,.54]),
              'run':([.957,1.024,1.13,1.25],[1.48,1.535,1.514,1.38],[.853,.924,.912,.79]),
              'curl':([.164,.26,.392,.64],[.471,.623,.791,.849],[.532,.62,.703,.807])}
        if mode=='launch':conf['launch']=([-.035,-.037,-.046,-.033],[.029,.047,.049,.058],[.074,.088,.104,.129])
        ca,cb,cc=conf[mode]
        lens=[[46,28,23],[49,32,25],[45,30,24],[37,24,21]][i]
        dirs=[ca[i],ca[i]+cb[i],ca[i]+cb[i]+cc[i]]
        yaw=[-.168,-.035,.11,.266][i]*{'out':1.,'free':1.38,'run':.02,'curl':.48,'launch':1.06}[mode]
        v=origins[i].copy()
        dst=[v.copy()]
        for j,items in enumerate([[.171,.43,.399],[.611,.389],[.55,.45]]):
            d=dirs[j]
            vec=V((sin(yaw)*cos(d),-sin(d),cos(yaw)*cos(d)))
            for f in items:
                v=v+vec*(f*lens[j])
                dst.append(v.copy())
        return dst
    # continuous cross sections, pressed knuckle folds and double stitched panels
    def digit(i,points):
        thumb=i==4
        pts=[mm(v) for v in points]
        R=[14.1,14.8,13.77,12.,18.9][i]*.001
        M=44;N=36
        rows=[];hints=[];verts=[];faces=[];mats=[]
        def quad(a,b,c,d,m):faces.append((a,b,c,d));mats.append(m)
        extra=[(.187,.985),(.394,.914),(.626,.761),(.814,.536),(.92,.323),(.983,.073)]
        prev=None
        for j in range(M+1+len(extra)):
            q=min(j/M,1.)
            o=cat(pts,q)
            T=(cat(pts,min(1,q+.015))-cat(pts,max(0,q-.015))).normalized()
            if j==0:
                prev=V((0,0,1)) if thumb else V((1,0,0))
            U=(prev-T*prev.dot(T)).normalized();prev=U
            W=T.cross(U).normalized()
            rr=(1.136-.306*q+.063*gauss(q,.406,.071)+.074*gauss(q,.715,.05)+.057*gauss(q,.943,.08)) if not thumb else (1.398-.612*q+.109*gauss(q,.51,.061)+.05*gauss(q,.937,.14))
            for v in ([.38,.698] if not thumb else [.47,.716]):
                rr+=.034*sin((q-v)*197)*gauss(q,v,.071)
            if j>M:
                d,k=extra[j-M-1]
                o=o+T*R*d*.87;rr*=k
            row=[]
            for t in range(N):
                a=t*TAU/N
                fold=(.028*cos(5*a+j*.41)+.017*sin(a*7+j*.57)+.015*cos(a*2-j*.79))
                inside=max(0,-sin(a))
                fold+=.091*inside*sin(q*105+a*1.4)*gauss(q,.625,.12)
                factor=R*rr*(1+fold)
                pos=o+(U*superpow(cos(a),.854)*1.012+W*superpow(sin(a),.843)*.916)*factor
                row.append(pos)
            rows.append(row)
            hints.append((o,U,W))
        for j,row in enumerate(rows):
            verts.extend(row)
            if j>0:
                for t in range(N):
                    m=0
                    if 3<=t<15 and (7<j<17 or 19<j<30 or 34<j<46):m=1
                    if 21<t<32 and (8<j<16 or 21<j<28 or 36<j<45):m=4
                    if t in (1,16,19,34):m=2
                    a=(j-1)*N+t;b=(j-1)*N+(t+1)%N
                    quad(a,b,b+N,a+N,m)
        faces+=[tuple(range(N-1,-1,-1)),tuple(range(len(verts)-N,len(verts)))];mats+=[0,0]
        # Flat seams are fitted directly onto the animated skin rather than floating.
        def braid(j0,j1,t,r,m):
            start=len(verts)
            for j in range(j0,j1+1):
                p=rows[j][t%N];n=(p-hints[j][0]).normalized()
                R0=(rows[j][(t+1)%N]-rows[j][(t-1)%N]).normalized()
                amp=r*.001
                verts.extend([p+n*(.00014+amp*sin(k*pi/4))+R0*(amp*cos(k*pi/4)) for k in range(5)])
                if j>j0:
                    first=start+5*(j-j0-1)
                    for k in range(4):
                        a=first+k;quad(a,a+5,a+6,a+1,m)
        for t in (2,16,20,34):
            braid(3,45,t,.66,2)
            for jj in range(5,43,3):
                braid(jj,jj+1,t+(1 if t in (2,20) else -1),.36,3)
        return verts,faces,mats
    for i in range(5):
        rest=closed[i]
        trigger=[V(p) for p in rest]
        if i==4:
            for j,p in enumerate(trigger):
                t=smooth((j-2)/5)
                trigger[j]=p+V((3.8,8.47,3.6))*t
        shapes=[digit(i,rest),digit(i,trigger)]
        for state in ['free','out','run','curl']:shapes.append(digit(i,fingers_open(i,state)))
        for jj in range(3):
            verts0,ff,mm0=shapes[jj]
            shapes[jj]=contact_fit(verts0,float(jj==1)),ff,mm0
        verts,faces,mats=shapes[0]
        finger=addmesh('EVA / '+['index','middle','ring','little','opposed thumb'][i],verts,faces,hide03,left)
        for m in [weft03,welt03,thread03,tone03]:finger.data.materials.append(m)
        finger.data.polygons.foreach_set('material_index',np.asarray(mats,dtype=np.int32))
        deform(finger,[a[0] for a in shapes[1:]])
        # Maintain near full extension through the first part of follow-through.
        flick=digit(i,fingers_open(i,'launch'))[0]
        ext=finger.shape_key_add(name='Roll under rim',from_mix=False)
        ext.data.foreach_set('co',np.array(verts+np.array(flick)-np.array(shapes[3][0]),dtype=np.float32).ravel())
        for ff,w in [(87,0.),(88,.102*.581),(89,1.),(90,.943),(91,.601),(92,.188),(93,0.)]:key(ext,'value',ff,w)
        # Uncurl around the hard rim, not straight across its diameter.
        clearance={85:np.zeros_like(verts),89:np.zeros_like(verts)}
        def unroll(fk):
            t=lerpkeys(fk,[(85,0.),(87,.235),(88,.581),(89,1.)])
            u=lerpkeys(fk,[(87,0.),(88,.102),(89,1.)])
            x=(1-t)*(.56*np.array(verts)+.44*np.array(shapes[1][0]))+(1-u)*t*np.array(shapes[2][0])+u*t*np.array(shapes[3][0])
            if fk==88:x+=.102*.581*(np.array(flick)-np.array(shapes[3][0]))
            if fk==89:x=np.array(flick)
            return x
        for fk in (86,87,88):
            x=unroll(fk)
            fix=contact_fit(x,.44)-x
            clearance[fk]=fix
            corr=finger.shape_key_add(name='Release clearance %d'%fk,from_mix=False)
            corr.data.foreach_set('co',np.array(verts+fix,dtype=np.float32).ravel())
            for ff,w in [(fk-1,0.),(fk,1.),(fk+1,0.)]:key(corr,'value',ff,w)
        for fk in range(85,89):
            point=.5*(unroll(fk)+clearance[fk]+unroll(fk+1)+clearance[fk+1])
            delta=contact_fit(point,.44)-point
            if np.max(abs(delta))<.0001:continue
            k=finger.shape_key_add(name='Release half %d'%fk,from_mix=False)
            k.data.foreach_set('co',np.array(verts+delta,dtype=np.float32).ravel())
            for ff,w in [(fk,0.),(fk+.5,1.),(fk+1,0.)]:key(k,'value',ff,w)
        if i==3:
            # The little finger rolls toward the outside of the puck before it opens.
            clear=verts.copy()
            blend=np.clip((verts[:,2]+.006)/.024,0.,1.)
            clear[:,0]+=.0038*blend;clear[:,2]+=.0014*blend
            k=finger.shape_key_add(name='Rim / little finger',from_mix=False)
            k.data.foreach_set('co',np.array(clear,dtype=np.float32).ravel())
            for ff,w in [(88.,0.),(88.125,1.),(88.25,.56),(88.5,0.)]:key(k,'value',ff,w)
        sub(finger,1)

    # The cuff follows the forearm rather than continuing the palm in a straight line.
    fore=obj('EVA / forearm',parent=left,loc=mm((-22,41,-88)))
    fore.rotation_mode='QUATERNION'
    torso=[(-527,92,86),(-411,85,78),(-327,79,74),(-273,74,74),(-244,72,73),(-231,73,75),(-223,68,69),(-211,69,71),(-204,76,76),(-197,72,70),(-192,66,69),(-186,64,63),(-179,69,65),(-174,71,70),(-165,65,66),(-154,64,61),(-122,57,58),(-108,53,51),(-88,52,47),(-60,44,42),(-30,42,40),(8,39,35),(22,35,30)]
    def cuff_surf(z,w,h,t,j,rough=1.):
        r=1+rough*(.027*sin(t*5+j*.617)+.016*sin(t*11-j*.306)+.013*cos(3*t+j*.292))
        return mm((w*cos(t)*r,h*sin(t)*r,z+rough*(3.73*sin(2*t+j*.291)+1.21*cos(t*4-j*.24))))
    def panel(n,knots,material,k=1.,subdiv=1):
        rows=[[cuff_surf(z,w,h,TAU*a/64,j,k) for a in range(64)] for j,(z,w,h) in enumerate(knots)]
        return grid(n,rows,material,fore,subd=subdiv)
    panel('EVA / insulated twill',torso,weft03,1.47)
    panel('EVA / storm gauntlet',[(-151,63,63),(-146,69,67),(-138,70,65),(-124,66,64),(-103,62,60),(-76,59,56),(-58,55,54),(-38,49,50),(-24,48,46),(-11,49,44),(-2,47,43),(7,44,39),(21,41,37),(25,38,31)],hide03,.799)
    panel('EVA / ochre hazard strip',[(-128,64,63),(-126,67,66),(-122,68,66),(-99,64,63),(-89,62.5,61),(-86,60,59)],yell,.646)
    for z0,u,v,rad0,ma in [(-144,68,67,2.7,welt03),(-130,68,66,1.6,thread),(-123,68,66,.74,seam),(-91,63,62,.86,seam),(-84,63,60,1.37,welt03),(-62,57,55,1.94,thread),(-13,49,45,2.83,tone03),(9,45,41,1.55,thread)]:
        pp=[cuff_surf(z0,u,v,TAU*i/62,1.5,.58) for i in range(62)]
        pipe('EVA / stitched piping',pp,rad0*.001,ma,fore,closed=True,ring=2,steps=3)
    panel('EVA / wrist strap',[(-62,57,54),(-58,59,57),(-54,59,57),(-31,54,52),(-28,53,51),(-25,49,47)],weft03,.44)
    for z0,r0 in [(-56,59),(-31,54)]:
        for i in range(41):
            t=i*TAU/41
            pipe('Strap / saddle stitch',[cuff_surf(z0,r0+1,r0-1,t+u*.112,1,.424) for u in (0,.52,1)],.00062,thread03,fore,ring=1,steps=1)
    box('Strap / clasp',(0,-.055,-.041),(.032,.007,.031),tone03,.0035,fore)
    for x0 in [-.013,.013]:box('Strap / rolled edge',(x0,-.059,-.041),(.004,.004,.029),brass03,.00135,fore)
    for z0 in [-.027,-.055]:box('Strap / gate',(0,-.059,z0),(.029,.004,.005),brass03,.00149,fore)
    box('Strap / cinch',(0,-.061,-.041),(.021,.003,.023),hide03,.001,fore)
    for j in range(3):box('Strap / tooth',(0,-.0623,-.048+j*.006),(.013,.002,.0026),weft03,.00073,fore)
    def control(f,spread,press,grip):
        if a.stage=='prop':
            weights=(press*(1-spread)*(1-grip),0.,spread,grip,0.)
        elif f<=56:
            weights=(0.,0.,0.,1.,0.)
        else:
            free=lerpkeys(f,[(85,0.),(87,.235),(88,.581),(89,1.)])
            out=lerpkeys(f,[(87,0.),(88,.102),(89,1.)])
            curl=lerpkeys(f,[(93,0.),(98,.356),(104,.927),(111,1.)])
            weights=(clamp(press)*(1.-free),(1-out)*free,out*(1.-curl),0.,out*curl)
        for K in keys:
            for w,s0 in zip(weights,K):
                if f in (0,1,2,3,4,54,56,57,63,65,111,112) or 66<=f<=110:
                    key(s0,'value',f,w)
        pos=left.location;qu=left.rotation_quaternion
        wrist=pos+qu@fore.location
        # Position is in the head's moving space. The wrist is allowed to roll, but
        # the sleeve always points toward the left elbow below the lens.
        t=smooth((f-84)/9.)*(1-smooth((f-103)/16.))
        if f<=55:
            elbow=V((-.286,.035,-.429))
        else:
            elbow=V((-.199-.034*t,.086+.047*t,-.337-.054*t))
        down=V((0,0,-1))
        sleeve=down.rotation_difference((elbow-wrist).normalized())
        twist=Q((0,0,1),-.31-.324*t+.094*sin(f*.256) if f>55 else -.673)
        pose(fore,f,rot=qu.inverted()@sleeve@twist)
    return left,control

"""Fit bone pairs at rest. At run time, rotational two-bone IK has no scale."""
def bind_axis(b,oldaxis,newaxis):
    # Rest mesh correction, baked before skinning. Preserve transverse dimensions.
    a=oldaxis.normalized()
    ratio=newaxis.length/oldaxis.length
    M=oldaxis.rotation_difference(newaxis).to_matrix()@Matrix.Identity(3)
    stretch=Matrix.Identity(3)
    for i in range(3):
        for k in range(3):
            stretch[i][k]+=(ratio-1)*a[i]*a[k]
    T=(M@stretch).to_4x4()
    for ob in list(b.children):
        ob.data.transform(ob.matrix_basis.inverted()@T@ob.matrix_basis)
def solve03(A,C,L,H,pole):
    d=C-A;dl=d.length;d.normalize()
    if dl>L+H+.0001 or dl<abs(L-H)-.0001:
        raise ValueError(('reach',dl,L,H))
    v=pole-d*d.dot(pole);v.normalize()
    r=(L*L-H*H+dl*dl)/(2*dl)
    return A+d*r+v*sqrt(max(0.,L*L-r*r))
def refit(i,B0,C0):
    side,kind,bones,a0,b0,c0=limb03[i]
    bind_axis(bones[0],b0-a0,B0-a0)
    bind_axis(bones[1],c0-b0,C0-B0)
    for ob,orig in zip(bones,[a0,B0,C0]):
        ob.location=orig
        pivots[ob]=orig.copy()
    limb03[i]=(side,kind,bones,a0,B0,C0)
na,nb,nc=limb03[0][-3:]
fa,fb,fc=limb03[1][-3:]
newB=fa+V((.356,.294,-.403)).normalized()*(nb-na).length
newC=V((newB.x+.107,newB.y-sqrt((nc-nb).length_squared-.107**2-(newB.z-fc.z)**2),fc.z))
refit(1,newB,newC)
ta,tb,tc=limb03[2][-3:]
fa,fb,fc=limb03[3][-3:]
newB=solve03(ta,tc,(fa-fb).length,(fc-fb).length,tb-ta+V((.031,-.085,.12)))
refit(2,newB,tc)
# Fine layered corneous underfolds spanning the joint line.
for side,kind,bones,A,B0,C0 in limb03:
    hum,fore,digit=bones
    axis0=(B0-A).normalized();axis1=(C0-B0).normalized()
    radial=axis0.cross(axis1).normalized()
    for i in range(5):
        q=i/4-.5
        a0=radial*(q*.089)
        v=(axis0-axis1).normalized()
        p=B0+a0*.935
        carve('Epicondyle / ligament',[p-.139*axis0,p-axis0*.059+v*.048,p+v*.072,p+.063*axis1+v*.031,p+.142*axis1],[.001,.017,.023,.012,.001],fascia if i%2 else lacquer,fore,N=11)
    if kind=='hand':
        for i in range(8):
            u=i/7
            ang=TAU*u
            v=(radial*cos(ang)+axis1.cross(radial)*sin(ang)).normalized()
            p=C0+v*.049
            carve('Carpal fold',[C0-axis1*.148+v*.046,p-axis1*.064,p+v*.023,p+axis1*.037+v*.011,p+axis1*.096],[.0007,.012,.019,.014,.001],fascia if i%3==2 else lacquer,fore,N=12)
# Calculate the actual floor contacts from subdivided claws only.
co.view_layer.update()
claw_ends={}
for side,kind,bones,A,B0,C0 in limb03:
    ob=bones[2];claw_ends[ob]=[]
    for child in ob.children:
        if not child.name.startswith(('Talon','Spur')):continue
        ev=child.evaluated_get(co.evaluated_depsgraph_get())
        coords=[child.matrix_basis@p.co+C0 for p in ev.data.vertices]
        p=min(coords,key=lambda v:v.z)
        fix=-.00144-p.z
        # Anchor the tip and smoothly taper the correction over its last rings.
        if abs(fix)>.00007:
            for vert in child.data.vertices:
                v=vert.co
                v.z+=fix*smooth(1.-max(0.,v.z+C0.z-p.z)/.036)
            child.data.update()
        claw_ends[ob].append(V((p.x,p.y,-.00144)))
    print('CONTACT',side,kind,'pivots',len(claw_ends[ob]),round((A-B0).length,5),round((B0-C0).length,5))


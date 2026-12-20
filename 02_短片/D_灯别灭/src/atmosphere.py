group('17 • Redress / bulkhead and services')
# A glover's thermoplastic rubbing strip runs along the inside flange
railskin=worn('D / sacrificial panel',(.028,.035,.044),.428,.318,.098,.00115,47,.76)
railraw=worn('D / exposed edges',(.168,.173,.172),.743,.293,.083,.00079,49,.66)
box('Jamb / rub plate',(-1.534,.801,1.599),(.023,.219,.501),railskin,.009)
box('Jamb / flange',(-1.639,.692,1.599),(.232,.017,.502),railskin,.006)
for z in [1.368,1.831]:
    box('Jamb / steel key',(-1.522,.797,z),(.006,.213,.014),railraw,.0023)
    for y in [.735,.866]:
        box('Jamb / fastener',(-1.518,y,z),(.006,.016,.017),railraw,.002)
for i in range(3):
    box('Jamb / insert',(-1.521,.859-.051*i,1.867),(.007,.012,.024),railraw,.001,None,(.39,0,0))
for j in range(8):
    box('Jamb / casting',(-1.525,.79,1.421+.051*j),(.009,.16,.009),railskin,.002)
# Stamped freight units. Keep the hero's original 07 and stencil different IDs on the far returns.
def textplate(n,t,loc,h,m,par):
    a=D.curves.new(n,'FONT');a.body=t;a.align_x='CENTER';a.align_y='CENTER';a.size=h;a.extrude=.0008
    x=obj(n,a,par,loc);x.rotation_euler.x=pi*.5;a.materials.append(m)
for j in [8,9,10,11,12,13,14,15,16,17,18]:
    c=db[f'07 Cargo.{j:03d}']
    box('Freight / serial plate',(.259,-.467,.468),(.341,.013,.229),railskin,.004,c)
    textplate('Freight / serial',str(19+j),(.251,-.475,.474),.186,ma['Marking / 04'],c)
# Layer the conduit so the viewer initially mistakes the last shape for another service line.
for k in range(5):
    o=k*.047
    coords=[(-1.562,-2.836+o,2.676),(-1.544,-2.795+o,2.323),(-1.533+.033*k,-2.767+o,1.94),
            (-1.478+.02*k,-2.755+o,1.475),(-1.471+.026*k,-2.839+o,1.132),
            (-1.465+.03*k,-3.084+.021*k,.966+.071*k),(-1.552,-3.344,.99+.087*k),(-1.645,-3.701,1.215+.106*k)]
    pipe('Power / bent cabling',coords,[.021,.018,.017,.018,.017][k],rubber if k!=1 else carbon)
    for j in range(2):
        z=2.339-j*.099
        pipe('Power / crimp',[(-1.544,-2.795+o,z),(-1.541,-2.794+o,z+.043)],.0241,railraw if j else rubber)
box('Power / connector',(-1.575,-2.703,2.454),(.16,.363,.236),railskin,.023)
box('Power / locking plate',(-1.483,-2.703,2.461),(.047,.32,.146),railraw,.01)

# The onward patrol route is clear through the darkness.
for j,p in {12:(-.984,15.97,.001),13:(1.013,16.242,.001),14:(1.069,14.979,.002),15:(-.986,15.963,1.071),16:(-1.119,11.89,.002)}.items():
    x=db[f'07 Cargo.{j:03d}'];x.location=p

# Minute motes in the air are lit from the reflector. They travel with the ventilation, not the lens.
def fines():
    rng=random.Random(5723);U=rng.uniform
    mat0=metal('D / airborne grit',(.202,.19,.177),.127,.572,.08)
    for k in range(4):
        v=[];fs=[]
        for i in range(792):
            h=U(.195,2.72)
            x=U(-1.532,1.534);y=U(-4.56,6.7)
            a=V((x,y,h));r0=.00013+.000617*rng.random()**6
            if rng.random()<.021:r0*=1.72
            d=V((U(-.61,.61),U(-.868,.927),U(.341,.92))).normalized()*r0
            e=V((.172,-1,.274)).cross(d).normalized()*U(.271,.91)*r0
            w=e.cross(d).normalized()*r0*.362
            start=len(v);v.extend((a+d,a+e,a-d,a-e,a-w,a+w))
            for j in range(4):
                fs.append((start+j,start+(j+1)%4,start+5));fs.append((start+(j+1)%4,start+j,start+4))
        o=mesh(f'Ventilation / suspended dust {k}',v,fs,mat0)
        o.visible_shadow=False
        drift=V((U(-.04,.04),U(.014,.071),U(-.037,.004)))
        for f in range(0,244,3):pose(o,f,drift*(f/24.)+V((.037*sin(f*.026+k*2),.055*sin(f*.02+k*3),.037*sin(.047*f+k*1.52))))
fines()


"""The skull is bilateral in its own frame. Symmetric orbital crests, mandible,
gill supports and half-elliptical dental arches share a single forward axis."""
tip0=at(883,663,2.054)
FW=V((.70,-.714,0)).normalized();LAT=V((-FW.y,FW.x,0));UP=V((0,0,1))
def sn(x,w,h):return tip0+FW*float(x)+LAT*float(w)+UP*float(h)
def headform(n,rows,matr,weights=None,mapuv=None,sd=1):
    P=head
    obj0=grid(n,[[v-pivots[P] for v in row] for row in rows],matr,P,subd=sd)
    j=len(rows)//2
    k=len(rows[0])//4
    if (rows[j][k+1]-rows[j][k]).cross(rows[j+1][k]-rows[j][k]).dot(rows[j][k]-rows[j][k*3])<0:
        obj0.data.flip_normals()
    uvs=[];scales=[]
    for j,row in enumerate(rows):
        for k,q in enumerate(row):
            x,y=mapuv(j,k,q) if mapuv is not None else uv_at(q)
            uvs.append((x/941,1-y/1672))
            scales.append(weights(j,k,q) if weights else .91)
    uvdata(obj0,uvs,scales)
    return obj0
# Skull tapers down at the front to a small, sharp, double-returned prow.
# Values are in metres along the skull, local half width, dorsal and temporal heights.
vault_sections=[
    (-.809,.016,.557,.533,.519),(-.748,.142,.581,.443,.385),
    (-.628,.218,.564,.384,.31),(-.493,.244,.503,.333,.27),
    (-.37,.251,.449,.265,.194),(-.269,.241,.383,.219,.151),
    (-.187,.218,.336,.154,.098),(-.127,.192,.295,.09,.059),
    (-.088,.168,.243,.055,.025),(-.049,.146,.196,.042,.014),
    (-.022,.117,.158,.031,.015),(.006,.083,.109,.035,.019),
    (.021,.047,.073,.021,.006),(.025,.018,.032,.005,.001),(.024,.002,.004,-.004,-.005)]
ss=[np.array(k) for k in vault_sections]
def vault(q,t):
    x,w,d,v,j=interp(ss,q)
    a=sin(t);b=cos(t);sgn=1 if a>0 else -1
    x-=.009*abs(a)**2*max(b,0)
    w*=1+.005*cos(t*6+q*13)+.0031*sin(t*12+q*6)
    if b>0:
        v0=b**.84
        crest=(.0051*exp(-(a/.065)**2)+.0029*exp(-((abs(a)-.664)/.053)**2)-.0024*exp(-((abs(a)-.696)/.023)**2))
        z=v+v0*(d-v)+(crest+.0046*sin(9*q+a)*b+.002*cos(a*7-16*q))*sin(q*pi)**.6
        z+=.0174*exp(-((abs(a)-.83)/.11)**2)*sin(q*pi)**.6
        z-=.0039*exp(-((q-.272-.074*a*a)/.011)**2)
    else:
        z=v-(-b)**.251*(v-j)
    return sn(x,w*a,z)
GG=96;CC=112
rows=[[vault(j/CC,TAU*i/GG) for i in range(GG)] for j in range(CC+1)]
def vault_uv(j,i,p):
    q=j/CC
    pk=vault(q,-abs(((TAU*i/GG+pi)%(2*pi))-pi))
    x,y=uv_at(pk)
    top=lin(x,[(480,477),(550,481),(599,473),(637,478),(684,486),(744,505),(796,524),(838,548),(866,575),(886,610),(902,645)])
    bot=lin(x,[(480,544),(595,526),(652,553),(717,578),(761,603),(826,639),(863,658),(900,668)])
    return min(890,max(508,x)),min(bot-2.6,max(top+4,y+3))
headform('Skull / crown',rows,oss,lambda j,i,p:.912,vault_uv)
for side in [-1,1]:
    for i in range(3):
        pp=[vault(q,side*(.692+i*.359+.043*sin(q*9))) for q in np.linspace(.11+i*.019,.832-i*.042,28)]
        fil('Keel / filigree',pp,[.00158*sin(k*pi/27)+.00005 for k in range(28)],lacquer,head)
    arc=[vault(q,side*(pi*.5-.012)) for q in np.linspace(.084,.983,40)]
    fil('Vault / folded edge',arc,[.0041*sin(k*pi/39)**.46+.00007 for k in range(40)],lacquer,head)
def muscle(n,pts,rad,matr):
    return carve(n,[sn(*p) for p in pts],rad,matr,head,N=18,sd=1)
# Nuchal mass, rooted in the collar. Aperture remains empty behind the teeth.
def cross(n,sections,ma,weight=.7):
    rows=[]
    for q in np.linspace(0,1,34):
        x,w,mid,r=interp([np.array(s) for s in sections],q)
        row=[]
        for k in range(48):
            t=TAU*k/48
            row.append(sn(x,cos(t)*w,mid+r*sin(t)))
        rows.append(row)
    headform(n,rows,ma,lambda j,i,p:weight if cos(i*TAU/48)<.17 else .16)
cross('Cranium / temporal well',[(-.797,.03,.212,.041),(-.676,.161,.176,.198),(-.508,.207,.171,.209),(-.351,.185,.123,.203),(-.272,.152,.075,.175),(-.208,.151,.031,.133),(-.174,.115,.017,.082),(-.172,.026,.02,.011)],ebony,.78)
cross('Mouth / sublingual fold',[(-.347,.082,-.032,.029),(-.263,.127,-.057,.035),(-.191,.131,-.086,.034),(-.125,.089,-.108,.026),(-.091,.031,-.123,.016)],lining,.66)
for side in [-1,1]:
    def sp(x,l,z):return sn(x,side*l,z)
    for j in range(6):
        u=j/5
        path=[sp(-.574+.123*u,.193,.343-.352*u),sp(-.51+.13*u,.220,.326-.338*u),sp(-.433+.163*u,.213,.245-.25*u),sp(-.327+.131*u,.189,.201-.196*u),sp(-.242+.047*u,.161,.14-.128*u)]
        carve('Classis / lateral strut',path,[.0008,.019,.012,.0064,.0003],fascia if j in (1,3) else vein,head)
    for j in range(7):
        u=j/6;x=-.498+.267*u
        path=[sp(x-.033,.219-.037*u,.327-.14*u),sp(x+.017,.205-.024*u,.215-.075*u),sp(x+.04,.224-.038*u,.172-.082*u),sp(x+.04,.212-.03*u,.098-.04*u),sp(x+.021,.191-.016*u,.041-.036*u),sp(x-.012,.18-.013*u,-.042)]
        carve('Classis / gill ribs',path,[.002,.011,.0078,.006,.012,.0004],vein,head,N=14)
    for j in range(4):
        u=j/3
        fil('Underjaw / filament',[sp(-.473,.143,-.015+u*.033),sp(-.36,.163,-.028+u*.027),sp(-.282,.162,-.056+u*.028),sp(-.192,.131,-.103+u*.026),sp(-.108,.078,-.126+u*.024)], [.002,.0048,.0061,.0046,.0006],fascia,head)
    for j in range(4):
        pts=[]
        for k in range(35):
            t=k*TAU/34
            pts.append(sp(-.19+.036*cos(t)-.002*j,.161+.006*j,.095+.042*sin(t)-.026*cos(t)-.002*j))
        fil('Auditory pit / fluted rim',pts,.0033 if j!=3 else .005,occl if j%2 else lacquer,head)
    node3('Auditory pit / dark canal',sp(-.197,.168,.103),(.034,.028,.043),occl,head,N=26)
    muscle('Adductor / exposure',[(-.362,side*.164,.026),(-.29,side*.166,-.005),(-.204,side*.129,-.085),(-.158,side*.097,-.103)],[.013,.032,.031,.006],lacquer)
    for j in range(6):
        x=-.191+.009*j;w=.124-.003*j
        p0=sp(x,w,.025);p1=sp(x-.005,w+.006,-.021);p2=sp(x-.036,w-.004,-.068)
        fil('Gape / commissure',[p0,p1,p2],[.006,.0036,.007],fascia,head)
def arch(t,lower=False):
    s=sin(t);w=cos(t)
    if lower:return sn(-.274+.192*s,-.132*w,-.046-.087*s**1.77)
    return sn(-.211+.199*s,-.144*w,.057-.068*s**1.94)
for lower in (False,True):
    pts=[arch(t,lower) for t in np.linspace(0.,pi,57)]
    carve('Gums / arch',pts,[.021+.008*(1-sin(t)) for t in np.linspace(0,pi,57)],fascia,head,N=24)
    if lower:
        path=[p-UP*(.016+.009*sin(pi*j/56)**2)-FW*.012 for j,p in enumerate(pts)]
        carve('Mandibular armour',path,[.024+.007*cos(j*.112) for j in range(57)],lacquer,head,N=26)
        fil('Mandibular seam',[v+FW*.019-UP*.004*abs(sin(i*.46)) for i,v in enumerate(path)],.0034,vein,head)
    for i in range(25):
        t=.145+(pi-.29)*(i+.182*sin(i*2.368))/24
        n=1 if lower else -1
        origin=arch(t,lower)+UP*n*.009
        d=FW*sin(t)-LAT*cos(t)
        ht= (.039 if lower else .048)*(.864+.199*sin(i*7.42)+.144*cos(2.59*i))
        tip=origin+UP*ht*n-d*.006
        rad0=.01007+.00211*cos(i*1.567)
        carve('Enamel / hooked short cusp',[origin-UP*n*.006,origin+d*.002+UP*.006*n,origin+d*.0015+UP*.019*n,origin.lerp(tip,.775)+d*.0036,tip],[rad0*.726,rad0,rad0*.721,.0031,.00015],enam,head,N=15)
        if i in (3,6,13,17,22) and not lower:
            end=arch(t,True)
            fil('Saliva / web',[tip,tip.lerp(end,.51)-FW*.002, end],[.00095,.00034,.00079],glass,head)


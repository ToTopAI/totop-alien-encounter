"""Physical beacon, leather glove. Palm local axes X lateral, Y away from palm,
Z along extended fingers. Finger bones share the same curl controls."""
group('06 • Working gear / beacon 31')
rescue=worn('Distress red orange',(.86,.076,.009),.335,.324,.355,8,.00016,.38)
refl=worn('Reflex tape • dirty pearl',(.74,.677,.526),.31,.27,.366,10,.0001,.18)
bumpstop=tissue('Gasket • nibbed',(.0038,.003,.004),(.029,.023,.021),306,.26,.42,.14,.17,936,.00031)
led,ledbs=base('Carrier • red',(.9,.009,.001),.21,.15,.46,.083,em=(1,.002,.0001),strength=7.)
ledhot,hotbs=base('Carrier • core',(.93,.17,.064),.26,.17,.6,.044,em=(1,.165,.032),strength=15)
puck=obj('LURE / throw')
sensor=obj('LURE / case',parent=puck,rot=rx)
# the local +Z surface normal is towards the camera
lathe('Upper bell',v0,[(-.011,.053),(.005,.054),(.008,.0539),(.011,.052),(.013,.0496),(.0132,.046),(.0132,.00004)],rescue,sensor,N=100)
# Use the material atlas from the designed worn prop. Cap and side are separate materials.
scuff,bsf=base('Alarm / face enamel',(.93,.145,.03),.37,.37,.23,.24)
tx=node(scuff,'TexImage',-800,160);tx.image=D.images.load(str(ROOT/'分镜'/'V04_制作参考'/'03_手套与声饵.png'));tx.image.name='Firing plate | oxidized aluminium'
feed(scuff,tx.outputs[0],bsf.inputs['Base Color'])
bump(scuff,bsf,tx.outputs[0],.000147,.33)
faceplate=D.objects['Upper bell'];mesh=faceplate.data;mesh.materials.append(scuff)
uv=mesh.uv_layers.new(name='Enamel')
for poly in mesh.polygons:
    if poly.center.z>.0106:poly.material_index=1
for loop in mesh.loops:
    v=mesh.vertices[loop.vertex_index].co
    uv.data[loop.index].uv=((v.x*4795+316)/tx.image.size[0],1-(285-v.y*4932)/tx.image.size[1])
lathe('Anvil',v0,[(-.013,.001),(-.013,.049),(-.011,.053),(-.004,.054)],rescue,sensor,N=84)
cyl('Ring',v0,.055,.0056,bumpstop,.0015,sensor,N=96)
for h in [.004,-.0044]:tor('Contact trim',(0,0,h),.054,.00082,nickel,sensor,N=86)
# ribbed tip grip
for j in range(50):
    t=j*TAU/50
    box('Scallop',(.0534*cos(t),.0534*sin(t),-.0071),(.0012,.0024,.005),iron,.00027,sensor,(0,0,t),2)
for j in range(5):
    th=pi/2+j*TAU/5
    x=.045*cos(th);y=.045*sin(th)
    cyl('Recess',(x,y,.013),.00368,.0008,bumpstop,.00019,sensor,N=20)
    cyl('Screw',(x,y,.0135),.00293,.00078,iron,.00016,sensor,N=18)
    for th2 in (th,th+pi/2):box('Slot',(x,y,.014),(.00413,.00057,.00015),char,.0,sensor,(0,0,th2))
for x,y,h in []:
    rect('Tape',(x,y,.01342),.00657,h,refl,sensor,(0,0,-.368))
cyl('Bezel',(.008,0,.0138),.0208,.0025,pipeblack,.0011,sensor,N=64)
tor('Integral rim',(.008,0,.0146),.01895,.00178,bumpstop,sensor,N=62)
press=obj('Button',parent=sensor,loc=(.008,0,.016))
cyl('Plunger',v0,.0169,.0041,bumpstop,.00092,press,N=60)
for i in range(8):tor('Sealed boot',(0,0,.0022),.0018+.00182*i,.00061,bumpstop,press,N=48,nr=8)
cyl('Back button',(.008,0,-.013),.0225,.002,iron,.00043,sensor,N=48)
cyl('Tell tale',(0,.033,.01336),.0068,.0012,iron,.0003,sensor,N=32)
tor('Gland',(0,.033,.0141),.00512,.00087,verm,sensor)
ball('Lamp',(0,.033,.0147),(.00496,.00496,.0028),led,sensor)
ball('Carrier',(0,.033,.0154),(.003,.003,.00255),ledhot,sensor)
diode=lamp('LED','POINT',(0,.033,.022),.0025,(1,.01,.0011),.005,p=sensor)
for j in range(5):
    t=j*TAU/5
    cyl('Reverse stud',(.044*cos(t),.044*sin(t),-.0138),.0025,.0007,nickel,p=sensor,N=10)
group('07 • Gauntlet')
leather=tissue('Full grain / soaked',(.00321,.0033,.0039),(.027,.026,.025),118,.22,.49,.119,.394,562,.00088,.63,.177)
bm=leather.node_tree.nodes['Principled BSDF']
n=mathnode(leather,'MULTIPLY',noise(leather,184,5,.66,.22),noise(leather,729,3,.52,.14))
feed(leather,ramp(leather,n,[(.076,(.002,.002,.002)),(.224,(.011,.013,.014)),(.395,(.061,.05,.038)),(.483,(.187,.124,.056))]),bm.inputs['Base Color'])
feed(leather,ramp(leather,n,[(.122,.272),(.31,.47),(.49,.7)]),bm.inputs['Roughness'])
bm.inputs['Coat Weight'].default_value=.26
canvas=tissue('Canvas',(.004,.004,.005),(.030,.032,.031),84,.37,.58,.12,.21,856,.00072,.57,.24)
yell=worn('Glove / faded hazard tape',(.481,.223,.026),.47,.07,.4,9,.0005)
seam=mat('Waxed stitch',(.087,.065,.038),.09,.52)
thread=tissue('Filament',(.009,.006,.004),(.043,.03,.021),71,.234,.43,.12,.2,915,.00021)
blackcord=mat('Nitrile',(.019,.019,.019),.23,.41)
def superpow(x,h):return math.copysign(abs(x)**h,x)
def gl_segment(n,p,start,end,amt,mt=leather,kind=0):
    # contour through the joint rather than isolated spheres
    N=26;rows=[]
    for j,(f,s) in enumerate(zip([-.24,-.14,-.024,.077,.16,.237,.304,.547,.74,.80,.88,.982,1.13,1.21],[.31,.78,.95,1.025,.962,1.044,1.027,1.,.94,.977,.93,.878,.676,.16])):
        row=[]
        for i in range(N):
            a=TAU*i/N
            wave=(1+.04*sin(7*a+j*1.44)+.033*sin(4*a+j*.71))
            x=superpow(cos(a),.89)*amt*s*.963*wave
            y=superpow(sin(a),.91)*amt*s*wave
            row.append((x,y,start+(end-start)*f+.00059*sin(a*3+j*.549)))
        rows.append(row)
    grid(n,rows,mt,p,subd=1)
    for i in [-1,1]:
        pts=[(amt*.95*i*s,amt*.13,start+(end-start)*f) for f,s in [(.028,.99),(.21,1.038),(.46,1.03),(.69,.987),(.95,.906)]]
        pipe('Cording',pts,.00067,thread,p,ring=1)
    for sign in (-1,1):
        # sewn welts wrapping around friction side of each pad
        pts=[(sign*amt*.602*s,-amt*.81*s,start+(end-start)*f) for f,s in [(.045,1.02),(.21,1.044),(.47,1.03),(.73,.983),(.953,.919)]]
        pipe('Inset seam',pts,.00062,blackcord,p,ring=1)
        for i in range(4):
            a1=V(pts[i]);a2=V(pts[i+1]);off=V((.00008*sign,-.00047,0))
            pipe('Cord stitch',[a1+off,a1.lerp(a2,.52)+off],.00024,seam,p,ring=0,steps=2)
    for j in range(4):
        z=start+(end-start)*(.084*j+.088)
        pts=[(amt*sin(x*.297)*.995,-amt*cos(x*.297)*(.995-.018*j),z+.0009*sin(x*.57+j*2)) for x in range(-3,4)]
        pipe('Crease',pts,[.00012,.00052,.00061,.00069,.00063,.00044,.00013],thread,p,ring=1,steps=2)
    if kind!=2:
        box('Articulation pad',(0,amt*.875,(start+end)*.5),(amt*1.52,.0052,(end-start)*.7),canvas,.002,p)
        for j in range(3):
            g=start+(end-start)*(.35+j*.167)
            pipe('Baffle seam',[(-amt*.736,amt*.77,g),(0,amt*1.12,g+.0005),(amt*.736,amt*.77,g)],.00075,blackcord,p,ring=1)
def make_hand(par):
    hand=obj('Glove / left',parent=par)
    # watertight palm to wrist
    rings=[(-.139,-.021,.039,.037,.032),(-.117,-.015,.042,.035,.031),(-.101,-.014,.04,.035,.03),
    (-.089,-.011,.041,.041,.032),(-.064,-.004,.042,.051,.036),(-.037,-.003,.043,.061,.034),
    (-.013,-.002,.043,.061,.030),(.0,-.002,.04,.06,.026),(.012,0,.04,.053,.019),(.019,.003,.038,.047,.004)]
    rows=[]
    for j,(z,x,y,u,w) in enumerate(rings):
        rows.append([(x+u*superpow(cos(t*TAU/42),.72),y+w*superpow(sin(t*TAU/42),.87),z+.0014*sin(t*TAU/14+.31*j)) for t in range(42)])
    grid('Glove / palm',rows,leather,hand,subd=2)
    for j in range(6):
        h=.011*j-.078
        pipe('Palm seam',[(-.051,.030,h+.015),(-.027,.011,h),(0,.008,h+.004),(.023,.01,h+.009),(.049,.022,h+.007)],[.0006,.0014,.0014,.0014,.0006],thread,hand)
    box('Back / grip',(-.002,.076,-.044),(.074,.011,.058),canvas,.005,hand)
    for j in range(9):box('Raised bead',(-.002,.082,-.064+j*.0051),(.062,.002,.0016),thread,.00074,hand)
    for s in [-1,1]:
        pts=[(-.012+s*.03,.066,-.11),(-.012+s*.038,.067,-.072),(-.003+s*.044,.072,-.042),(s*.047,.065,-.007)]
        pipe('Hand / welt',pts,.00168,thread,hand)
    knuckles=[]
    for i,(x,z,w,length) in enumerate([( .043,-.002,.0156,.099),(.016,.008,.0153,.105),(-.014,.005,.0146,.098),(-.043,-.009,.0136,.089)]):
        # Custom metacarpal spacing, creased taper
        b=obj('Digit %d'%(i+1),parent=hand,loc=(x,.039,z))
        s=[]
        for k,amt in enumerate((.451,.292,.257)):
            hh=length*amt
            gl_segment('Distal leather',b,0,hh,w*(1-.058*k),kind=k)
            if k<2:
                ball('Stretch gusset',(0,0,hh-.001),(.91*w,.94*w,.92*w),leather,b,N=18)
            else:
                ball('Friction tip',(0,0,hh-.002),(.814*w,.84*w,.894*w),leather,b,N=22)
            s.append(b);b=obj('Knuckle',parent=b,loc=(0,0,hh))
        knuckles.append(s)
    tha=obj('Thumb root',parent=hand,loc=(.028,.038,-.071))
    ball('Thenar pad',(.007,-.009,.005),(.031,.028,.037),leather,tha)
    gl_segment('Thumb',tha,0,.065,.022)
    thb=obj('Thumb interphalangeal',parent=tha,loc=(0,0,.055))
    gl_segment('Thumb tip',thb,-.002,.05,.0185)
    ball('Thumb tip',(0,0,.041),(.017,.018,.018),leather,thb)
    arm=obj('Sleeve',parent=hand,loc=(-.013,.041,-.098),rot=(.14,.316,-.09))
    prof=[(-.404,.096),(-.33,.081),(-.272,.081),(-.224,.071),(-.219,.073),(-.208,.078),(-.201,.073),(-.194,.064),(-.185,.069),(-.178,.076),(-.173,.076),(-.165,.071),(-.158,.065),(-.151,.069),(-.132,.072),(-.124,.065),(-.09,.054),(-.018,.047),(.008,.046),(.022,.044)]
    rows=[[(r*cos(t*TAU/54)*(1+.021*sin(.47*t+j*.23)),r*sin(t*TAU/54)*(1+.036*sin(.85*t+j*.538)),z+(.005 if z<-.127 else .002)*sin(.7*j+t*TAU/18)) for t in range(54)] for j,(z,r) in enumerate(prof)]
    grid('Pressure weave',rows,canvas,arm,subd=1)
    lathe('Cuff',v0,[(-.128,.068),(-.121,.07),(-.108,.067),(-.101,.063),(-.049,.059),(-.03,.055),(-.012,.054),(.008,.045)],leather,arm,N=54)
    lathe('Work marking',v0,[(-.105,.067),(-.102,.068),(-.089,.066),(-.078,.064),(-.059,.062),(-.056,.06)],yell,arm,N=64)
    for i,(z,w,r) in enumerate([(-.121,.068,.0035),(-.113,.068,.001),(-.106,.067,.002),(-.097,.068,.00054),(-.06,.062,.00056),(-.053,.061,.002),(-.047,.06,.001),(-.031,.056,.0046),(-.014,.053,.004),(-.002,.05,.003),(.023,.043,.002)]):
        tor('Ring / piping',(0,0,z),w,r,seam if i in (3,4,6) else thread,arm,N=38,nr=7)
    def control(f,spread,pressval,grip):
        # Three-axis digital rig. Curl of each finger follows its own anatomical arc.
        for i,links in enumerate(knuckles):
            spreadAngle=(1.48-i)*.135
            for j,b in enumerate(links):
                curl=[[.262,.173,.156,.259],[.97,.897,.844,1.0],[.995,.919,.99,1.14]][j][i]
                ang=mix(curl,[.087,.16,.174][j],spread)+grip*[.78,.2,.07][j]
                key(b,'rotation_euler',f,(ang,mix([.121,.101,-.126,-.163][i],spreadAngle,spread) if j==0 else 0.,.018*i))
        key(tha,'rotation_euler',f,(1.22-.92*spread,.179+.754*spread,-.11+.42*spread))
        key(thb,'rotation_euler',f,(-.754-.213*pressval+.625*spread,-.728+.516*spread,.14))
    return hand,control
handSpace=obj('Camera right / view basis',parent=cam,rot=(-pi/2,0,0))
glove,grip=make_hand(handSpace)
def make_boot(side):
    b=obj('Safety boot '+str(side))
    sole=[(-.069,-.101),(-.072,.023),(-.081,.13),(-.066,.2),(-.031,.226),(.036,.224),(.071,.185),(.076,.108),(.064,.008),(.067,-.094),(.049,-.122),(-.044,-.122)]
    bevel(grid('Vibram',[[(x,y,z) for x,y in sole] for z in (-.006,.038)],bumpstop,b,rev=True,sm=False),.011)
    pts=[(0,-.119,.081),(0,-.083,.074),(0,.006,.084),(0,.117,.064),(0,.19,.062),(0,.212,.061),(0,.225,.065)]
    tube('Vamp',pts,[(.061,.06),(.072,.069),(.073,.089),(.082,.054),(.066,.05),(.055,.039),(.03,.02)],leather,b,N=24,sd=2)
    tube('Toe / scuffed cap',[(0,.112,.064),(0,.136,.066),(0,.173,.067),(0,.207,.059),(0,.224,.057)],[(.076,.053),(.08,.052),(.075,.052),(.062,.038),(.026,.027)],bumpstop,b,N=24)
    lathe('Shin',(0,-.044,.0),[(.057,.08),(.119,.082),(.182,.078),(.26,.083),(.288,.087),(.342,.081),(.549,.091)],canvas,b,N=42)
    tor('Cuff',(0,-.041,.252),.08,.0063,yell,b)
    for j in range(6):
        y=.119-.022*j
        for side1 in [-1,1]:
            z=.116+.0132*j
            ball('Eyelet',(.042*side1,y,z),.008,iron,b,N=12)
            pipe('Lace',[(.042*side1,y,z),(0,y-.01,z+.009),(-.042*side1,y-.022,z+.013)],.0045,thread,b,ring=1)
    return b


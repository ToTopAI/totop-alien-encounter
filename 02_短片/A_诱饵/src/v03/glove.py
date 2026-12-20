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
loadfile('gauntlet.py')
handSpace=obj('Head / inertial reference',parent=cam,rot=(-pi/2,0,0))
glove,grip=make_gauntlet(handSpace)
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


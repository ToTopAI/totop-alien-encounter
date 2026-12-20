"""Industrial space freighter • FWD / 07. Geometry in metres."""
group('01 • Foundry finishes')
def tint(m,fac,x,y,blend='MIX'):
    f=node(m,'MixRGB',-184,250);f.blend_type=blend
    feed(m,fac,f.inputs[0]);feed(m,rgba(x) if isinstance(x,(tuple,int,float)) else x,f.inputs[1]);feed(m,rgba(y) if isinstance(y,(tuple,int,float)) else y,f.inputs[2])
    return f.outputs[0]
def worn(n,c,r,mt,patina=.28,scal=1,dist=.001,wet=.16):
    m,b=base(n,c,mt,r,wet,.21)
    a=noise(m,4*scal,6,.7,.1,y=470);g=noise(m,68*scal,6,.69,.45,y=100)
    l=mathnode(m,'ADD',mathnode(m,'MULTIPLY',a,.6),mathnode(m,'MULTIPLY',g,.4))
    edge=node(m,'NewGeometry',-985,770).outputs['Pointiness']
    l=mathnode(m,'ADD',l,mathnode(m,'MULTIPLY',mathnode(m,'SUBTRACT',.5,edge),1.35))
    basecol=ramp(m,a,[(.12,tuple(v*.22 for v in c)),(.54,c),(.8,tuple(v*1.34 for v in c))])
    dirt=ramp(m,g,[(.18,(.006,.006,.008)),(.43,(.033,.024,.016)),(.57,(.136,.058,.024)),(.69,(.082,.084,.088)),(.9,(.245,.234,.215))])
    fac=ramp(m,l,[(patina,1.),(patina+.024,0.)])
    feed(m,tint(m,fac,basecol,dirt),b.inputs['Base Color'])
    feed(m,ramp(m,l,[(.22,.6),(.45,r+.09),(.66,max(.12,r-.12))],y=-208),b.inputs['Roughness'])
    feed(m,tint(m,fac,mt,.79),b.inputs['Metallic'])
    b1=bump(m,b,g,dist,.32)
    bump(m,b,fac,-dist*1.16,.5,b1)
    return m
char=mat('Roughened paint / void',(.006,.009,.014),.46,.43)
seal=mat('Rubber gasket',(.008,.009,.01),.06,.51)
steel=worn('Stainless steel',(.29,.32,.32),.275,.9,.221)
iron=worn('Blued steel',(.045,.055,.068),.295,.73,.319)
nickel=mat('Fastener',(.22,.235,.237),.86,.26)
pipeblack=worn('Welded line',(.029,.036,.039),.29,.59,.235)
oxy=worn('Vert / chlorite',(.11,.165,.168),.375,.54,.338)
peel=worn('Husk / off white',(.458,.454,.402),.344,.38,.378)
tile=worn('Isolation panel',(.225,.266,.277),.4,.44,.374)
verm=worn('Ferrous oxide',(.335,.053,.016),.41,.45,.382)
warn=worn('Sulphur',(.77,.355,.024),.325,.35,.412)
stencil=worn('Faded paint',(.71,.68,.565),.52,.16,.387,1.87)
ocean=(.33,.72,1)
ice=(.386,.76,.92)
scarlet=(1,.032,.007)
fluor=mat('Tube • glass',(.58,.83,.94),.05,.2,em=(.47,.86,1),strength=13)
redlamp=mat('Bulkhead cage • glass',(.32,.008,.001),.1,.13,.63,em=(1,.013,.002),strength=5.8)
whitered=mat('Bulb • filament',(.99,.13,.04),em=(1,.055,.015),strength=18)
lime=mat('Status • ready',(.12,.29,.21),em=(.13,.96,.68),strength=4.)
orange=mat('Status • amber',(.47,.16,.036),em=(1,.245,.018),strength=3.)
def deck(paint=False):
    c=(.54,.218,.02) if paint else (.052,.058,.062)
    m,b=base('Marking / 04' if paint else 'Rolled wet checker plate',c,.62,.29,.35,.19)
    # Object space relief stamped on the rolled sheet.
    tc=node(m,'TexCoord',-1740,800).outputs['Object']
    sep=node(m,'SeparateXYZ',-1530,750);feed(m,tc,sep.inputs[0]);x,y=sep.outputs[0],sep.outputs[1]
    def bin(op,x,y):return mathnode(m,op,x,y)
    def div(x):return bin('MULTIPLY',x,1/.064)
    def fract(x):return bin('FRACT',x,1.)
    def sq(x):return bin('MULTIPLY',x,x)
    def ridge(x,y,off):
        u=bin('SUBTRACT',fract(bin('ADD',div(x),off)),.5)
        v=bin('SUBTRACT',fract(bin('ADD',div(y),off)),.5)
        a=bin('ADD',u,v);b=bin('SUBTRACT',u,v)
        if off>.1:b,a=a,b
        return bin('ADD',sq(bin('MULTIPLY',a,1.86)),sq(bin('MULTIPLY',b,8.1)))
    islands=bin('MINIMUM',ridge(x,y,0.),ridge(x,y,.5))
    islands=bin('SUBTRACT',1.,bin('MINIMUM',islands,1.))
    u=noise(m,1.87,6,.64,.39);g=noise(m,44,5,.72,.05);fine=noise(m,602,2,.56,.25)
    loc=ramp(m,u,[(.32,.116),(.53,.23),(.61,.405),(.67,.48)])
    water=ramp(m,u,[(.381,.15),(.444,1.)])
    feed(m,tint(m,.33,loc,ramp(m,g,[(.26,.49),(.61,.13)])),b.inputs['Roughness'])
    feed(m,ramp(m,u,[(.29,.092),(.49,.18),(.59,.38)]),b.inputs['Coat Roughness'])
    feed(m,ramp(m,u,[(.38,.73),(.58,.11)]),b.inputs['Coat Weight'])
    color=ramp(m,g,[(.27,(.018,.012,.009)),(.45,(.049,.054,.06)),(.73,(.12,.132,.14))])
    if paint:
        color=tint(m,ramp(m,bin('ADD',bin('MULTIPLY',g,.7),bin('MULTIPLY',u,.3)),[(.435,0),(.48,1)]),color,c)
    feed(m,tint(m,bin('MULTIPLY',islands,.23),color,(.196,.206,.202)),b.inputs['Base Color'])
    norm=bump(m,b,fine,.00012,.18)
    norm=bump(m,b,g,.001,.47,norm)
    norm=bump(m,b,u,.002,.67,norm)
    bump(m,b,bin('MULTIPLY',islands,water),.0022,.86,norm)
    return m
floor=deck();roadpaint=deck(True)
def rect(n,c,w,h,m,p=None,rot=v0):
    return addmesh(n,[(-w/2,-h/2,0),(w/2,-h/2,0),(w/2,h/2,0),(-w/2,h/2,0)],[(0,1,2,3)],m,p,c,rot)
def label(txt,c,h,m,p=None,rot=(pi/2,0,0),space=1):
    d=D.curves.new(txt,'FONT');d.body=txt;d.size=h;d.align_x='CENTER';d.align_y='CENTER';d.space_character=space
    d.materials.append(m)
    return obj(txt,d,p,c,rot)
def shapeprism(n,contour,y,dy,m,b=0,p=None):
    rows=[[(x,k,z) for x,z in contour] for k in (y+dy*.5,y-dy*.5)]
    return bevel(grid(n,rows,m,p,sm=False),b)
def bolt(c,r,m=nickel,p=None,rot=(pi/2,0,0),h=.01):
    return cyl('Hex',c,r,h,m,.0009,p,rot,6)
rx=(pi/2,0,0);ry=(0,pi/2,0)
# batch all repeated static kit pieces into shared mesh data
def merge_static(items,name,parent=None):
    # evaluate bevel normals only once for static repeated modules, retaining materials
    meshes=[o for o in items if o.type in {'MESH','FONT','CURVE'}]
    if len(meshes)<2:return
    for o in co.selected_objects:o.select_set(False)
    for o in meshes:o.select_set(True)
    co.view_layer.objects.active=meshes[0]
    B.ops.object.convert(target='MESH')
    B.ops.object.join()
    new=co.view_layer.objects.active;new.name=name;new.data.name=name
    new.select_set(False)
    return new


def makekit(name,fn):
    members=set(col.objects);fn()
    o=merge_static([m for m in col.objects if m not in members],name)
    o.data.transform(o.matrix_world.copy());o.matrix_world=Matrix.Identity(4);co.view_layer.update()
    # ensure module origin is the ship origin
    o.select_set(False)
    return o
def inst(src,loc,turn=0.,scale=1.):
    o=obj(src.name.rsplit('.',1)[0],src.data,None,loc,(0,0,turn));o.scale=(scale,)*3;return o
def archcont(u):
    r=.63-u*.24;w=1.535+u;h=3.055+u;cont=[(-w+.124,.0),(-w+.035,.41),(-w,.53),(-w,h-r)]
    for j in range(1,9):
        th=j*pi/16;cont.append((-w+r-r*cos(th),h-r+r*sin(th)))
    cont.extend([(0,h)])
    cont.extend([(-x,z) for x,z in cont[-2::-1]])
    return cont
def arch(n,y,dy,u,v,mt,b=.006):
    con=[archcont(u),archcont(v)]
    rows=[[(x,h,z) for x,z in cn] for h,cn in [(y-.5*dy,con[0]),(y-.5*dy,con[1]),(y+.5*dy,con[1]),(y+.5*dy,con[0]),(y-.5*dy,con[0])]]
    o=grid(n,rows,mt,wrap=False,cap=False,rev=False,sm=False)
    bevel(o,b,2)
def bulkhead():
    arch('Pressed frame',0,.165,.035,.291,peel)
    for y in [-.091,.091]:
        arch('Flange',y,.026,0,.244,peel,.005)
        arch('Line',y,.037,.044,.062,steel,.002)
        arch('Line',y,.041,.196,.209,iron,.002)
        for sg in [-1,1]:
            for z in [.31,.62,1.3,1.405,2.31,2.48,2.69,2.856]:
                x=1.657-.07*(z<.44)-.124*(z>2.61)-.076*(z>2.78)
                bolt((sg*x,y*1.21,z),.021,iron,h=.029)
            for x,z in [(1.202,3.095),(.861,3.171),(.541,3.171),(.393,3.171)]:
                bolt((sg*x,y*1.21,z),.016,iron,h=.026)
    for sg in (-1,1):
        box('Gusset',(sg*1.61,0,1.36),(.21,.225,.054),iron,.007)
        box('Shoe',(sg*1.56,0,.067),(.323,.264,.114),iron,.014)
        box('Shoe',(sg*1.56,0,.129),(.309,.228,.026),verm,.004)
def wall():
    # unit length 2.80
    arch('Back liner',1.4,2.807,.302,.393,iron,0)
    for j in range(4):
        y=.35+.70*j
        arch('Compression section',y,.692,.274,.3,tile if j in [1,2] else oxy,.005)
        for side in [-1,1]:
            x=side*1.79
            box('Baffle',(x,y,1.59),(.054,.658,1.83),tile,.02)
            for z in [.88,2.36]:
                box('Mullion',(x*.98,y,z),(.085,.72,.044),iron,.004)
        box('Roof tile',(-.19,y,3.295),(.866,.649,.062),tile,.012)
        box('Roof hatch',(-.29,y,3.26),(.58,.424,.016),oxy,.004)
        for x in [-.74,-.89,.255,.334]:
            cyl('Harness',(x,y,3.199),.018,.71,iron,.001,None,rx,12)
    for side in [-1,1]:
        box('Riser',(side*1.724,1.4,.21),(.103,2.794,.407),iron,.011)
        for j in range(3):
            box('Kick vent',(side*1.666,.47+.93*j,.246),(.055,.847,.326),char,.012)
            for z in [.135,.178,.221,.264,.307,.35]:
                box('Louvre',(side*1.635,.47+.93*j,z),(.064,.818,.017),iron,.004,None,(0,.35,0),2)
        for j in range(2):
            y=.41+1.91*j
            box('Vertical brace',(side*1.705,y,1.5),(.079,.073,2.06),peel,.006)
            for z in [.62,1.29,1.8,2.42]:bolt((side*1.66,y,z),.021,iron,rot=ry)
    for j,(x,z,r,m) in enumerate([(-1.638,.603,.069,iron),(-1.626,.748,.052,steel),(-1.632,.91,.052,pipeblack),(-1.623,1.04,.038,iron),(-1.645,2.375,.046,iron),(1.662,.566,.084,pipeblack),(1.669,2.21,.069,pipeblack),(1.67,1.965,.036,steel)]):
        cyl('Trunk',(x,1.4,z),r,2.8,m,0,None,rx,18)
        for jy in [.324,2.21]:
            cyl('Clip',(x,jy,z),r+.008,.077,steel if j%2==0 else iron,.004,None,rx,14)
    # cabinets, service panels, reset wells and flexible pendant wires
    for k in [0,1]:
        x=-1.701 if not k else 1.691
        y=.781 if not k else 1.657
        side=-1 if not k else 1
        box('Panel',(x,y,1.828-k*.34),(.164,.71,.695),oxy,.023)
        box('Seal',(x-side*.078,y,1.828-k*.34),(.066,.645,.63),char,.012)
        box('Front',(x-side*.119,y,1.828-k*.34),(.051,.601,.59),tile if k else iron,.019)
        for sg in [-1,1]:
            for sy in [-1,1]:bolt((x-side*.154,y+sg*.254,1.828-k*.34+sy*.24),.014,steel,rot=ry)
        for j in range(7):
            box('Slot',(x-side*.149,y+.12,1.918-k*.34-j*.031),(.009,.174,.016),char,.002)
        for j in range(3):
            cyl('LED',(x-side*.153,y-.16,1.998-k*.34-j*.07),.013,.009,[lime,orange,char][j],0,None,ry,12)
        for j in range(6):
            u=y-.204+.075*j;z=1.459-k*.34
            cyl('Collar',(x,u,z),.033,.083,steel,.003,None,v0,8)
            pipe('Return lines',[(x,u,z),(x,u,z-.114-j*.029),(x,u+.064,z-.16-j*.029),(x,y+.615,z-.16-j*.029),(x,y+.69+.041*j,z-.08-j*.026),(x,y+.69+.041*j,2.46)],.017,iron if j%3 else pipeblack,ring=1)
    # edge rail at left
    cyl('Upper service',(-1.459,1.4,2.603),.04,2.8,iron,0,None,rx,16)
    for j in range(3):
        v=(.375,1.27,2.24)[j]
        box('Clips',(-1.52,v,2.602),(.211,.068,.11),steel,.01)
    cable=[(-1.568,1.24,2.22),(-1.51,1.59,1.615),(-1.562,2.09,1.65),(-1.515,2.53,2.38)]
    pipe('Soft electrical',cable,.012,seal,ring=2)
def overpass():
    for j,(x,z,r,m) in enumerate([(.487,2.912,.067,iron),(.691,2.847,.095,pipeblack),(.945,2.81,.108,iron),(1.159,2.735,.071,pipeblack),(1.257,2.57,.041,steel)]):
        cyl('Pressure',(x,1.4,z),r,2.808,m,0,None,rx,32)
        for y in [.315,.39,2.27]:
            cyl('Collar',(x,y,z),r+.012,.036 if y<1 else .071,steel if j%3==0 else iron,.004,None,rx,26)
        if j%2==1:
            for y in [.61,.664]:
                cyl('Pressure band',(x,y,z),r+.002,.021,verm if j==1 else warn,0,None,rx,24)
    box('Duct brace',(.846,.846,2.62),(.808,.071,.042),iron,.009)
    box('Duct brace',(.447,.846,2.84),(.041,.071,.459),iron,.004)
def fixture():
    box('Rack',(0,0,.032),(.407,1.27,.144),iron,.018)
    box('Reflector',(0,0,-.018),(.323,1.21,.062),tile,.011)
    for x in [-.092,0,.092]:
        cyl('Tube',(x,0,-.085),.029,1.072,fluor,0,None,rx,22)
        for y in (-.531,.531):box('Socket',(x,y,-.082),(.072,.072,.089),peel,.008)
    for x in [-.17,.17]:
        box('Skirt',(x,0,-.068),(.024,1.182,.087),iron,.006)
    for y in [-.45,0,.45]:
        box('Shock mount',(0,y,-.123),(.395,.01,.012),iron,.002)
def alarm():
    cyl('Lamp base',(0,0,.144),.136,.089,iron,.013)
    cyl('Bumper',(0,0,.085),.115,.031,steel,.006)
    lathe('Ruby',v0,[(-.151,.038),(-.144,.06),(-.123,.078),(-.093,.088),(.078,.088)],redlamp)
    for z in [.058,-.024,-.11]:
        tor('Cage ring',(0,0,z),.103,.005,iron,N=24,nr=6)
    for j in range(9):
        x,y=cos(j*TAU/9),sin(j*TAU/9)
        pipe('Cage',[(x*.102,y*.102,.11),(x*.102,y*.102,-.099),(x*.082,y*.082,-.156),(x*.012,y*.012,-.171)],.0046,iron,ring=1)
    cyl('Pip',(0,0,-.172),.035,.017,iron,.004)
    tor('Hot centre',(0,0,-.045),.088,.008,whitered,N=24,nr=7)
def kitdeck():
    box('Spill plate',(0,1.4,-.021),(3.6,2.798,.04),floor,.003,seg=2)
    for side in (-1,1):
        x=1.092*side
        for j in range(4):rect('Paint',(x,.35+j*.7,.0006),.083,.516,roadpaint)
        for j in range(2):
            box('Gutter',(side*1.318,.7+1.4*j,-.002),(.084,1.395,.012),iron,.002)
            for k in range(12):
                box('Drain',(side*1.318,.081+k*.114+1.4*j,.005),(.055,.025,.0027),char,.0004,seg=1)
            bolt((side*1.226,.168+1.41*j,.0),.014,iron,rot=v0,h=.003)
    for x in [-.795,.795]:
        rect('Expansion seam',(x,1.4,.00012),.006,2.8,char)
    rect('Expansion seam',(0,0,.00014),2.816,.007,char)


def trunk():
    # 1.22 m x .94 m x 1.24 m stackable
    box('Cargo',(0,0,.614),(1.182,.914,1.164),oxy,.044)
    box('Armour',(0,0,1.119),(1.204,.932,.183),iron,.028)
    box('Seal',(0,0,1.013),(1.19,.916,.022),seal,.006)
    box('Base',(0,0,.082),(1.208,.936,.12),iron,.017)
    box('Press',(0,0,1.205),(1.108,.856,.041),oxy,.016)
    for i in [-1,1]:
        x=.523*i
        box('Spine',(x,0,.585),(.116,.97,1.058),iron,.018)
        box('Heel',(x,0,.067),(.162,.969,.129),warn,.02)
        for j in [-1,1]:
            box('Corner',(x,j*.371,1.121),(.186,.242,.201),warn,.029)
            box('Latch foot',(x,j*.48,.987),(.153,.029,.116),iron,.014)
            for x1 in [-.041,.041]:
                bolt((x+x1,.492*j,1.123),.014,steel,h=.014)
                bolt((x+x1,.492*j,1.052),.011,iron,h=.014)
            bolt((i*.617,j*.414,1.105),.015,iron,rot=ry,h=.012)
        for z in [.27,.852]:
            box('Stabilizer',(0,i*.455,z),(1.152,.054,.054),iron,.005)
            box('Stabilizer',(.593*i,0,z),(.047,.924,.054),iron,.005)
            for j in range(7):bolt((-.54+j*.18,i*.483,z),.008,steel)
        for sign in (-1,1):
            x=.376*sign
            box('Catch',(x,.478*i,.948),(.092,.056,.237),iron,.008)
            box('Heel',(x,.506*i,.941),(.051,.025,.158),steel,.006)
            for z in [.87,.976,1.049]:cyl('Pin',(x,.514*i,z),.012,.087,nickel,.003,None,ry,14)
        box('Recess',(0,.476*i,.763),(.379,.038,.139),iron,.026)
        box('Socket',(0,.497*i,.765),(.293,.016,.083),char,.008)
        box('Grip',(0,.504*i,.806),(.306,.023,.022),steel,.007)
        box('Grip',(i*.588,0,.712),(.066,.397,.146),iron,.018)
        box('Recess',(i*.622,0,.712),(.006,.33,.079),seal,.004)
        for j in range(3):box('Stripe',(i*.613,-.077+.077*j,1.123),(.007,.046,.126),warn,.001,None,(.42,0,0))
        for j in range(3):box('Tongue',(j*.372-.375,0,1.235),(.057,.742,.024),iron,.009)
    label('07',(.257,-.463,.468),.209,stencil)
    label('PRESSURE  /  SEAL',(-.207,-.464,.634),.033,stencil)
    label('HOLD',(.593,-.025,.503),.118,stencil,rot=(pi/2,0,pi/2))
    for j in range(38):
        rect('Parcel',(-.346+.006*j,-.462,.578),rng(.00064,.0048),.043,stencil,rot=rx)
group('02 • Modules')
print('BAYS',flush=True)
bulk=makekit('01 Frame • A',bulkhead)
liner=makekit('02 Service bay',wall)
trunks=makekit('03 Pressurised lines',overpass)
lightbox=makekit('04 Luminaire',fixture)
clight=makekit('05 Emergency',alarm)
panel=makekit('06 Deck module',kitdeck)
chest=makekit('07 Cargo',trunk)
masters=[bulk,liner,trunks,lightbox,clight,panel,chest]
print('KIT',len(sc.objects),flush=True)
group('03 • Junction')
def rowsection(x,y,ang,repeat,decking=True):
    def xy(u,v,z):return (x+u*cos(ang)-v*sin(ang),y+v*cos(ang)+u*sin(ang),z)
    for k in range(repeat):
        for src in ([bulk,liner,trunks,panel] if decking else [bulk,liner,trunks]):
            inst(src,xy(0,k*2.8,0),ang)
    inst(bulk,xy(0,2.8*repeat,0),ang)
rowsection(0,-13.2,0,5)
rowsection(0,4.4,0,7)
for sgn in [-1,1]:
    rowsection(sgn*1.831,2.6,-pi/2*sgn,3)
box('Crossing',(0,2.6,-.025),(3.665,3.605,.047),floor)
for sg in [-1,1]:
    for k in range(7):
        rect('Guide',(sg*1.092,.978+.531*k,.00004),.083,.33,roadpaint)
    for k in range(3):
        rect('Guide',(-.74+.74*k,2.6+sg*.93,.00004),.43,.092,roadpaint)
box('Crossing beam',(0,2.6,3.416),(3.71,3.68,.106),iron,.01)
for f2 in [1.09,1.68,2.45,2.94,3.36,3.793,4.17]:
    box('Stringer',(0,f2,3.267),(3.704,.043,.064),iron,.005)
for x in [-1.231,-.92,-.84,-.42,.32,.69,.78,1.24,1.46]:
    cyl('Crossing pipe',(x,2.6,3.16),.025 if x<.6 else .037,3.604,pipeblack,0,None,rx,14)
for x in [.724,.976]:
    cyl('Return duct',(x,2.6,2.82),.101,3.7,pipeblack,.002,None,rx,32)
    for y in [.901,3.315,3.48,4.261]:cyl('Compression',(x,y,2.82),.115,.058,iron,.008,None,rx,24)
box('Depth stop',(0,24,1.705),(4,.02,3.42),char)
group('04 • Cargo')
# hero foreground right corner: x=-.207, y=.46; near left face
hero=inst(chest,(-.815,.95,.004))
for x,y,h,ang,s in [(-1.012,-6.78,0,.01,.7),(-1.02,-7.63,0,-.025,.72),(1.0,-4.78,0,0,.73),
    (.955,-5.713,0,-.06,.709),(1.05,-4.8,.91,.02,.58),(-1.018,-9.21,0,.025,.74),(-1.033,5.73,0,-.156,.647),(-1.008,6.72,0,.15,.67),
    (1.027,7.7,0,-.06,.7),(1.017,7.8,.866,-.025,.64),(-.81,13.44,0,.076,.86),(.31,13.57,0,.0,.83),(.981,12.66,0,-.046,.74),(-.34,14.27,1.05,.026,.86),(-1.06,10.528,0,-.15,.65),
    (5.66,3.57,0,.05,.8),(-3.062,3.33,0,.05,.72)]:
    inst(chest,(x,y,h+.002),ang,s)

group('05 • Spill & practicals')
def tube_light(x,y,z,ang,power):
    inst(lightbox,(x,y,z),ang)
    d=area('Ballast', (x,y,z-.147),(x,y,.08),power,ice,.318,1.01)
    d.rotation_euler.z=ang
    d.data.spread=rad(149)
    return d
def emergency(x,y,z,under):
    inst(clight,(x,y,z))
    lamp('Red spill','POINT',(x,y,z-.21),under,scarlet,.139)
    lamp('Red edge','POINT',(x*.795,y+.015,z+.102),under*.56,scarlet,.151)
for x,y,z,t,w in [(-.383,-12,2.977,0,43),(-.32,-9.08,2.968,0,61),(-.234,-6.01,2.96,0,21),(-.42,-3.576,2.94,0,79),(-.321,-.638,2.977,0,34),(-.495,2.239,3.01,pi/2,66),(-.245,5.921,2.959,0,23),(-.34,11.512,2.956,0,51),(-.416,17.203,2.933,0,37),(3.288,2.677,2.933,pi/2,19),(8.04,2.428,2.928,pi/2,18),(-3.367,2.615,2.986,pi/2,60)]:
    tube_light(x,y,z,t,w)
for j,x,y,z in [(13,1.286,-8.07,2.29),(23,1.274,-2.405,2.28),(28,1.023,4.051,2.556),(8,-1.173,9.24,2.221)]:
    emergency(x,y,z,j)
area('Cyan return',(-.14,12.401,2.03),(-.44,1,.81),73,(.125,.45,.6),2.08,1.08)
area('Airlock rim',(1.18,4.076,2.022),(-.457,1.03,1.32),13.,(.16,.442,.58),.281,1.21)
for item in masters:D.objects.remove(item,do_unlink=True)
for j in [-1,1]:
    box('Terminus',(j*10.2,2.5,1.65),(.24,4.,3.5),iron,.013)
area('Hatch • spectral',(6.67,2.614,1.741),(.3,2.602,1.15),24.,(.145,.45,.584),.56,1.5)
box('Riser',(7.03,2.563,1.199),(.156,.876,2.394),iron,.028)
for j in range(3):box('Slit',(6.924,2.84-.21*j,1.5),(.071,.032,1.325),fluor,.007)
# volumetric shadows are kept practical for the preview
def volume(n,c,sz,color,d,an=.16):
    m=D.materials.new(n);m.use_nodes=True
    m.node_tree.nodes.remove(m.node_tree.nodes['Principled BSDF'])
    k=node(m,'VolumeScatter')
    k.inputs['Color'].default_value=rgba(color);k.inputs['Density'].default_value=d;k.inputs['Anisotropy'].default_value=an
    m.node_tree.links.new(k.outputs[0],m.node_tree.nodes['Material Output'].inputs['Volume'])
    o=box(n,c,sz,m)
    return o
air=volume('Haze',(0,3,1.69),(21.1,36.,3.61),(.67,.79,.86),.014,.28)
def handheld():
    global torch
    torch=lamp('Torch','SPOT',(.083,-.013,-.02),2.8,(.905,.963,1),.021,p=cam)
    torch.data.spot_size=rad(40);torch.data.spot_blend=.78
    fill=area('Baffle bounce',(-.052,.037,-.034),(0,0,-1),.073,(.68,.83,1),.119,p=cam)
    return fill
fill=handheld()
if a.stage=='hall':
    for f,c,r in [(1,(-.033,-9.74,1.522),(rad(86),rad(2),rad(-.28))),(2,(.069,-.416,.914),(rad(87),0,rad(-3.6))),(3,(.152,-.352,.997),(rad(16),0,0))]:
        pose(cam,f,c,r)
else:
    loadfile('action.py')


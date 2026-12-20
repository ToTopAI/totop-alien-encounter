"""Abyssal bat/crustacean hybrid. Sculpted bilateral listening shields,
nested ring of palatal hooks, countershaded wet ebonite."""
def tissue(name,c0,c1,scaling,r1,r2,metal,coat,bscale,bd,bstr=.33,cr=.105):
    m,b=base(name,c1,metal,(r1+r2)*.5,coat,cr)
    u=noise(m,scaling,5,.64,.13)
    feed(m,ramp(m,u,[(.25,c0),(.74,c1)]),b.inputs['Base Color'])
    v=noise(m,bscale,4,.6,.18,y=-370)
    feed(m,ramp(m,v,[(.28,r1),(.72,r2)],y=-140),b.inputs['Roughness'])
    bump(m,b,v,bd,bstr)
    return m
plate=tissue('01 / magnetite mantle',(.004,.005,.009),(.025,.032,.043),25,.15,.32,.52,.56,224,.00052,.25)
shell=tissue('02 / bell metal blue',(.005,.009,.013),(.062,.078,.089),33,.19,.36,.45,.48,360,.0005,.38)
flesh=tissue('03 / throttle skin',(.013,.003,.007),(.11,.048,.041),45,.25,.43,.15,.48,164,.0012,.42,.14)
labia=tissue('04 / jaw pads',(.012,.004,.006),(.073,.041,.036),106,.19,.31,.32,.59,385,.0006)
dark=tissue('05 / gill',(.002,.001,.002),(.022,.008,.013),48,.33,.52,.15,.25,200,.00047)
ink=mat('06 / tympanum',(.001,.002,.003),.3,.096,.55,.05)
gums=tissue('08 / sockets',(.028,.005,.012),(.09,.02,.019),133,.21,.42,.1,.61,480,.00079)
ivory=tissue('09 / enamel',(.061,.05,.038),(.405,.377,.335),97,.165,.28,.57,.78,660,.00016,.23,.065)
glass=mucus=mat('10 / brine',(.20,.265,.294),.13,.076,.76,.046)
gb=glass.node_tree.nodes['Principled BSDF']
gb.inputs['Transmission Weight'].default_value=.81
gb.inputs['IOR'].default_value=1.345
gb.inputs['Coat IOR'].default_value=1.368
# Suture • real geometry at the close-up station. The head has a fixed frontal
# projection atlas. Every mesh has baked object UVs, including the dental arches.
DREF=.344
pix=.566/1494
atlas=D.images.load(str(ROOT/'分镜'/'V04_制作参考'/('08_正面全短齿.png' if a.short_lower else '06_上颌短齿.png')))
atlas.name='SUTURE | dermis • frontal projection'
def abyss(name,sc,r,coat,rough,bfreq,bd,metal=.1):
    m,b=base('SUTURE / '+name,(.07,.07,.07),metal,r,coat,rough)
    st=node(m,'TexImage',-790,480);st.image=atlas;st.extension='EXTEND';st.interpolation='Linear'
    c=st.outputs[0]
    feed(m,c,b.inputs['Base Color'])
    # Micro-colour layer keeps detail in the folds. Keyframed at the reveal.
    feed(m,c,b.inputs['Emission Color'])
    b.inputs['Emission Strength'].default_value=sc
    nv=noise(m,bfreq,3.3,.68,.2)
    feed(m,ramp(m,nv,[(.26,r*.64),(.57,r),(.78,r*1.26)]),b.inputs['Roughness'])
    norm=bump(m,b,nv,bd,.21)
    bump(m,b,st.outputs[0],.00004,.16,norm)
    return m
aC=abyss('black nacre',.31,.36,.13,.15,196,.00048,.4)
aF=abyss('operculum',.43,.56,.18,.22,340,.00084)
aG=abyss('lip',.33,.54,.24,.17,385,.00068,.13)
aT=abyss('palatine',.29,.74,.013,.23,275,.0008)
aE=abyss('cusp',.43,.26,.18,.135,560,.00027,.31)
aV=abyss('sensory pits',.28,.16,.59,.128,460,.00017,.57)
def cat(arr,u,wrap=False):
    m=len(arr);u=u*(m if wrap else m-1);i=math.floor(u);t=u-i
    a,b,c,d=[arr[k%m if wrap else min(m-1,max(k,0))] for k in (i-1,i,i+1,i+2)]
    return b+.5*t*(c-a+t*(2*a-5*b+4*c-d+t*(3*(b-c)+d-a)))
def lin(u,kr):return float(np.interp(u,[pt[0] for pt in kr],[pt[1] for pt in kr]))
def proj(x,y,f=0):
    return V(((x-526.5)*pix*(1+f/DREF),f,(747-y)*pix*(1+f/DREF)))
def uvbind(o,p):
    me=o.data
    uv=me.uv_layers.new(name='Frontal atlas')
    xyz=np.empty(len(me.vertices)*3,dtype=np.float32);me.vertices.foreach_get('co',xyz)
    q=xyz.reshape(-1,3)
    if o.parent is not p or o.location.length!=0 or abs(o.scale.x-1)>.001:
        world=np.array(o.matrix_basis)
        q=q@world[:3,:3].T+world[:3,3]
    v=.5+q[:,2]/((1+q[:,1]/DREF)*pix*1494)
    # Ease the UVs into the margins of the atlas without mirroring highlights.
    v=np.where(v>.82,.82+.179*(1.-np.exp(-np.maximum(v-.82,0)/.179)),v)
    v=np.where(v<.069,.0008+.0682*np.exp(np.minimum(0,v-.069)/.0682),v)
    u=.5+q[:,0]/((1+q[:,1]/DREF)*pix*1053)
    indices=np.empty(len(me.loops),dtype=np.int32);me.loops.foreach_get('vertex_index',indices)
    uv.data.foreach_set('uv',np.array(np.stack([u,v],axis=1)[indices],np.float32).flatten())
def curvegrid(n,rows,m,p,reverse=False,sd=0):
    return grid(n,rows,m,p,wrap=False,cap=False,rev=reverse,subd=sd)
def face(p):
    rnd=random.Random(48322).uniform
    # Broad carapace with braced edges. Rim defined by the reference silhouette.
    ridge=[(0,453),(33,431),(85,383),(144,339),(204,315),(240,312),(272,321),(293,349),(307,312),(351,290),(417,248),(487,221),(544,195),(660,158),(748,150)]
    def top(x,q):
        xx=x-526.5;s=abs(xx)/526.5;v=lin(abs(xx),ridge)+.96*sin(xx*.1)+1.73*sin(.049*xx)+xx*.009
        yy=v-q*(v+235)
        z=-.027+.1*s**2.7+.068*q**2.6-.024*sin(q*pi)+.016*s*sin(q*pi)
        z-=.012*exp(-(xx/68)**2)+.002*exp(-(xx/7)**2)
        z-=.0065*exp(-((abs(xx)-291)/21)**2)*(1-q)**2
        z+=.00082*sin(xx*.011+2*q)*sin(xx*.014)-.0034*cos(47*q)*exp(-20*q)
        return proj(x,yy,z)
    rows=[[top(-159+i*1372/218,(j/60)**1.32) for i in range(219)] for j in range(61)]
    cap=curvegrid('01 / vault',rows,aC,p)
    skirt=[[v+V((0,.035*(1-cos(t*pi/2)),-.006*sin(t*pi))) for v in rows[0]] for t in [0,.12,.27,.46,.66,.85,1]]
    curvegrid('02 / recurved edge',skirt,aG,p,True)
    # joint between the smooth cap and the posterior shell
    ball('Cranium',(0,.385,.167),(.294,.169,.215),plate,p,N=60)
    # Oral contour. Each row advances around its own non-elliptical ridge.
    contour=[(531,441,-.002),(606,406,.002),(690,365,.01),(785,357,.021),(837,451,.025),(869,605,.044),
        (888,787,.052),(932,1008,.032),(920,1106,.024),(859,1186,.012),(735,1293,-.002),(628,1353,-.012),
        (544,1392,-.017),(431,1352,-.011),(342,1316,-.007),(238,1259,.007),(121,1142,.012),(115,1040,.024),
        (174,874,.031),(207,681,.041),(189,528,.037),(232,406,.029),(305,347,.014),(411,380,.004)]
    contour=[V(q) for q in contour]
    def edge(t,u):
        x,y,d=cat(contour,t,True);x0,y0=x,y
        x=530+(x-530)*(1-u);y=813+(y-813)*(1-u)
        d+=.34*max(0,u)**1.3+.47*min(0,u)**2
        d+=.008*sin(t*53+u*4.3)*max(.12,1-abs(u-.26)*3)+.006*sin(u*48-t*30)*max(0,u)
        d-=.014*exp(-(u/.065)**2)
        d+=.00138*sin(232*t+u*5.8)*exp(-abs(u)*8)+.0014*sin(167*t+u*6.7)
        return proj(x,y,d)
    for j,(d1,d2,N,matr) in enumerate([(-.35,.028,32,aG),(.028,.259,24,aG),(.259,1.,48,aT)]):
        rows=[[edge(i/268,d1+(d2-d1)*j/N) for i in range(268)] for j in range(N+1)]
        grid(['03 / jawline','04 / gingiva','05 / resonating cavity'][j],rows,matr,p,cap=False,rev=False)
    # two channelled opercula and nine pairs of thin supporting arches.
    for sgn in [-1,1]:
        def cheek(h,q):
            y=195+h*1055
            base=lin(y,[(195,331),(368,282),(526,330),(712,347),(1035,393),(1160,369),(1250,298)])
            x=526+sgn*(base+q*(774-base))
            a=TAU*(h*8.65-.13+.38*q+.085*sin(17*h+.52*sgn))
            f=.064+.12*q**1.55-.024*sin(pi*h)+.04*(h-.4)**2
            f+=.022*(.5+.5*cos(a))**.34+.0044*sin(5*a)*q+.0022*cos(38*q+39*h)
            return proj(x,y+30*q,f)
        rows=[[cheek(j/164,i/41) for i in range(42)] for j in range(165)]
        curvegrid('06 / ribbed listening baffle',rows,aF,p,sgn>0)
        for j in range(8):
            y=[392,521,630,746,854,962,1057,1142][j]
            t=lin(y,[(360,253),(535,327),(762,340),(1100,400),(1221,306)])
            pp=[]
            for i in range(8):
                f=i/7
                xx=526+sgn*(t+270*f)
                yy=y-60*sin(f*pi*.84)+f*22+j*(f-.5)*4
                pp.append(proj(xx,yy,.055+.064*f+.018*cos(pi*f+.27*j)))
            tube('Branchial crest',pp,[(.012*sin(k/8*pi)+.002,.015*sin(k/8*pi)+.001) for k in range(8)],aF,p,16,1,(0,1,0))
        for j in range(5):
            q=cat(contour,(.69 if sgn<0 else .3)+j*.011,True)
            start=int(q[0])+sgn*17
            v=[proj(sgn*x+526,y,f) for x,y,f in [(282+j*14,430,.046),(292+j*15,584,.043),(327+j*12,757,.052),(356+j*10,1032,.025),(338+j*13,1151,.028),(250+j*8,1260,.043)]]
            tube('Jowl / ligament',v,[.002,.005,.0063,.006,.005,.001],aG,p,14,1)
    # cusp path data in texture space, with true out-of-plane bends.
    def tooth(n,coords,depth,thick=None,material=aE):
        cs=[V(q) for q in coords]
        rings=[]
        for j in range(25):
            q=j/24
            x,y,r=cat(cs,q);r=max(.035,r)
            h=cat(cs,min(1,q+.013))-cat(cs,max(0,q-.013))
            w=V((-h.y,h.x)).normalized()
            dz=cat(depth,q)
            row=[]
            for i in range(22):
                angle=i*TAU/22
                ridge=1+.034*sin(6*angle+q*1.37)+.023*sin(11*angle+q*1.32)
                u=r*cos(angle)*ridge
                v=r*sin(angle)*ridge
                row.append(proj(x+u*w.x,y+u*w.y,dz+v*pix*(.89 if thick is None else thick)))
            rings.append(row)
        return grid(n,rings,material,p,subd=1)
    # Lower sabres, traced along the flutes.
    if not a.short_lower:
        for path in [
            [(276,1228,32),(265,1167,43),(276,1063,36),(298,979,24),(326,918,12),(353,864,.38)],
            [(805,1246,28),(796,1179,42),(781,1061,32),(754,964,20),(730,900,11),(709,872,.36)]]:
            tooth('Sickle | hollow tusk',path,[.034,.006,-.039,-.054,-.048,-.046])
    def hook(x,y,x2,y2,r,d0,d1):
        path=[(x,y,r*.71),(x+(x2-x)*.13,y+(y2-y)*.32,r),(x+(x2-x)*.52,y+(y2-y)*.69,r*.53),(x2,y2,.34)]
        tooth('Hook | primary',path,[d0,mix(d0,d1,.64),d1,d1+.004])
    upper=[(222,516,240,596,12),(238,474,251,571,13),(261,446,270,566,15),(278,443,288,548,13),(296,442,308,531,14),(333,423,337,528,17),(379,449,388,553,17),(419,452,435,572,17),(457,458,474,577,15),(496,429,519,587,15),(524,435,530,519,12),(550,435,549,550,15),(583,418,572,546,12),(615,419,595,563,14),(657,427,633,565,17),(676,418,665,555,15),(722,413,717,524,15),(757,426,750,544,14),(785,430,775,556,12),(809,469,792,569,13),(824,499,809,587,13)]
    lower=[(317,1248,375,1134,13),(377,1275,415,1121,18),(426,1300,448,1174,11),(479,1321,475,1171,18),(591,1330,616,1172,17),(683,1290,665,1193,13),(713,1271,673,1163,12),(752,1231,708,1091,17),(445,1149,443,1077,11),(385,1117,393,1027,12),(498,1214,486,1116,11),(541,1215,543,1129,10),(614,1170,605,1079,12)]
    if a.short_lower:
        lower=[(167,1121,185,1080,9),(192,1124,207,1089,10),(209,1154,230,1114,10),(245,1189,261,1146,12),(265,1196,273,1171,6),(289,1220,304,1175,12),(317,1227,331,1196,9),(348,1245,356,1204,10),(363,1259,369,1228,6),(391,1267,405,1213,12),(427,1278,438,1229,11),(449,1281,454,1253,7),(482,1296,484,1235,15),(519,1289,522,1264,6),(561,1293,557,1266,6),(595,1295,587,1243,11),(636,1278,626,1242,9),(671,1264,655,1214,12),(706,1250,693,1206,9),(736,1232,723,1190,9),(768,1212,753,1170,10),(786,1202,778,1170,7),(804,1180,790,1143,9),(835,1152,813,1116,10),(853,1119,832,1083,10),(861,1082,849,1060,6),(879,1052,871,1033,5)]
    for j,(x,y,u,v,r) in enumerate(upper+lower):
        d=.081 if not a.short_lower and j>=len(upper)+8 else .033
        hook(x,y,u,v,r,d+rnd(.001,.012),d-rnd(.038,.057))
    for sgn in [-1,1]:
        for j in range(10):
            y=560+j*55+rnd(-14,14)
            x=523+sgn*rnd(163,204)
            hook(x,y,x-sgn*rnd(39,94),y+(824-y)*.22+rnd(-14,14),rnd(7,16),.143,.107)
    # thread-thin surfaces tensioned between fangs
    if a.short_lower:
        strands=[(310,532,316,1215),(635,564,690,1230),(246,571,259,1176),(391,548,340,1242),(727,531,786,1200),(669,542,753,1183),(383,550,337,1240)]
    else:
        strands=[(310,532,265,978),(635,564,708,902),(246,571,260,1045),(391,548,345,897),(727,531,712,894),(669,542,727,911),(383,550,337,835)]
    for j,(u,v,x,y) in enumerate(strands):
        start=proj(u,v,-.014)
        end=proj(x,y,-.01 if a.short_lower else -.047)
        radius=rnd(.00027,.00062)
        middle=start.lerp(end,.47)+V((.001,-.004,.001))
        pipe('Brine / viscous thread',[start,start.lerp(middle,.04),middle,end],[radius*3,radius*1.4,radius*.6,radius],glass,p,ring=2)
        for t in [rnd(.06,.33),rnd(.63,.92)]:
            c=(start.lerp(middle,t*2) if t<.5 else middle.lerp(end,2*t-1))
            ball('Brine',c,(radius*1.43,radius*1.5,radius*2.46),glass,p,N=12)
    for j in range(7):
        t=rnd(.354,.627)
        v=edge(t,.008);v.y-=.007
        end=v+V((.001,-.011,-rnd(.023,.083)))
        pipe('Dew',[v,v+V((0,-.002,-.01)),end],[.00173,.00074,.00033],glass,p,ring=2)
        ball('Dew',end,(.00094,.00095,.00276),glass,p,N=12)
    # Bind only fixed atlas assets. Mesh vertices stay in real XYZ; camera can move independently.
    for o in list(p.children):
        if o.type=='MESH' and o.active_material in [aC,aF,aT,aG,aE,aV]:
            uvbind(o,p)
    # Spars of the dark rear cranium close gaps outside the principal view
    for side in [-1,1]:
        ball('Temporal ridge',(side*.279,.24,.011),(.098,.13,.258),shell,p,N=36)
    ball('Mandibular shell',(0,.26,-.302),(.24,.1,.094),shell,p,N=40)
    if a.stage in ('full','palm'):gular03(p,edge,proj)

def portrait_light(p):
    lights=[]
    def src(*v):
        q=area('Suture / rim',*v,p=p);lights.append(q)
    src((-.35,-.21,.39),(0,.02,.04),.39,(.33,.63,1),.034,.28)
    src((.34,-.041,.094),(.04,.03,.06),.63,(1,.046,.018),.024,.38)
    src((-.11,.21,.52),(0,0,.03),2.3,(.33,.68,1),.39,.05)
    src((-.042,-.347,-.1),(0,.027,.024),1.02,(.87,.95,1),.031,.011)
    return lights

def gular03(p,edge,project):
    # Deep neck behind the jaw blocks the reflected floor in the raised POV.
    rnd=random.Random(27182)
    ball('Gular / throat base',(0,.31,-.501),(.314,.141,.19),dark,p,N=40)
    ball('Gular / larynx',(0,.575,-.374),(.384,.196,.252),dark,p,N=48)
    for side in (-1,1):
        ball('Gular / brachial shell',(side*.328,.447,-.331),(.241,.148,.355),plate,p,N=40)
        for j in range(8):
            u=j/7.
            x=.081+.086*u
            pts=[(side*(x+.039),.064,-.174),(side*x,.044,-.235+u*.051),(side*(x-.01),.066,-.267+u*.05),(side*(x+.045),.142,-.304+u*.035),(side*(x+.173),.238,-.365+u*.041)]
            tube('Gular / underfold',pts,[.006,.011,.015,.017,.008],flesh if j%3 else plate,p,13,1)
        for j in range(15):
            t=j/14.
            pt=edge(.5-side*(.017+.112*t),-.064)
            start=pt+V((side*.008,.008,-.001))
            tube('Gular / mandibular tendon',[start,pt+V((side*.007,.022,-.009)),pt+V((side*.016,.026,-.022)),(side*(.056+.157*t),.071,-.303+t*.037),(side*(.04+.162*t),.124,-.375+t*.039)],[.001,.005,rnd.uniform(.004,.009),.004,.001],labia if j%3 else flesh,p,12,1)
    # Gravity drains one beaded strand as the head holds still.
    source=edge(.483,.011)+V((0,-.012,-.002))
    bead=ball('Brine / draining bead',source,(.0016,.00154,.00272),glass,p,N=18)
    for f in range(194,242):
        t=max(0.,(f-226.)/24)
        k=lerpkeys(f,[(194,.003),(213,.004),(219,.012),(226,.028)])+.058*t+4.905*t*t
        pose(bead,f,source+V((-.0006,-.006,k*-1.)))
    pipe('Brine / seal',[source,source+V((-.0004,-.003,-.007)),source+V((-.0006,-.0059,-.024))],[.0016,.0009,.00042],glass,p,ring=2)


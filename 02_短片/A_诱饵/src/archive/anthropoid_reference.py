"""Suture v02. Asymmetric bipedal motion, world-space IK and swaying forearm hooks.
The thorax, face, hands and armor are individual three-dimensional parts."""
group('10 • Suture / biped')
rig=obj('SK • world')
pelvis=obj('SK • pelvic hinge',parent=rig)
chest=obj('SK • sternum',parent=rig)
casque=obj('SK • face',parent=rig)
texture=D.images.load(str(ROOT/'分镜'/'V04_制作参考'/'04_全身轮廓方向.png'))
texture.name='Chitin / lines of growth'
def carapace(n,zone,co,rough,shine):
    m,b=base(n,(.018,.015,.013),co,rough,shine,.189)
    a=node(m,'TexCoord',-1310,385)
    scale=node(m,'VectorMath',-1050,375);scale.operation='MULTIPLY'
    offset=node(m,'VectorMath',-865,263);offset.operation='ADD'
    x,y,x2,y2=zone;w,h=texture.size
    scale.inputs[1].default_value=((x2-x)/w,(y-y2)/h,0)
    offset.inputs[1].default_value=(x/w,1-y/h,0.)
    # the tissue axis varies with local length; additional fine displacement
    se=node(m,'SeparateXYZ',-1640,500);feed(m,a.outputs['Generated'],se.inputs[0])
    uv=node(m,'CombineXYZ',-1220,660);feed(m,se.outputs[0],uv.inputs[0]);feed(m,se.outputs[2],uv.inputs[1])
    feed(m,uv.outputs[0],scale.inputs[0]);feed(m,scale.outputs[0],offset.inputs[0])
    tex=node(m,'TexImage',-586,304);tex.image=texture
    feed(m,offset.outputs[0],tex.inputs[0])
    feed(m,tex.outputs[0],b.inputs['Base Color'])
    feed(m,tex.outputs[0],b.inputs['Emission Color']);b.inputs['Emission Strength'].default_value=.197
    micro=noise(m,111,5,.61,.26)
    feed(m,ramp(m,micro,[(.18,.18),(.81,rough+.1)]),b.inputs['Roughness'])
    norm=bump(m,b,micro,.0017,.36)
    bump(m,b,tex.outputs[0],.0036,.41,norm)
    return m
tendon=carapace('Desiccated fibres',(320,422,388,467),.137,.398,.172)
lamina=carapace('Mottled obsidian',(247,218,338,278),.342,.338,.264)
bone=carapace('Exoskeleton / bronze',(256,310,347,369),.23,.462,.109)
fins=carapace('Tympanal webs',(403,224,455,290),.24,.428,.239)
def piece(n,points,r,m,p,ref=(0,1,0),N=18,sd=1):
    return tube(n,points,r,m,p,N,sd,ref,lambda j,t:1+.068*sin(3*t+.44*j)+.037*sin(8*t-.41*j)+.018*cos(17*t-.63*j))
# S-curved spine, pelvis and the slender tension band behind the ribs
piece('Ilium',[(-.137,0,.131),(-.094,0,.081),(-.025,0,.045),(.039,0,-.021),(.16,0,-.098)],[.029,(.24,.129),(.247,.198),(.189,.134),.026],tendon,pelvis,N=24,sd=2)
piece('Obliques',[(-.044,0,-.033),(-.008,0,.112),(.014,0,.237),(.096,0,.344),(.208,0,.516),(.366,0,.552),(.571,0,.473)],[.149,(.169,.144),(.163,.124),(.186,.181),(.267,.274),(.288,.271),(.063,.072)],tendon,chest,N=26,sd=2)
for s in [-1,1]:
    piece('Coxal leaf',[(-.175,.21*s,.201),(-.128,.225*s,.147),(-.047,.225*s,.108),(.035,.22*s,.042),(.133,.216*s,-.012)],[.001,.036,(.061,.084),.053,.0026],lamina,pelvis)
    for k in range(6):
        u=k/5
        pts=[(-.113,s*(.1+.086*u),-.026+.043*u),(-.068+.09*u,.152*s,.089),(.036+.072*u,.15*s,.267),(.155+.092*u,.221*s,.418)]
        piece('Coiled abdominal tensile',pts,[.018,.035,.033,.004],fins if k%3==1 else tendon,chest)
    for k in range(8):
        u=k/7
        pts=[(-.079+.332*u,.023*s,.29+.427*u),(-.115+.344*u,s*(.087+.093*u),.308+.438*u),(-.131+.316*u,s*(.164+.131*u),.239+.408*u),(.007+.287*u,s*(.195+.122*u),.145+.228*u),(.095+.382*u,s*(.133+.077*u),.126+.162*u),(.116+.407*u,.041*s,.13+.151*u)]
        piece('Rib / mineral edge',pts,[.019,.039,.043,.024+.01*u,.027,.01],bone if k%4 else shell,chest)
        pipe('Rib / ventral blade',[(x+.022,y*1.041,z) for x,y,z in pts],[.002,.009,.004,.013,.009,.001],shell,chest,ring=2)
    # Shoulder: three overlapping triangular shields taper rearwards.
    ball('Scapula',(.337,s*.282,.569),(.244,.197,.204),tendon,chest,N=24)
    for j in range(3):
        xoff=.10*j
        pts=[(-.067+xoff,.34*s,.865-.04*j),(.062+xoff,.322*s,.809-.014*j),(.211+xoff,.331*s,.746-.037*j),(.364+xoff,.378*s,.673-.057*j),(.471+xoff,.352*s,.483-.044*j)]
        piece('Mantle / shield',pts,[.003,(.081,.049),(.178,.112),(.12,.093),.0016],lamina,chest,N=23,sd=2)
        pipe('Dry rim',[(x,y+.06*s,z+.031) for x,y,z in pts],[.001,.009,.019,.016,.0004],shell,chest,ring=3)
    for j in range(4):
        x=.068*j
        piece('Mantle spline',[(-.13+x,s*.05,.829),(.064+x,s*.076,.781),(.209+x,s*.159,.684),(.435+x,s*.182,.608)],[.001,.061,.099,.001],lamina,chest)
    # radial muscle cables from the clavicle
    for j in range(7):
        z=.011*j
        pipe('Sternal tendon',[(.374,.06*s,.31+z),(.45,.161*s,.412+z),(.471,.288*s,.56+z),(.355,.39*s,.614+z)],[.007,.012,.013,.003],tendon if j%3 else bone,chest)
piece('Neck / tether',[(.264,0,.5),(.427,0,.623),(.584,0,.651),(.778,0,.575)],[.237,.222,.195,.14],lamina,chest)
# Head, with the four long sabres carried through from the last frame.
piece('Calvarium',[(-.379,0,.181),(-.249,0,.144),(-.091,0,.141),(.057,0,.118),(.213,0,.059),(.292,0,-.018),(.299,0,-.054)],[.002,(.173,.059),(.244,.114),(.245,.141),(.177,.083),(.117,.039),.003],plate,casque,N=32,sd=2)
piece('Mandible',[(-.18,0,.022),(-.133,0,-.012),(-.093,0,-.164),(.009,0,-.21),(.164,0,-.226),(.238,0,-.24)],[.135,.172,.153,(.149,.057),(.105,.036),.004],tendon,casque,N=24)
ball('Gape',(.064,0,-.067),(.077,.111,.136),dark,casque,N=24)
for s in [-1,1]:
    piece('Jaw lift',[(-.154,.15*s,.056),(-.149,.176*s,-.05),(-.068,.164*s,-.133),(.011,.127*s,-.178),(.141,.115*s,-.224)],[.084,.066,.043,.047,.018],lamina,casque)
    for j in range(5):
        u=j/4
        piece('Raked cheek',[(.106,.164*s,.071-u*.17),(.026,.221*s,.057-u*.172),(-.154,s*.195,.121-u*.253),(-.27,s*.212,.172-u*.232)],[.008,.03,.043,.001],fins,casque)
    piece('Fang / dorsal',[(.201,.118*s,.024),(.24,.133*s,-.035),(.273,.128*s,-.126),(.283,.124*s,-.188),(.266,.12*s,-.248)],[.025,.024,.013,.008,.0002],ivory,casque)
    piece('Fang / ventral',[(.174,.091*s,-.213),(.211,.095*s,-.185),(.235,.1*s,-.121),(.216,.116*s,-.069)],[.021,.019,.0086,.0001],ivory,casque)
    for j in range(8):
        x=.145+j*.014;y=s*(.172-j*.018)
        piece('Needles',[(x,y,.024),(x+.022,y,-.014),(x+.028,y,-.081+.015*sin(3*j))],[.014,.011,.0002],ivory,casque,N=9,sd=0)
        piece('Needles',[(x-.04,y*.81,-.214),(x-.018,y*.81,-.178),(x-.022,y*.81,-.134+.018*sin(j))],[.009,.01,.001],ivory,casque,N=9,sd=0)
    pipe('Trailing filament',[(.218,.093*s,-.164),(.201,.089*s,-.248),(.097,.082*s,-.336),(-.078,.094*s,-.402)],[.0034,.002,.00062,.001],glass,casque)
    for j in range(3):
        pipe('Dorsal sensor',[(-.015,.189*s,.13),(-.26,s*.223,.189),(-.47,s*(.24+.023*j),.21+.043*j),(-.74,s*(.28+.063*j),.107+.047*j)], [.009,.006,.003,.00045],plate,casque)

limbs={}
for s in [-1,1]:
    for arm in [False,True]:
        up=obj('SK / deltoid' if arm else 'SK / femur',parent=rig)
        lo=obj('SK / forearm' if arm else 'SK / calf',parent=rig)
        tip=obj('SK / dactyl' if arm else 'SK / instep',parent=rig)
        limbs[s,arm]=up,lo,tip
        for j,b in enumerate((up,lo)):
            w=(.119 if j==0 else .088) if arm else (.145 if j==0 else .106)
            h=(.529 if j==0 else .532) if arm else (.625 if j==0 else .64)
            def offset(q):
                return (-1 if j else 1)*(.042*sin(q*pi)+.014*sin(q*TAU))
            sites=[-.078,.065,.171,.294,.42,.55,.66,.77,.89,.98,1.047]
            radii=[.31,.956,1.121,1.037,.885,.752,.663,.529,.599,.68,.321] if not j else [.418,.827,1.,1.103,.83,.617,.532,.476,.436,.546,.217]
            path0=[(offset(t),s*.028*sin(t*pi),t*h) for t in sites]
            piece('Tension',path0,[(w*d*.93,w*d) for d in radii],tendon,b,N=22,sd=2)
            for k in range(7):
                az=(pi*(.21+.254*k)+.7*j)
                pp=[(x+w*r*.856*sin(az+.731*t),y+w*r*.846*cos(az+.731*t),z) for t,(x,y,z),r in zip(sites,path0,radii)]
                piece('Fibrous spine',pp,[w*(.13 if k%2 else .218)*d for d in radii],bone if k in (2,5) else tendon,b,N=9,sd=1)
            for k,theta in enumerate((-.358,.273,.762)):
                sites2=[.019,.148,.293,.49,.637,.743+.178*k]
                # short tapered secondary planes along the outer skin
                pp=[(offset(t)+w*sin(theta)*(1-t*.57),s*(w*(1-t*.57)*cos(theta)+.036*sin(t*pi)),t*h) for t in sites2]
                piece('Shield / flank',pp,[.002,.042,.063,.048,.026,.001],lamina,b,ref=(1,0,0),N=15,sd=2)
                pipe('Fine rim',[(x,y+s*.041,z) for x,y,z in pp],[.0009,.002,.007,.006,.002,.0003],shell,b,ring=2)
            if j==1:
                piece('Hooked elbow',[(0,.027*s,.164),(-.054,s*.041,.055),(-.111,.066*s,-.027),(-.144,s*.076,-.085)],[.033,.079,.038,.00062],lamina,b)
        if not arm:
            piece('Long instep',[(-.132,0,.261),(-.134,0,.187),(-.118,0,.139),(-.046,0,.069),(.049,0,.053)],[.04,.067,.059,.066,.092],tendon,tip)
            for k in range(-1,2):
                y=k*.089
                v=.173-.021*abs(k)
                piece('Toe',[(0,y*.21,.083),(.025,y*.48,.054),(.087,y,.087),(v,y,.049)],[.047,.05,.04,.023],tendon,tip)
                piece('Hook',[(v-.071,y,.059),(v-.03,y,.077),(v+.016,y,.054),(v+.037,y*.96,.007)],[.014,.026,.017,.00021],ivory,tip)
                for j in range(2):
                    pipe('Tendon',[(-.122,.04*s,.224),(-.079,y*.5,.146),(.032,y*.857,.088),(.118,y,.091)],[.014,.007,.011,.002],lamina,tip)
        else:
            piece('Palm',[(-.004,0,.038),(0,0,.013),(-.013,0,-.042),(-.017,0,-.151),(.015,0,-.169)],[.032,.052,(.069,.058),(.089,.053),.015],tendon,tip)
            for k in range(4):
                y=(k-1.45)*s
                t0=.022*k
                pp=[(.007,y*.014,0),(-.036+.017*k,y*.038,-.104),(-.057+.029*k,y*.068,-.169),(-.072+.042*k,y*.086,-.221),(-.096+.055*k,y*.092,-.258),(-.079+.052*k,y*.091,-.306+.012*k)]
                piece('Fingers',pp,[.014,.023,.029,.017,.023,.019],tendon,tip,N=14)
                x1,y1,z1=pp[-1]
                piece('Claw',[(x1-.018,y1,z1+.036),(x1,y1,z1),(x1+.029,y1*.93,z1-.049),(x1+.09,y1*.864,z1-.069)],[.017,.017,.011,.00031],ivory,tip)
                for z0 in [2,4]:
                    ball('Joint',pp[z0],.024 if z0==2 else .022,lamina,tip,N=14,L=8)
            piece('Opposing thumb',[(.024,.026*s,-.017),(.062,.069*s,-.077),(.121,s*.101,-.107),(.145,s*.112,-.16)],[.039,.032,.027,.009],tendon,tip)
            piece('Thumb / spur',[(.127,s*.11,-.125),(.142,.105*s,-.17),(.124,.107*s,-.239)],[.016,.012,.0001],ivory,tip)
# Motion. A low folded sprint, two contacts, short suspended flights and heavy transfer.
def course(f):
    x,y=motion([(76,-5.01,1.83),(90,-2.614,1.967),(98,-1.166,2.089),(106,.048,2.173),(113,1.154,2.4),(120,2.628,2.64),(132,5.522,2.49),(139,6.94,2.507)],f)
    return V((x,y,0))
def direction(f):
    d=course(f+1.41)-course(f-1.41)
    return Q((0,0,1),atan2(d.y,d.x))
def update(f):
    base=course(f);yaw=direction(f)
    pose(rig,f,base,yaw)
    cad=16.6
    phase=(f-104.4)/cad
    a=TAU*phase
    bounce=-.117*cos(2*a)+.026*sin(a)+.018*cos(4*a-.5)
    hip=V((-.09,.048*cos(a),1.126+bounce))
    spin=.268*sin(a+pi*.58)
    pose(pelvis,f,hip,(.086*cos(a),.083*sin(2*a)-.08,spin))
    torso=Euler((-.116*sin(a+.52),.179*sin(2*a-.73)+.045,-spin*.71-.144)).to_quaternion()
    pose(chest,f,hip,torso)
    neck_anchor=hip+torso@V((.727,0,.556+.018*sin(a)))
    pose(casque,f,neck_anchor,(-.087*cos(a),.052+.094*cos(2*a+.21),-.37+.08*cos(a)))
    for s in [-1,1]:
        up,lo,toe=limbs[s,False]
        cycle=phase+.132+(0 if s<0 else .5)
        start=f-(cycle%1)*cad
        u=cycle%1
        stance=.276
        def plant(t):
            freeze=t+cad*stance*.5
            return course(freeze)+direction(freeze)@V((.151,s*.165,0))
        t=clamp((u-stance)/(1-stance))
        fp=yaw.inverted()@(plant(start).lerp(plant(start+cad),smooth(t*t*.45+t*.55))-base)
        fp.z=.41*sin(t*pi)**1.4
        fp.x-=.118*sin(TAU*t)
        fp.y+=s*.084*sin(pi*t)
        tip_q=Euler((.038*s,1.07*sin(pi*t)**2+.236*sin(t*TAU),s*.128)).to_quaternion()
        pose(toe,f,fp,tip_q)
        ankle=fp+tip_q@V((-.129,0,.227))
        origin=hip+pelvis.rotation_euler.to_quaternion()@V((.015,s*.173,-.018))
        # frontal bend of knees
        solve(up,lo,origin,ankle,V((1.,.238*s,.05)),.625,.64)
        ua,la,fist=limbs[s,True]
        shoulder=hip+torso@V((.341,.351*s,.573))
        shift=cos(a+.16)*(-s)
        # long pendulum arms sweep to the REAR of the weight-bearing leg
        theta=-1.14*shift-.218
        psi=theta+.599+.18*sin(a)
        elbow=shoulder+V((.53*sin(theta),.137*s,-.53*cos(theta)))
        wrist=elbow+V((.523*sin(psi),s*.056,-.523*cos(psi)))
        segment(ua,shoulder,elbow,.529)
        segment(la,elbow,wrist,.532)
        pose(fist,f,wrist,(s*.244,-.361*shift-.068,.35*s))
def segment(o,start,end,length):
    d=(end-start).normalized();x=V((0,1,0)).cross(d).normalized();y=d.cross(x).normalized()
    rot=Matrix((x,y,d)).transposed().to_quaternion()
    pose(o,frame,start,rot,(1.,1.,(end-start).length/length))
def solve(upper,lower,a,b,pole,L,H):
    v=b-a;d=v.normalized()
    axis=(pole-d*d.dot(pole)).normalized()
    r=(L**2-H**2+v.length**2)*.5/v.length
    j=a+d*r+axis*sqrt(max(.007,L**2-r*r))
    segment(upper,a,j,L)
    segment(lower,j,b,H)
for frame in range(78,140):
    update(frame)
pose(rig,77,(-5.8,2.1,-3.3))
pose(rig,140,(7.5,2.57,-3.3))


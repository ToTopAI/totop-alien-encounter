"""Suture v02. Four-point traction, world-space IK and swaying forearm hooks.
The thorax, face, hands and armor are individual three-dimensional parts."""
group('10 • Suture / biped')
rig=obj('SK • world')
pelvis=obj('SK • pelvic hinge',parent=rig)
chest=obj('SK • sternum',parent=rig)
casque=obj('SK • face',parent=rig)
texture=D.images.load(str(ROOT/'分镜'/'V04_制作参考'/'05_四肢着地.png'))
texture.name='Chitin / lines of growth'
def carapace(n,zone,co,rough,shine):
    m,b=base(n,(.018,.015,.013),co*.65,rough,shine*.58,.26)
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
    feed(m,tex.outputs[0],b.inputs['Emission Color']);b.inputs['Emission Strength'].default_value=.117
    micro=noise(m,111,5,.61,.26)
    feed(m,ramp(m,micro,[(.18,.369),(.81,rough+.136)]),b.inputs['Roughness'])
    norm=bump(m,b,micro,.0032,.47)
    bump(m,b,tex.outputs[0],.0051,.58,norm)
    return m
tendon=carapace('Desiccated fibres',(166,744,195,802),.13,.422,.154)
lamina=carapace('Mottled obsidian',(284,559,405,624),.24,.369,.227)
bone=carapace('Exoskeleton / bronze',(478,714,548,774),.16,.438,.14)
fins=carapace('Tympanal webs',(667,573,732,629),.14,.382,.228)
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
        piece('Rib / mineral edge',pts,[.019,.039,.043,.024+.01*u,.027,.01],bone if k%5 else tendon,chest)
        pipe('Rib / ventral blade',[(x+.022,y*1.041,z) for x,y,z in pts],[.002,.009,.004,.013,.009,.001],shell,chest,ring=2)
    # Shoulder: three overlapping triangular shields taper rearwards.
    ball('Scapula',(.337,s*.282,.569),(.244,.197,.204),tendon,chest,N=24)
    for j in range(2):
        xoff=.153*j
        pts=[(-.029+xoff,.34*s,.72-.05*j),(.105+xoff,.322*s,.726-.034*j),(.211+xoff,.331*s,.746-.037*j),(.364+xoff,.378*s,.673-.057*j),(.461+xoff,.404*s,.438-.044*j)]
        piece('Mantle / shield',pts,[.003,(.081,.049),(.184,.109),(.133,.112),.0016],lamina,chest,N=23,sd=2)
        pipe('Dry rim',[(x,y+.06*s,z+.031) for x,y,z in pts],[.001,.009,.019,.016,.0004],shell,chest,ring=3)
    for j in range(4):
        x=.051*j
        piece('Mantle spline',[(-.13+x,s*.05,.703),(.064+x,s*.076,.716),(.209+x,s*.159,.684),(.435+x,s*.182,.608)],[.001,.061,.099,.001],lamina,chest)
    # radial muscle cables from the clavicle
    for j in range(7):
        z=.011*j
        pipe('Sternal tendon',[(.374,.06*s,.31+z),(.45,.161*s,.412+z),(.471,.288*s,.56+z),(.355,.39*s,.614+z)],[.007,.012,.013,.003],tendon if j%3 else bone,chest)
piece('Neck / tether',[(.264,0,.5),(.427,0,.623),(.584,0,.651),(.778,0,.575)],[.237,.222,.195,.14],lamina,chest)
# The teeth on the full body use the same variant as the macro head.
piece('Calvarium',[(-.379,0,.181),(-.249,0,.144),(-.091,0,.141),(.057,0,.118),(.213,0,.059),(.292,0,-.018),(.299,0,-.054)],[.002,(.173,.059),(.244,.114),(.245,.141),(.177,.083),(.117,.039),.003],plate,casque,N=32,sd=2)
piece('Mandible',[(-.18,0,.022),(-.133,0,-.012),(-.093,0,-.164),(.009,0,-.21),(.164,0,-.226),(.238,0,-.24)],[.135,.172,.153,(.149,.057),(.105,.036),.004],tendon,casque,N=24)
ball('Gape',(.064,0,-.067),(.077,.111,.136),dark,casque,N=24)
for s in [-1,1]:
    piece('Jaw lift',[(-.154,.15*s,.056),(-.149,.176*s,-.05),(-.068,.164*s,-.133),(.011,.127*s,-.178),(.141,.115*s,-.224)],[.055,.052,.029,.027,.013],lamina,casque)
    for j in range(5):
        u=j/4
        piece('Raked cheek',[(.106,.164*s,.071-u*.17),(.026,.221*s,.057-u*.172),(-.154,s*.195,.121-u*.253),(-.27,s*.212,.172-u*.232)],[.008,.03,.043,.001],fins,casque)
    if not a.short_lower:piece('Fang / ventral',[(.174,.091*s,-.213),(.211,.095*s,-.185),(.235,.1*s,-.121),(.216,.116*s,-.069)],[.026,.024,.0096,.0001],ivory,casque)
    for j in range(8):
        x=.128+.11*sin((j/7)*1.49);y=s*(.119-j*.0155)
        piece('Needles',[(x,y,.024),(x+.022,y,-.014),(x+.028,y,-.059+.010*sin(3*j))],[.009,.007,.0002],ivory,casque,N=9,sd=0)
        piece('Needles',[(x-.04,y*.81,-.214),(x-.018,y*.81,-.178),(x-.022,y*.81,-.143+.014*sin(j))],[.01,.007,.001],ivory,casque,N=9,sd=0)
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
            w=(.115 if j==0 else .085) if arm else (.132 if j==0 else .089)
            h=(.617 if j==0 else .77) if arm else (.544 if j==0 else .537)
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
                piece('Shield / flank',pp,[.002,.038,.048,.037,.02,.001],lamina,b,ref=(1,0,0),N=15,sd=2)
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
            # A fan of articulated fingers; tip empty is a ground-space brace.
            piece('Carpus',[(-.073,0,.283),(-.051,0,.229),(-.031,0,.196),(.015,0,.134),(.083,0,.106)],
              [(.034,.039),(.066,.065),(.084,.063),(.113,.045),(.107,.018)],tendon,tip,ref=(0,1,0))
            for k in range(4):
                sy=(k-1.5)*s;spread=sy*.136
                length=[.195,.257,.241,.168][k]
                pp=[(-.058,.022*sy,.231),(-.015,.042*sy,.179),(.051,.069*sy,.128),(.094,.087*sy,.135),
                    (length*.715,spread*.866,.092),(length*.848,spread,.077),(length,spread*1.02,.064)]
                piece('Grip / Digit',pp,[.017,.025,.032,.032,.024,.026,.022],tendon,tip,N=15,sd=2)
                for off in (-.012,.012):
                    pipe('Waxed tendon',[(x,y+off,z+.017) for x,y,z in pp],[.002,.007,.005,.004,.003,.004,.002],lamina,tip,ring=2)
                for j in (3,5):ball('Bone / pad',pp[j],(.032,.028,.031),fins,tip,N=12,L=8)
                piece('Cutting claw',[(length-.022,spread,.072),(length+.01,spread*1.03,.08),(length+.047,spread*1.027,.054),(length+.071,spread*1.04,.023),(length+.076,spread*1.03,.003)],
                  [.022,.025,.018,.008,.00034],ivory,tip)
            piece('Opposition',[(-.044,.029*s,.175),(-.091,.093*s,.119),(-.13,.176*s,.096),(-.136,.21*s,.061)],[.037,.036,.025,.016],fins,tip)
            piece('Hook',[(-.149,.198*s,.087),(-.142,.219*s,.047),(-.116,.221*s,.002)],[.016,.011,.0004],ivory,tip)
# Motion. A low folded sprint, two contacts, short suspended flights and heavy transfer.

# Bone alignment has a stable, laterally oriented bend axis.
def segment(o,start,end,length):
    d=(end-start).normalized();x=V((0,1,0)).cross(d).normalized();y=d.cross(x).normalized()
    rot=Matrix((x,y,d)).transposed().to_quaternion()
    pose(o,frame,start,rot,(1,1,(end-start).length/length))
def solve(upper,lower,a,b,pole,L,H):
    v=b-a;d=v.normalized();axis=(pole-d*d.dot(pole)).normalized()
    r=(L**2-H**2+v.length**2)*.5/v.length
    j=a+d*r+axis*sqrt(max(.003,L**2-r*r))
    segment(upper,a,j,L)
    segment(lower,j,b,H)
    return j
def course(f):
    x,y=motion([(76,-5.01,2.166),(90,-2.792,2.138),(98,-1.095,2.373),(103,-.316,2.302),(107,.093,2.316),(111,.53,2.337),(117,1.622,2.5),(125,3.558,2.55),(139,7.012,2.478)],f)
    return V((x,y,0))
def direction(f):
    d=course(f+1.48)-course(f-1.48)
    return Q((0,0,1),atan2(d.y,d.x))
# Contacts at the crossing.  The far hand braces just before the forequarter load.
contacts={(-1,True):[85,101,116,128,140],(1,True):[90,105,121,134,147],(-1,False):[88,104,119,132,145],(1,False):[82,99,113,125,138]}
def contact(s,arm,f):
    track=contacts[s,arm]
    if f<track[0]:track=[track[0]-14]+track
    if f>=track[-1]:track=track+[track[-1]+13]
    i=next(i for i in range(len(track)-1) if track[i]<=f<track[i+1])
    start,end=track[i:i+2];dur=end-start
    stance=6.8 if 99<=start<=105 else max(3.4,(dur*.314))
    def land(when):
        off=V((.651 if arm else -.128,.53*s if arm else .249*s,0))
        if arm and when==101:off=V((.787,-.487,0))
        if arm and when==105:off=V((1.022,.364,0))
        if not arm and when==104:off=V((-.015,-.156,0))
        if not arm and when==99:off=V((-.302,.326,0))
        tt=when+(.48*stance if when!=101 else .238*stance)
        return course(tt)+direction(tt)@off
    t=clamp((f-start-stance)/(dur-stance))
    v=land(start).lerp(land(end),smooth(t))
    v.z+=(.289 if arm else .343)*sin(t*pi)**1.66
    v.y+=s*(.187 if arm else .089)*sin(t*pi)**1.5
    if not arm:v.x-=.106*sin(t*TAU)
    return v,t
def update(f):
    origin=course(f);q=direction(f)
    pose(rig,f,origin,q)
    a=(f-105.93)*TAU/15.54
    flatten=exp(-((f-106.61)/5.807)**2)
    hip=V((-.161,.058*cos(a),.873-.064*cos(2*a)-.019*flatten))
    spin=.139*sin(a+pi*.42)
    pose(pelvis,f,hip,(.058*cos(a),.02,spin))
    torso=Euler((-.09*sin(a-.84),-.034*sin(2*a-.67)-.082*flatten,-.215*flatten+.097*sin(a+.1))).to_quaternion()
    pose(chest,f,hip,torso,(1.12,1.,1.16))
    neck_anchor=hip+torso@V((.885,-.035,.545+.014*sin(a)))
    pose(casque,f,neck_anchor,(-.06*cos(a),.093+.076*cos(2*a+.619),-1.059*flatten-.248),1.085)
    for s in [-1,1]:
        up,lo,toe=limbs[s,False]
        floorpt,t=contact(s,False,f)
        fp=q.inverted()@(floorpt-origin)
        tip_q=Euler((.013*s,.951*sin(pi*t)**2+.162*sin(t*TAU),s*.229)).to_quaternion()
        pose(toe,f,fp,tip_q)
        ankle=fp+tip_q@V((-.129,0,.227))
        start=hip+pelvis.rotation_euler.to_quaternion()@V((.015,s*.173,-.018))
        solve(up,lo,start,ankle,V((1.,.68*s,-.08)),.544,.537)
        ua,la,hand=limbs[s,True]
        shoulder=hip+torso@V((.347,.342*s,.655))
        ground,t=contact(s,True,f)
        place=q.inverted()@(ground-origin)
        ha=Euler((.079*s*sin(pi*t),.419*sin(TAU*t)-.155*sin(pi*t),s*.191+.33*sin(t*pi))).to_quaternion()
        wrist=place+ha@V((-.053,0,.224))
        elbow=solve(ua,la,shoulder,wrist,V((-.998,s*.496,.02)),.617,.77)
        pose(hand,f,place,ha)
for frame in range(78,140):update(frame)
pose(rig,77,(-5.8,2.1,-3.3))
pose(rig,140,(7.5,2.57,-3.3))
# Narrow sources emphasize ridges without illuminating the set during the wide shot
for name,loc,target,color,energy,size,wide in [
    ('White edge',(-.241,3.399,1.748),(.23,2.073,1.374),(.56,.833,1),11.45,.251,.616),
    ('Warning rim',(1.812,2.295,1.826),(.57,1.839,1.324),(1,.085,.032),6.8,.194,.736),
    ('Hatch bounce',(.578,.078,1.139),(.463,2.109,1.296),(.839,.84,.814),2.982,.357,.275)]:
    l=area(name,loc,target,energy,color,size,wide)
    for f,m in [(90,0),(98,.3),(105,1),(109,1),(116,.525),(126,0)]:key(l.data,'energy',f,energy*m)
for f,d in [(90,.314),(98,.171),(103,.104),(111,.104),(119,.182),(127,.314)]:
    key(sc.render,'motion_blur_shutter',f,d)


for ob in list(casque.children):
    if ob.type=='MESH' and ob.active_material==ivory:
        if not D.materials.get('Enamel / raking light'):
            lit=ivory.copy();lit.name='Enamel / raking light'
            lit.node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value=(.58,.521,.388,1.)
            lit.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=.063
        ob.data.materials[0]=lit


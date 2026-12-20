"""Shot F01: The freight junction. No angle change or compositing cut."""
def motion(k,f):
    if f<=k[0][0]:return V(k[0][1:])
    if f>=k[-1][0]:return V(k[-1][1:])
    for i in range(len(k)-1):
        a,b=k[i],k[i+1]
        if a[0]<=f<=b[0]:
            p,q=k[max(i-1,0)],k[min(i+2,len(k)-1)]
            dur=b[0]-a[0];s=(f-a[0])/dur;u=1-s
            def slope(x,y,z,c):
                t0=max(1,y[0]-x[0]);t1=max(1,z[0]-y[0])
                v=(y[c]-x[c])/t0;w=(z[c]-y[c])/t1
                if v*w<=0:return 0.
                return 2*v*w/(v+w)
            return V([a[j]*u*u*(1+2*s)+b[j]*s*s*(3-2*s)+dur*(s*u*u*slope(p,a,b,j)-s*s*u*slope(a,b,q,j)) for j in range(1,len(a))])
def path(f):
    x,y,z=motion([(0,.0,-11.83,1.553),(16,.082,-8.32,1.572),(29,-.093,-5.56,1.48),(43,.126,-2.66,1.56),(52,-.274,-.954,1.431),(59,-.403,-.361,1.063),(64,-.287,-.309,.929),(71,-.068,-.327,.976),(78,.018,-.343,.984),(85,.014,-.369,.936),(94,.136,-.163,1.026),(99,.202,-.201,.916),(106,.358,-.238,.782),(114,.32,-.231,.818),(120,.088,-.243,.94),(139,.216,.004,1.033),(148,.12,-.061,1.052),(155,-.017,-.053,.996),(158,.052,-.179,.935),(166,.144,-.301,.864),(180,.168,-.26,.689),(190,.159,-.24,.655),(199,.163,-.25,.687),(212,.161,-.286,.805),(220,.162,-.314,.837),(231,.165,-.296,.838),(241,.148,-.287,.836)],f)
    pitch,yaw,roll=motion([(0,-3,2.1,-2.5),(13,-.7,-1.8,1.),(24,-7,-4.2,2.),(33,-1.4,2.6,-2),(43,-3.,1.,.4),(53,-13,-2.5,7.6),(59,-13.5,-15.8,10),(64,-8,-9.1,6.5),(72,-6.7,-2,2.2),(79,-9.2,-1.6,.0),(85,-8,-9.4,-3),(93,.2,-17.57,2.9),(100,-1.03,1.81,1.4),(105,1.8,.5,.4),(110,-.32,-12.963,-1.3),(120,-5.1,-36.4,-2.91),(129,-3.68,-47.9,-1.46),(141,-4.4,-51.5,-.36),(146,-.85,-45.4,.81),(151,.53,-31.4,1.28),(153,.68,-20.71,1.37),(155,1.54,.23,.8),(158,-3.2,5.84,-4.63),(162,-28.1,2.6,-5.3),(168,-65.75,-1.4,-3.2),(178,-75.8,-2.67,.2),(187,-76.6,-2.38,1.21),(194,-75.56,-1.1,1.9),(200,-64,-.1,2.9),(207,-42.,-1.54,2.5),(215,3.13,-1.81,-.51),(220,1.44,-.47,-1.8),(225,1.89,.73,-.36),(235,1.09,.44,.4),(241,2.,.1,.8)],f)
    run=1-smooth((f-48)/14)
    a=(f-2)*TAU/14.48
    x+=run*(.051*sin(a)+.008*sin(3*a))
    z+=run*(-.048*cos(a*2)-.008*cos(a*4))+.003*sin(f*.196)
    y+=run*.014*sin(2*a)
    roll+=run*(3.276*sin(a-.12)+1.018*cos(a*2))
    pitch+=run*(2.663*sin(a*2-.4)+.873*sin(a*4+.3))
    yaw+=run*(2.587*sin(a+.84)+.39*sin(3*a))
    h=lerpkeys(f,[(0,.62),(56,.64),(63,.39),(76,.26),(90,.41),(117,.21),(141,.13),(155,.33),(157,.83),(166,.31),(185,.081),(214,.154),(216,.64),(222,.147),(236,.051)])
    pitch+=h*(.6*sin(f*1.202)+.6*sin(f*.44)+.39*sin(f*2.04))
    yaw+=h*(.39*cos(f*1.31)+.69*sin(f*.39));roll+=h*.73*cos(f*.979)
    return (x,y,z,pitch,yaw,roll)
def palm(f):
    cycle=(f-2)*TAU/14.48
    if f<=55:
        swing=.5+.5*cos(cycle+.32)
        hp=V((-.244+.099*swing,.217+.126*swing,-.426+.288*swing+.011*sin(cycle)))
        hq=Euler((-.324+.196*swing,-.772+.327*swing,1.867-.211*swing)).to_quaternion()
        return hp,hq,0.,.68,1.
    hp=motion([(55,-.244,.202,-.398),(64,-.116,.193,-.343),(69,-.021,.235,-.147),(75,.008,.262,-.063),(80,.007,.258,-.052),(83,-.021,.257,-.073),(86,-.084,.195,-.14),(88,-.038,.288,-.105),(90,.021,.449,-.063),(94,.043,.523,-.101),(100,-.049,.398,-.201),(108,-.119,.279,-.34),(122,-.172,.236,-.463)],f)
    x,y,z=motion([(55,-.38,.34,1.63),(64,.122,.284,.31),(73,.198,.226,.192),(80,.171,.123,.186),(83,.112,.062,-.032),(86,-.279,.15,-.55),(89,-.819,.21,-.141),(93,-1.363,.06,-.269),(98,-1.431,-.108,-.146),(111,-1.23,-.484,.056)],f)
    if 86<f<98:
        # The arm carries the puck forward. Just before release the wrist turns
        # palm-up, then the fingertips and hand pass underneath the free disk.
        catch=lerpkeys(f,[(86,0.),(88,1.),(93,1.),(98,0.)])
        rx0,ry0,rz0=motion([(86,-.34,.15,-.55),(88,-1.15,.078,-.504),
            (89,-1.487,.04,-.447),(90,-1.723,.005,-.408),(91,-1.821,-.003,-.352),
            (93,-1.642,-.03,-.311),(98,-1.431,-.108,-.146)],f)
        x=mix(x,rx0,catch);y=mix(y,ry0,catch);z=mix(z,rz0,catch)
        hp+=motion([(86,0,0,0),(88,0,0,.004),(89,0,0,0),(90,-.023,-.008,-.051),
                    (91,-.042,-.019,-.081),(93,-.052,-.034,-.087),(96,-.019,-.008,-.032),(98,0,0,0)],f)
    hq=Euler((x,y,z)).to_quaternion()
    return hp,hq,lerpkeys(f,[(82,0),(86,.05),(91,1.),(97,.89),(109,.371)]),lerpkeys(f,[(71,.49),(76,0.),(80,1.),(84,.44)]),0.
# physical LED pulse tracks acoustic pulses
pulses=[79,86,101,108,124,131,146,154,168,175,190,197,212,219,234]
def beacon(f):
    return max(max(0.,min(1.,(f-b+1)*1.38,(b+3.45-f)*.54)) for b in pulses)
def aim(f):
    return path(f)
boot1=make_boot(-1);boot2=make_boot(1)
for b,x,y,turn in [(boot1,-.043,-.228,.131),(boot2,.336,-.153,-.143)]:
    b.rotation_euler.z=turn;b.location=(x,y,.003)
    pose(b,59,(x,y,-1.7));pose(b,61,(x,y,.003))
def bounces(f):
    # short flight back from the recess, impact frame 155, first floor contact 165
    if f<=155:
        t=clamp((f-142)/13)
        q=V((mix(4.524,-.165,t),mix(3.55,.465,t),mix(.613,1.104,t)+1.436*t*(1-t)))
        r=Q(V((.24,.38,1)).normalized(),(f-155)*.508)@Euler((.16,-.435,.184)).to_quaternion()
        return q,r
    points=[(155,-.165,.465,1.104),(165,.112,.095,.055),(171,.161,.039,.049),(174,.174,.026,.027),(176,.18,.014,.017),(183,.186,.005,.01356),(243,.186,.005,.01356)]
    x,y,z=motion(points,f)
    for i,(k1,k2) in enumerate(zip(points,points[1:])):
        t0,t1=k1[0],k2[0]
        if t0<=f<=t1:
            t=(f-t0)/(t1-t0);z=mix(k1[3],k2[3],t)+(9.81*.5*((t1-t0)/24)**2*t*(1-t) if i<4 else 0)
            if i==0:x=mix(k1[1],k2[1],t);y=mix(k1[2],k2[2],t)
            break
    ang=lerpkeys(f,[(155,0),(165,2.74),(171,4.22),(177,5.84),(184,6.11)],False)
    # orient the broad plate towards the eye as the spin decays
    pitch=lerpkeys(f,[(155,.16),(161,-.138),(165,-.65),(168,-1.93),(171,-2.28),(174,-1.306),(176,-1.66),(179,-1.521),(182,-1.571)])
    bank=lerpkeys(f,[(155,-.435),(163,.313),(168,-.38),(172,.207),(177,-.022),(181,0)])
    return V((x,y,z)),Q((1,0,0),pitch)@Q((0,0,1),bank)@Q((0,1,0),ang)
def toss(f):
    if f<=89:return release
    if f<=142:
        t=(f-89)/24
        start,spin=release
        u=start+V((3.426*t,4.379*t,1.056*t-4.905*t*t))
        if u.z<.06:
            t1=(1.056+sqrt(1.056**2+2*9.81*(start.z-.06)))/9.81
            u.z=.06+max(0.,1.247*(t-t1)-4.905*(t-t1)**2)
        if t>.518:u.x=min(4.621,u.x);u.y=min(3.31,u.y-.56*(t-.518))
        if f>=118:u=motion([(118,4.412,3.31,.06),(125,4.615,3.36,.097),(137,4.84,3.21,.383),(142,4.524,3.55,.613)],f)
        return u,Q(V((-.825,.409,-.34)).normalized(),10.6*t)@spin
    return bounces(f)
cam.data.dof.use_dof=True
cam.data.dof.aperture_blades=7
cam.data.dof.aperture_ratio=1.
for f in range(0,242):
    cp,cq=cam_pose(f,*path(f))
    hp,hq,spread,pressval,clampval=palm(f)
    hand_pose(f,hp,hq,spread,pressval,clampval)
    if f<57:pose(puck,f,(.19,5.26,-1.2),Q())
    elif f<=89:
        hold(f,cp,cq,hp,hq)
        release=cp+cq@hp,cq@hq
    else:
        pos,rot=toss(f)
        pose(puck,f,pos,rot)
    if f in (54,56,57,58,112,114):
        pose(glove,f,sz=0.001 if f==56 or f==57 or f==114 else 1.)
    intensity=beacon(f)
    key(ledbs.inputs['Emission Strength'],'default_value',f,.056+6.*intensity)
    key(hotbs.inputs['Emission Strength'],'default_value',f,.085+26*intensity)
    key(diode.data,'energy',f,.00039+.053*intensity)
    key(press,'location',f,(.008,0,.0183-pressval*.002))
    # narrow chase light follows a half step behind the eyes
    tilt=lerpkeys(f,[(0,1.6),(54,-4),(69,-11),(79,-10),(93,3.16),(108,2),(132,-2),(147,3.),(155,-1.),(164,-6),(177,2.7),(189,4.16),(200,-13.),(212,-18),(218,-2.2),(228,-6)])
    pan=lerpkeys(f,[(0,3.),(60,4.),(71,-13.),(81,-14.5),(92,-2.),(145,-2.7),(155,-14.84),(167,-7.2),(189,-8.55),(217,-8.4),(229,-12.8)])
    amt=lerpkeys(f,[(4,1.),(51,.75),(70,.17),(88,.26),(111,.56),(148,.41),(155,.08),(176,.2),(210,.11),(215,.016),(233,.009)])
    pose(torch,f,rot=(rad(tilt+amt*(6.8*cos(f*.36)+4.5*sin(f*.82))),rad(-pan+amt*7.6*sin(f*.42+.34)),0.))
    key(torch.data,'energy',f,lerpkeys(f,[(1,9.58),(54,5.757),(61,1.52),(69,.082),(83,.138),(97,6.),(127,8.85),(144,1.45),(153,1.412),(155,.471),(166,1.728),(181,2.363),(197,.966),(206,.07),(216,.043),(234,.028)]))
    key(fill.data,'energy',f,lerpkeys(f,[(1,.068),(70,.04),(93,.12),(147,.29),(154,.372),(161,.13),(170,.069),(204,.013),(216,.004)]))
    focus=lerpkeys(f,[(1,4.18),(45,3.66),(63,.758),(70,.32),(75,.267),(81,.251),(88,.367),(95,2.12),(107,2.102),(126,4.826),(147,3.73),(155,.78),(166,.839),(189,.77),(206,.673),(214,.359),(220,.34),(235,.325)])
    if 145<=f<156:
        focus=max(.466,(pos-cp).length)
    key(cam.data.dof,'focus_distance',f,focus)
    key(cam.data.dof,'aperture_fstop',f,lerpkeys(f,[(1,2.1),(57,2.6),(69,5.8),(86,5.9),(96,2.32),(142,1.95),(158,3.17),(198,2.5),(212,4.1),(221,6.2)]))
    key(cam.data,'lens',f,lerpkeys(f,[(1,19.1),(57,20.5),(79,21.08),(98,19.761),(142,22.04),(167,21.66),(185,30.18),(201,22.85),(225,22.48)]))
# Between display frames, keep the puck firmly fixed in the glove frame.
# This also holds during samples either side of the shutter centre.
lock=puck.constraints.new('COPY_TRANSFORMS')
lock.name='Palm contact  /  release at 89'
lock.target=glove
lock.owner_space='WORLD';lock.target_space='WORLD'
for t,k0 in [(84,0.),(85,1.),(89,1.),(89.01,0.)]:key(lock,'influence',t,k0)
group('09 • Reverse reveal')
close=obj('SUTURE / macro station')
face(close)
specs=portrait_light(close)
for f in range(190,242):
    h=lerpkeys(f,[(190,0),(198,.03),(206,.2),(211,.24),(215,.48),(218,1.),(224,.926),(235,.96)])
    loc=motion([(190,.17,.202,1.13),(199,.163,.127,1.007),(209,.17,.089,.91),(216,.169,.026,.849),(221,.166,.031,.845),(236,.161,.035,.848)],f)
    pose(close,f,loc,(rad(-1.3+.29*sin(.4*f)),rad(1.1*sin(.164*f)),rad(.22*cos(f*.1))),sz=.883)
    for li,peak in zip(specs,[.39,.63,2.3,1.02]):key(li.data,'energy',f,peak*h)
    for mt,ei in [(aC,.31),(aF,.43),(aG,.33),(aT,.29),(aE,.43),(aV,.28)]:
        key(mt.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'],'default_value',f,h*ei)
pose(close,188,(.161,.86,5.73))
if a.stage=='full':
    loadfile('runner.py')
if a.stage in ('full','palm'):
    loadfile('bolts.py')


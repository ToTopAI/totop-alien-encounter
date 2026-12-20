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
def lip(t,d=0):
    s=sin(t);c=cos(t)
    return V(((.103+d)*s*(1-.062*c-.042*cos(t*2)), .018-.036*c*c-.007*c+.0023*cos(t*19)+.0031*sin(7*t-.36)+.003*sin(t)+d*.53, -.037+(.138+d)*c-.013*cos(2*t)+.003*cos(9*t+.42)+.0027*sin(5*t-.5)))
def face(p):
    def ring(n,fn,rad,material,N=68):
        return pipe(n,[fn(i*TAU/N) for i in range(N)], [rad(i*TAU/N) for i in range(N)] if callable(rad) else rad,material,p,True,4,3)
    # continuous dark cavity, sculpted concentrically towards the throat
    for index,matr in enumerate((dark,labia)):
        rows=[]
        for j in range(31):
            row=[]
            for i in range(112):
                t=i*TAU/112;d=j/30
                v=lip(t,.0 if index==0 else .086*(1-d))
                if index==0:
                    v.y+=.23*d**1.55+.003*sin(49*d+t*4)*sin(d*pi)
                    v.x*=1-.99*d;v.z=-.042+(v.z+.042)*(1-.99*d)
                else:
                    v.y+=.12*(1-d)**1.8+.004*sin(6*t+d*14)
                row.append(v)
            rows.append(row)
        grid('Vocal funnel' if not index else 'Face / radial fold',rows,matr,p,cap=False,rev=True)
    ring('Iris / gum bed',lambda t:lip(t,-.005),.014,gums)
    ring('Labial ridge',lambda t:lip(t,.005)+V((0,-.015,0)),lambda t:.0115+.004*abs(sin(t))+.0013*sin(19*t),labia)
    for j in range(4):
        ring('Facial ligature',lambda t:lip(t,.014+j*.005)+V((0,-.013+j*.0028,0)),.002+.00038*j,shell if j==1 else flesh)
    def fang(q,v,w,r,L,name):
        # curved, fluted from root to needle
        vs=[q+v*(t*L)+w*(.34*L*(t**2.25)-.05*t*L) for t in (0,.12,.24,.49,.72,.89,.98,1)]
        rr=[r*b for b in (.74,1.02,1,.80,.52,.28,.09,.015)]
        tube(name,vs,rr,ivory,p,14,1,(1,0,0),lambda j,a:1+.047*sin(a*5+j*.13))
    for sign in (-1,1):
        for k in range(16):
            t=sign*((k+.5)/16*pi+rng(-.017,.017))
            s,c=sin(t),cos(t)
            f=lip(t,-.005)
            u=V((-s*rng(.54,.86),-.34,-c*1.57)).normalized()
            g=f-u*.008+V((0,-.004,0))
            baseR=rng(.0086,.0106)
            length=(.034+.011*abs(c)+.008*cos(t*6)+rng(-.005,.004))
            if k in (3,12):length=.081 if k==3 else .067;baseR=.013
            if k in (2,13):length=.07
            if k in (7,8,9):length*=.54
            fang(g,u,V((0,1,0)),baseR,length,'Outer / canine')
            ball('Chromatic root',g,(.011,.009,.0105),gums,p,N=14)
        for k in range(13):
            t=sign*((k+.44)/13*pi)
            q=lip(t,-.014)+V((0,.019,0))
            fang(q,V((-sin(t)*.62,-.6,-cos(t))).normalized(),V((0,1,0)),.0068,rng(.029,.057),'Lateral denticle')
    # four opposing palatine pads inside the throat, set in a rosette
    for j in range(5):
        a=j*TAU/5+.15
        def rosette(t,d=0):
            return V((sin(t)*(.050-d),.071+.009*cos(5*t-.75)-d*.36,-.045+cos(t)*(.051-d)))
        tube('Palatal pad',[rosette(a+k*.105) for k in range(-6,7)],[.009+.005*cos(k*.252) for k in range(-6,7)],flesh,p)
        for k in range(-3,4):
            t=a+k*.139
            q=rosette(t,.003)
            fang(q,V((-sin(t)*.74,-1,-cos(t)*.77)).normalized(),V((-sin(t),0,-cos(t))),.0047,.02+.019*cos(k*.73)+rng(-.004,.007),'Palatal thorn')
    for side in (-1,1):
        def vv(x,y,z):return V((x*side,y,z))
        # Hollow, paired sensory hoods. Hand-sculpted rib at the outer edge.
        rows=[]
        def shield(v,t):
            w=sin(t);h=cos(t)
            taper=sqrt(max(.0002,1-(2*v-1)**2))
            x=.041+.055*v-.026*v**2
            y=-.069+v*.36
            z=.156+.14*v+.012*sin(v*pi*1.2)
            r=taper**.77
            x+=.102*r*w
            z+=r*(.133*h+.022*w+.011*sin(t*3+.9))
            x+=r*(.022+.022*h)*w
            z+=.016*r*cos(11*t+v*2.8)*smooth((v-.3)*2)*max(0,w)
            x=max(.002+.005*v+.001*sin(11*v),x)
            z+=.018*cos(t+.4)*sin(v*pi)
            y+=.012*h-.026*w*r
            return vv(x,y,z)
        for j in range(62):
            v=.5-.49998*cos(j*pi/61)
            rows.append([shield(v,i*TAU/74) for i in range(74)])
        grid('Twin auditory shell',rows,plate,p,rev=side<0,subd=1)
        # sensory crown's subtle swept ridges
        for j in range(6):
            vals=[.25+.69*i/13 for i in range(14)]
            pp=[shield(u,.92+.14*j-.43*u)+vv(.001,0,.0005) for u in vals]
            pipe('Growth line',pp,[.00015+.002*abs(sin(pi*i/13))**.8 for i in range(14)],shell,p)
        for k in range(8):
            t=k/7
            d=.016*t
            pp=[vv(.01+.012*t,-.042-.004*t,.096+.01*t),vv(.06,-.055+d,.091+.018*t),vv(.141,-.012+d,.099+.022*t),vv(.192,.082,.156+.017*t),vv(.18,.188,.182+.018*t)]
            tube('Overhanging brow rib',pp,[.001,.005,.009,.008,.0002],plate if k%2 else shell,p)
        # zygomatic arcs, armored lower lip and operculum
        tube('Masseter',[vv(.145,.151,.194),vv(.173,.088,.114),vv(.154,.069,.027),vv(.155,.076,-.097),vv(.107,.064,-.17),vv(.046,.041,-.197),vv(0,.031,-.203)],[.026,.042,.05,.046,.043,.03,.017],shell,p,22,2)
        for k in range(9):
            h=k/8
            pp=[vv(.116-.041*h,.019,-.046-.117*h),vv(.156-.023*h,-.013+.024*h,.012-.164*h),vv(.201-.019*h,.037,.045-.167*h),vv(.217,.121,.07-.15*h),vv(.19,.193,.17-.165*h)]
            tube('Gill / shutter',pp,[.002,(.012,.016),(.021,.015),(.019,.013),.003],plate if k%3 else shell,p,16,1)
            pp=[v+vv(-.003,-.012,.0105) for v in pp]
            pipe('Gland',pp,[.0001,.0035,.004,.003,.001],flesh,p)
        for k in range(5):
            h=k/4
            pts=[vv(.057+.017*h,-.048+.02*h,.092),vv(.114+.017*h,-.032+.021*h,.058),vv(.15+.016*h,-.002+.005*h,.031),vv(.164,.056,-.016-.013*h)]
            tube('Underbrow',pts,[.008,.013,.017,.006],shell if k in [0,2] else flesh,p)
        # fan-like acoustic groove containing tiny porcelain pressure pores
        for k in range(6):
            t=k/5
            c=vv(.077+.078*t,-.048+.036*t,.081-.049*t+.009*sin(t*pi))
            ball('Pit ring',c,(.009,.007,.008),shell,p,N=20)
            ball('Electroreceptor',c+vv(0,-.004,0),(.006,.0048,.0057),ink,p,N=16)
        for k in range(6):
            t=k/5
            pts=[vv(.12+.022*t,.015,-.084),vv(.117+.014*t,-.007+.018*t,-.129),vv(.058,-.011+.016*t,-.185-.023*t),vv(.004,.008+.005*t,-.203-.014*t)]
            tube('Chin fluting',pts,[.003,.006,.008,.005],shell,p)
        for k in range(14):
            x=rng(.082,.113);sgn=side
            l=(1-(x/.123)**2)**.55
            z1=-.024+l*.111;z2=-.026-.13*l
            thick=rng(.00016,.00148)
            y=rng(-.028,.002)+.35*(x-.086)
            pipe('Salivary thread',[vv(x,y+.006,z1),vv(x-.003,y-.004,(z1*2+z2)/3),vv(x-.002,y,(z1+z2*2)/3),vv(x+.004,y+.013,z2)],
                [thick*2.3,thick*.71,thick*.62,thick*1.52],glass,p,ring=2)
    # central nasal keel with three articulation plates
    tube('Rostrum',[(0,.24,.265),(0,.106,.277),(0,-.029,.187),(0,-.074,.123),(0,-.057,.083),(0,-.041,.062)],[.014,.032,(.033,.039),(.025,.026),(.012,.012),.0012],plate,p,24,2)
    tube('Frontal satin keel',[(0,.226,.321),(0,.039,.299),(0,-.043,.242),(0,-.076,.184),(0,-.068,.148),(0,-.059,.111)],[(.06,.05),(.14,.095),(.126,.089),(.077,.057),(.043,.039),(.015,.011)],plate,p,44,2)
    for si in (-1,1):
        for j in range(3):
            u=.089+.014*j
            tube('Chelicera',[(si*.166,.069,.11),(si*.15,-.018,.082),(si*.098,-.053,.067),(si*u*.61,-.056,.062),(si*.017,-.054,.085)],[.013,.013,.009,.012,.008],plate,p)
    for k in range(4):
        x=[.067,-.046,-.077,.084][k]
        ys=-.023+rng(-.014,.004);z1=.077-abs(x)*.35
        z2=-.18+abs(x)*.54
        pipe('Suspended film',[(x,ys,z1),(x*.98,ys-.012,z1-.025),(x+.003,ys-.016,-.029),(x,ys-.011,z2+.033),(x-.006,ys,z2)],[.0024,.00094,.00036,.00074,.0027],glass,p)
        ball('Droplet',(x*.98,ys-.012,z1-.025),(.00162,.00144,.00375),glass,p,N=16)
    for k in range(7):
        t=rng(-.82,.84)
        u=lip(t,.008)+V((0,-.021,-.005))
        ln=rng(.016,.07); d=u+V((0,-.006,-ln))
        pipe('Bile',[u,u+V((0,-.003,-.009)),d],[.0019,.00082,.00038],glass,p)
        ball('Gossamer',d,(.001,.001,.0026),glass,p,N=10)
    for k in range(8):
        t=rng(1.92,4.4)
        g=lip(t,.013);g.y-=.014
        length=rng(.024,.129)
        end=g+V((rng(-.004,.004),.004,-length))
        pipe('Drool',[g,g+V((0,-.002,-.012)),(g+end)*.5,end],[.0024,.0019,.00072,.00088],glass,p)
        ball('Drop',end,(.00175,.0017,.0032),glass,p,N=12)
    for k in range(85):
        t=rng(-pi,pi)
        g=lip(t,.013)
        g.y-=rng(.011,.018);g.z+=rng(-.006,.006)
        ball('Dew',g,rng(.00051,.00195),glass,p,N=8,L=5)
def portrait_light(p):
    lights=[]
    def src(*v):
        q=area('Catchlight',*v,p=p);lights.append(q)
    src((-.31,-.22,.39),(0,.02,.04),1.6,(.31,.66,1),.028,.38)
    src((.386,.024,.11),(.04,.03,.06),2.4,(1,.058,.029),.02,.34)
    src((-.03,.24,.49),(0,0,.03),2.1,(.22,.66,1),.37,.023)
    src((-.097,-.352,-.177),(0,.094,.024),1.13,(.80,.94,1.),.017,.023)
    src((-.28,-.24,-.07),(.05,.05,-.07),.25,(.45,.62,.71),.004,.162)
    return lights

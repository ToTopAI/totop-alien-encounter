"""Bounding carrier rig. Ground contact is solved in world space from the
curving route, a fixed stance phase and a two-bone analytic IK."""
group('10 • Hunter / gait rig')
root=obj('Loper • path')
saddle=obj('Ribcage • pitch',parent=root)
hips=obj('Ilium',parent=root)
neck=obj('Neck • tracking',parent=root)
# Local +X forward. Articulation centres of gravity and irregular spinal plates.
torso_pts=[(-.713,0,-.064),(-.585,0,.016),(-.469,0,.044),(-.36,0,.065),(-.215,0,.072),(.01,0,.034),(.11,0,.016),(.32,0,-.016),(.464,0,-.013),(.576,0,.022)]
tube('Thorax',torso_pts,[(.041,.05),(.17,.154),(.199,.172),(.195,.191),(.178,.178),(.225,.256),(.263,.284),(.272,.302),(.197,.236),(.109,.143)],shell,saddle,26,2,ref=(0,1,0))
ball('Hip hub',(0,0,0),(.258,.211,.164),plate,hips,N=24)
for j in range(11):
    i=j/10;x=-.54+1.02*i
    zh=.198+.039*sin(i*2.4)+.035*i
    tube('Spinal fin',[(x,0,zh-.074),(x,0,zh-.023),(x-.049,0,zh+.057),(x-.108,0,zh+.097),(x-.157,0,zh+.124+.078*i)],
      [(.063,.05),(.069,.065),(.037,.045),(.018,.02),.001],plate,saddle,N=14,sd=1)
    for sg in (-1,1):
        sz=.168+.098*i
        u=[(x-.033,sg*.032,zh+.022),(x+.071,sg*(sz*.64),zh-.021),(x+.081,sg*sz,.091),(x+.044,sg*(sz+.02),-.022),(x-.046,sg*(sz*.653),-.104-.113*i)]
        tube('Lacquer rib',u,[.034,.061,.051,.037,.005],plate if j%3 else shell,saddle,N=12,sd=1)
tube('Nape',[(-.184,0,.011),(0,0,0),(.2,0,.001),(.385,0,-.022)],[.17,.179,.128,.153],shell,neck,24,1,(0,1,0))
sk=obj('Loper / casque',parent=neck,loc=(.456,0,-.029))
tube('Brow shield',[(-.319,0,.132),(-.196,0,.096),(-.081,0,.088),(.119,0,.061),(.208,0,.031),(.246,0,-.018)],[(.021,.022),(.137,.112),(.24,.151),(.198,.123),(.143,.058),(.028,.018)],plate,sk,32,2,(0,1,0))
ball('Throat',(.005,0,-.061),(.137,.175,.141),dark,sk)
for sg in (-1,1):
    for j in range(5):
        u=j/4
        tube('Otic',[(.091,sg*.15,.06-u*.187),(-.043,sg*.209,.067-u*.179),(-.19,sg*.21,.093-u*.165),(-.25,sg*.215,.146-u*.148)],[.016,.043,.034,.0025],shell,sk)
    tube('Mandible',[(-.107,sg*.142,-.02),(-.01,sg*.151,-.172),(.102,sg*.115,-.229),(.194,0,-.221)],[.048,.061,.048,.034],plate,sk)
    tube('Cusp',[(.175,sg*.111,.025),(.214,sg*.108,-.048),(.215,sg*.111,-.103),(.211,sg*.118,-.14)],[.019,.015,.009,.0004],ivory,sk)
    tube('Vomer',[(.149,sg*.103,-.201),(.162,sg*.09,-.153),(.139,sg*.101,-.108)],[.017,.012,.001],ivory,sk)
    for j in range(7):
        x=.137+.043*cos(j*.3);y=sg*(.082-j*.012)
        tube('Bite',[(x,y,.018),(x+.014,y,-.037),(x+.011,y,-.058)],[.009,.006,.001],ivory,sk,8,0)
    for j in range(4):
        pipe('Hyoid',[(-.117,sg*.152,-.03-j*.025),(-.24,sg*.133,-.02-j*.032),(-.371,sg*.091,-.04-j*.029)],.012,flesh,sk,ring=2)
limbs={}
for front in [False,True]:
    for sg in [-1,1]:
        upper=obj('Scapula' if front else 'Femur',parent=root)
        lower=obj('Radius' if front else 'Fibula',parent=root)
        foot=obj('Claws',parent=root)
        limbs[front,sg]=upper,lower,foot
        for i,(bone,r,h) in enumerate([(upper,.143 if front else .17,.46),(lower,.083 if front else .096,.5)]):
            samples=[-.08,.017,.13,.23,.35,.56,.76,.91,1.03]
            vs=[(.051*sin(k*pi)*(-1 if i==0 else 1),sg*.027*sin(k*pi),k*h) for k in samples]
            radii=[(r*w,r*w*1.11) for w in [.33,.86,1.1,1.,.87,.583,.402,.462,.28]]
            tube('Flexor',vs,radii,shell,bone,18,1)
            tube('Outer chitin',[(x+.01,sg*(y*sg+w[1]*.74),z) for (x,y,z),w in zip(vs,radii)],[w[0]*.609 for w in radii],plate,bone)
            for j in range(3):
                pipe('Tendon',[(x+(-.51+j*.46)*w[0],y+sg*.87*w[0],z) for (x,y,z),w in zip(vs,radii)],.012 if i==0 else .007,labia,bone,ring=1)
            if i==0:
                for j in range(3):
                    tube('Spur',[(.0,sg*.104,.17+j*.071),(-.045,sg*.166,.193+j*.072),(-.082,sg*.191,.185+j*.072)],[.026,.014,.0001],plate,bone)
        ball('Knuckle',(0,0,.062),(.116,.066,.062),shell,foot)
        for j in range(-1,3):
            x=.146+.046*cos(j);y=(j-.5)*.049
            tube('Dactyl',[(-.067,0,.078),(.036,y*.2,.053),(x*.65,y*.87,.04),(x,y,.038),(x+.025,y,.017)],[.027,.028,.024,.019,.008],plate,foot)
            tube('Talon',[(x-.01,y,.046),(x+.047,y,.042),(x+.061,y,.005)],[.013,.011,.0006],shell,foot)
tail=[]
for j in range(12):
    b=obj('Spine / caudal %02d'%j,parent=root)
    r=.091*(1-j/13)**1.52
    tube('Taper',[(0,0,-.018),(0,0,.012),(0,0,.06),(0,0,.123)],[r,r*1.09,r*.99,r*.864],plate,b)
    tail.append(b)
def course(f):
    x,y=motion([(76,-5.806,1.738),(92,-2.331,2.08),(100,-.804,2.289),(106,.364,2.562),(112,1.605,2.825),(120,3.434,2.686),(128,5.24,2.47),(135,7.1,2.23),(168,7.65,2.16)],f)
    return V((x,y,0))
def direction(f):
    d=course(f+1.47)-course(f-1.47)
    return Q((0,0,1),atan2(d.y,d.x))
def ctrl(f):
    base=course(f);quat=direction(f);ang=(f-100)*TAU/13.6
    pose(root,f,base,quat)
    z=.773+.116*sin(ang+.67)+.032*sin(2*ang)
    pose(saddle,f,(0,0,z),( .13*sin(ang-.81),.196*cos(ang-1.09),.068*sin(ang-1.05)))
    spine=Euler(saddle.rotation_euler).to_quaternion()
    pose(hips,f,V((0,0,z))+spine@V((-.486,0,.018)),(.096*cos(ang),.1*sin(ang),.1*sin(ang)))
    pose(neck,f,V((0,0,z))+spine@V((.371,0,.027)),(.13*sin(ang),.209+.128*sin(ang+.13),.106*sin(ang*.48)+lerpkeys(f,[(92,0),(102,.031),(110,.078),(117,.01),(126,0)])))
    pose(sk,f,rot=(.08*sin(ang),-.153+.067*cos(ang-.42),-.09*cos(ang)))
    for (front,sg),(up,lo,foot) in limbs.items():
        shift=(.019 if front else -.449)+.065*sg
        cycle=(f-100)/13.6+shift
        start=f-(cycle%1)*13.6
        s=cycle%1;st=.273
        stand=.431 if front else -.527
        out=sg*(.31 if front else .286)
        anchor=V((0,0,z))+spine@V((.319 if front else -.5,sg*(.194 if front else .154),.049 if front else .03))
        def target(time):
            freeze=time+st*13.6*.5
            return course(freeze)+direction(freeze)@V((stand,out,0))
        t=clamp((s-st)/(1-st))
        toe=quat.inverted()@(target(start).lerp(target(start+13.6),smooth(t))-base)
        toe.z=.295*sin(t*pi)**1.9
        toe.x-=.115*sin(t*TAU)
        toe.y+=sg*.096*sin(pi*t)
        end=toe+V((-.049,0,.08))
        r=end-anchor
        if r.length>1.11:
            delta=r.normalized()*1.11-r
            toe+=delta;end+=delta;r=end-anchor
        # shoulders trail, hocks point forwards; feet plant during the stance interval
        pole=V((-1 if front else 1,sg*.40,.05))
        axis0=r.normalized()
        hinge=(pole-axis0*pole.dot(axis0)).normalized()
        joint=(anchor+end)*.5+hinge*sqrt(max(.011,.484**2-(r.length*.5)**2))
        for ob,u,v,L in [(up,anchor,joint,.46),(lo,joint,end,.5)]:
            d=(v-u).normalized()
            xx=V((0,1,0)).cross(d).normalized()
            yy=d.cross(xx).normalized()
            ori=Matrix((xx,yy,d)).transposed().to_quaternion()
            pose(ob,f,u,ori,(1,1,(v-u).length/L))
        pose(foot,f,toe,(0,.73*sin(t*TAU)*(1-t),sg*.125))
    v=hips.location.copy()
    for j,b in enumerate(tail):
        d=quat.inverted()@(direction(f-.689*j)@V((-.117,.022*sin(ang*.67-.42*j),.049*sin(ang*.64-.45*j+.38))))
        pose(b,f,v,axis(d));v+=d
for frame in range(78,136):ctrl(frame)
pose(root,76,(-6.7,1.2,-3.));pose(root,137,(7.98,2.3,-3.))


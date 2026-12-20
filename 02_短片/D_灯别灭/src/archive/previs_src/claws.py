# Three articulated digits hook around the return flange. They uncurl before the wrist retreats.
group('15 • Suture / left manus')
ivory=worn('D / layered wet dentine',(.577,.496,.381),.15,.222,.384,.00075,78,.57)
chalk=worn('D / cutting edge',(.841,.734,.592),.08,.203,.294,.00045,33,.41)
socket=worn('D / sulcus',(.108,.047,.032),.13,.302,.369,.00152,94,.67)
# Profiles measured in metres, x,y on the deck, z relative to the second joint.
def fingerpath(k,t):
    # Move a hooked, jointed finger around the corner in two stages, first extending the nail,
    # then drawing the whole digit behind the bulkhead.
    f=t+[.48,-.31,-.94][k]
    unhook=ramp(f,139.7,143.6)
    flex=ramp(f,135.,139.)*(1-unhook)
    shift=ramp(f,141.65,146.)
    hood=1-ramp(f,123,132)
    opening=max(hood,unhook)
    pull=max(hood,shift)
    s=[1.747,1.625,1.503][k]
    drift=.0051*sin(f*.464+k)*flex+(1.-k)*.014
    pts=[(-2.22,1.135,.011),(-1.879,1.057,.017),(-1.66,.993,.025),(-1.503,.980,.044),
         (-1.367+(.026 if k==1 else .005),.925,.052),(-1.349+.025*(1-abs(1-k)),.833,.045),
         (-1.365,.736,.029),(-1.387,.672,.014),(-1.426,.625,-.006),(-1.481,.597,-.045),
         (-1.542+.012*abs(k-1),.605,-.087),(-1.599+.046*abs(k-1),.635,-.116),(-1.621+.047*abs(k-1),.674,-.148+.019*k)]
    out=[]
    for j,(x,y,z) in enumerate(pts):
        w=smooth((j-2)/6)
        a=opening*.245*smooth((j-5)/7)
        x+=a+.063*w*opening+.014*(k-1)*sin(j*.293)
        y+=.009*flex*w-.016*opening*w+.075*opening*smooth((j-8)/4)
        x-=pull*(.742-.118*w);y+=.591*pull
        z=s+z*(1-.113*abs(k-1))+drift+.06*(k-1)*(1-w)+.114*opening*w+.068*pull
        out.append(V((x,y,z)))
    return out
def claw(k,f):
    arr=fingerpath(k,f);v=[];N=32;up=V((0,0,1))
    radii=[.077,.074,.052,.067,.071,.067,.048,.055,.044,.034,.021,.011,.00032]
    for j in range(97):
        q=j/96;o=cat(arr,q)
        tangent=(cat(arr,q+.0006)-cat(arr,q-.0006)).normalized()
        side=up.cross(tangent).normalized();up=tangent.cross(side)
        nail=smooth((q-.627)/.025)
        a=cat(radii,q)*[.93,1.,.894][k]
        a*=1.+.025*sin(q*203)*(1.-nail)+.073*exp(-((q-.618)/.023)**2)
        row=[]
        for l in range(N):
            theta=l*TAU/N
            c0=cos(theta);s0=sin(theta)
            skin=(.073*cos(5*theta+q*4)+.091*cos(3*theta)+.024*sin(12*theta+q*15)+.045*sin(2*theta+q*7))
            keratin=(.008*sin(13*theta+q*3)+.025*cos(7*theta)+.01*sin(23*theta+q*7))
            width=a*(1+skin*(1-nail)+keratin*nail)
            row.append(o+width*(side*c0*(1+.27*nail)+up*s0*(.847-.028*nail)))
        v.append(row)
    return v
for k in range(3):
    finger=fabric('Suture / '+['dorsal','central','ventral'][k]+' hook',claw(k,136),shale,sd=1)
    for m in [socket,blade,ivory,chalk,sinew]:finger.data.materials.append(m)
    for j in range(96):
        for l in range(32):
            p=finger.data.polygons[j*32+l]
            if j>=61:p.material_index=4 if (l in [2,3,7,27] or j>91) else 3
            elif j>=58:p.material_index=1
            elif (j in (26,27,41,42,48,49,55,56) or l in [9,10,21,22]):p.material_index=5
            elif (l in [1,2,3,7,19,20] and j>31):p.material_index=2
    finger.shape_key_add(name='Gripping')
    for f in range(122,149):
        morph(finger,f,claw(k,f))
    visible_between(finger,123,147)


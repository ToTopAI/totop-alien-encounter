"""Articulated crossing. World contacts, rotational limits, load compression.
Frame 106 is the calibrated stance. Distances in metres, time sampled at 24 fps."""
def track03(f):
    x,y,z=motion([(62,-8.,-.011,.02),(77,-5.724,-.155,-.009),(88,-3.344,-.066,.046),
     (94,-1.959,-.027,.041),(97,-1.276,-.01,-.033),(100,-.698,.018,-.115),
     (103,-.263,.084,-.023),(106,-.013,.091,0),(108,.224,.066,-.087),
     (111,.701,.037,.038),(114,1.388,.039,-.095),(117,2.075,.102,.033),
     (120,2.833,.151,-.072),(123,3.536,.213,.03),(127,4.607,.215,-.081),
     (131,5.71,.21,.016),(143,8.654,.176,-.084),(155,11.742,.188,.03)],f)
    yaw=lerpkeys(f,[(84,28),(94,25),(100,13),(106,0),(110,11),(116,28),(123,35),(136,32)])
    return V((x,y,z)),Q(UP,rad(yaw))
def base03(f):
    offs,r=track03(f)
    phase=(f-106.)*TAU/12.8
    w=sin(phase)
    root=hip0+offs
    rq=r@Euler((.071*w,.025*sin(phase*2),.084*w)).to_quaternion()
    cq=r@Euler((-.10*w,-.047*sin(phase*2),-.068*w)).to_quaternion()
    return root,rq,cq
def position03(f,i):
    side,kind,parts,A,B0,C=limb03[i]
    root,rq,cq=base03(f)
    d=cq if kind=='hand' else rq
    return root+d@(A-hip0),d
# leading and trailing foreclaw, then the two folded hind limbs
cycle03=[
    [(72,3.85),(87.4,4.7),(100.9,6.77),(112.45,4.32),(124.32,4.17),(136.55,4.36),(149.2,4.5)],
    [(76.4,4.),(92,4.35),(105.77,5.46),(118.92,4.08),(131.24,4.08),(144.82,4.18)],
    [(71.3,4.16),(86.,4.87),(99.32,7.11),(111.26,4.12),(123.7,4.13),(135.51,4.07),(147.55,4.13)],
    [(76.,4.62),(92.7,4.81),(103.27,6.59),(114.43,4.4),(126.48,4.28),(138.5,4.23),(150.78,4.06)]]
def pin(i,start,length):
    c0=limb03[i][-1]
    if 99<=start<=106:
        if i==2:return c0+V((.095,-.373,0)),Q(UP,rad(14))
        return c0+V((-.013,.091,0)),Q()
    f=start+length*.47
    A,Q0=position03(f,i)
    shift=[(.014,-.369),(.168,.188),(-.111,-.147),(-.121,.182)][i]
    P=A+Q0@V((shift[0],shift[1],0))
    P.z=c0.z
    return P,track03(f)[1]@Q(UP,rad([28,17,13,8][i]))
pins03=[[(t,h,*pin(i,t,h)) for t,h in cycle03[i]] for i in range(4)]
def ground03(f,i):
    steps=pins03[i]
    j=max(j for j,(a,_,_,_) in enumerate(steps) if a<=f)
    t,h,p0,r0=steps[j];te,h1,p1,r1=steps[j+1]
    q=clamp((f-t-h)/(te-t-h))
    if q<=0:return p0,r0,0.
    t0=smooth(q)
    p=p0.lerp(p1,t0)
    lift=max(0.,sin(pi*q))**1.56
    p+=V((-.047*sin(q*TAU),[-.176,.119,-.031,.047][i]*lift,[.221,.257,.099,.141][i]*lift))
    rot=r0.slerp(r1,t0)@Euler(((-.163 if i%2==0 else .158)*lift,(.422 if i<2 else .291)*lift-.09*sin(q*TAU),.142*sin(q*TAU))).to_quaternion()
    c0=limb03[i][-1];foot=limb03[i][2][-1]
    minz=min((p+rot@(pt-c0)).z for pt in claw_ends[foot])
    p.z+=max(0.,-.00144+(.105 if i<2 else .071)*lift-minz)
    return p,rot,lift
import json
loadfile('knees03.py')
motion_stats=[]
def run03(f):
    root,rq,cq=base03(f)
    # solve world-space pins before doing anything to joint angles
    gp=[ground03(f,i) for i in range(4)]
    # A shift of the trunk absorbs an overstep. There is never a bone-scale key.
    adjust=V()
    for j in range(10):
        for i,(side,kind,parts,a0,b0,c0) in enumerate(limb03):
            A=position03(f,i)[0]+adjust;C=gp[i][0];v=C-A
            L=(a0-b0).length;H=(b0-c0).length
            if v.length>L+H-.016:adjust+=v.normalized()*(v.length-L-H+.016)
    motion_stats.append([f,*[round(float(v),4) for v in adjust]])
    if adjust.length>.025:print('FLEX',f,[round(x,4) for x in adjust])
    root=root+adjust
    pose(hips,f,root,rq)
    pose(chest,f,root+cq@(sternum0-hip0),cq)
    # Track a sound down the branch with a brief backward glance in the crossing.
    dip=lerpkeys(f,[(87,5.4),(98,3.1),(102,-1.9),(106,0.),(109,3.7),(115,1.3),(121,7.22),(134,-1.89)])
    glance=lerpkeys(f,[(85,7.),(95,4.),(101,-11),(104,-7.53),(106,0.),(111,11.94),(119,9.27),(126,4.)])
    pose(head,f,root+cq@(skull0-hip0),cq@Q(UP,rad(glance))@Q(LAT,rad(dip)))
    for i,(side,kind,parts,a0,b0,c0) in enumerate(limb03):
        a1,rot=position03(f,i);a1+=adjust
        C,footq,lift=gp[i]
        pole=(rot@(c0-a0)).rotation_difference(C-a1)@(rot@(b0-a0))
        # Elbow and knee swing out during the recovery arc, avoiding the chest.
        pole=Q((C-a1).normalized(),[.41,-.25,-.286,.371][i]*lift)@pole
        L=(a0-b0).length;H=(b0-c0).length
        if (C-a1).length<abs(L-H)+.018:
            C=a1+(C-a1).normalized()*(abs(L-H)+.018)
        if i>=2:pole=knees03[i][f]
        b1=solve03(a1,C,L,H,pole)
        if 'diag' in a.tag and 98<=f<=122:
            print('LEG',i,f,'A',*[round(z,3) for z in a1],'B',*[round(z,3) for z in b1],'C',*[round(z,3) for z in C])
        for piece0,u,v,u0,v0 in [(parts[0],a1,b1,a0,b0),(parts[1],b1,C,b0,c0)]:
            qs=(rot@(v0-u0)).rotation_difference(v-u)@rot
            pose(piece0,f,u,qs)
        pose(parts[2],f,C,footq)
for ff in range(81,135):run03(ff)
for ff,z0 in [(79,-4.),(80,0.),(134,0.),(135,-4.)]:pose(creature,ff,V((0,0,z0)),Q())
(ROOT/'review'/('load_'+a.tag+'.json')).write_text(json.dumps(motion_stats))


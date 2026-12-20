"""The same sculpt, first several rigid azimuths, then a loaded stance with a head turn."""
origin=at(463,752,2.430)
for f,deg in [(101,-42),(102,-32),(103,-22),(104,-12),(105,-6),(106,0),(107,11),(108,21),(109,34),(110,48),(111,73),(112,100),(113,145),(114,201),(115,270),(116,360)]:
    z=Q((0,0,1),rad(deg))
    pose(creature,f,origin-z@origin+V((-.013,.091,0)),z)
for frame in [106,116,*range(117,129)]:
    t=clamp((frame-116)/12)
    d=sin(t*pi);shift=V((.055*t,-.062*t,-.092*d))
    chest_offset=shift+V((.014*d,-.018*d,-.049*d))
    for ob,piv in pivots.items():
        if ob==chest:pose(ob,frame,piv+chest_offset,Q())
        if ob==hips:pose(ob,frame,piv+shift,Q())
        if ob==head:
            yaw=Q((0,0,1),rad(-28*smooth(t)))
            bend=Q(LAT,rad(2.7*d-8.66*t))
            pose(ob,frame,piv+chest_offset+V((.006*t,0,-.012*d)),yaw@bend)
    for side,kind,bones,a0,b0,c0 in limb03:
        L,H=(a0-b0).length,(c0-b0).length
        A=a0+(chest_offset if kind=='hand' else shift)
        C=c0.copy()
        if side=='far' and kind=='hand':C+=V((.038*smooth(t),.094*smooth(t),.136*max(0,sin(t*pi))**1.6))
        if side=='near' and kind=='foot':C+=V((.157*smooth(t),.066*smooth(t),.087*max(0,sin(t*pi))**1.3))
        B1=solve03(A,C,L,H,b0-a0)
        pose(bones[0],frame,A,(b0-a0).rotation_difference(B1-A))
        pose(bones[1],frame,B1,(c0-b0).rotation_difference(C-B1))
        pose(bones[2],frame,C,Q())


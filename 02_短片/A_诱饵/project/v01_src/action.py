"""Fetch • shot program. 24 fps, [1,240]. Forward = +Y, up = +Z."""
loadfile('glove.py')
group('08 • Performance')
def cam_pose(f,x,y,z,pitch=0,yaw=0,roll=0):
    loc=V((x,y,z))
    cq=Q((0,0,1),rad(yaw))@Q((1,0,0),pi*.5+rad(pitch))@Q((0,0,1),rad(roll))
    pose(cam,f,loc,cq)
    return loc,cq@Q((1,0,0),-pi/2)
def hand_pose(f,p,rotation,spread=0.,pressval=.5,clampval=0.):
    pose(glove,f,p,rotation)
    grip(f,spread,pressval,clampval)
def hold(f,cp,cq,hp,hq):
    pose(puck,f,cp+cq@hp,cq@hq)
if a.stage=='prop':
    for j in range(1,5):
        cp,cq=cam_pose(j,.054,-.344,1.02,-8,-3,0)
        hp=V((-.004,.288,-.081))
        hq=Euler((.19,.019,-.1)).to_quaternion()
        if j==2:
            hp=V((-.014,.214,-.066));hq=Euler((.286,.27,-.16)).to_quaternion()
        if j==3:
            hp=V((-.02,.409,-.099));hq=Euler((-1.2,-.6,.4)).to_quaternion()
        if j==4:
            hp=V((-.09,.312,-.121));hq=Euler((-.5,-.55,1.04)).to_quaternion()
        hand_pose(j,hp,hq,float(j==3),1.,float(j==4))
        if j>=3:pose(puck,j,(0.,10.,.069))
        else:hold(j,cp,cq,hp,hq)
else:loadfile('take.py')


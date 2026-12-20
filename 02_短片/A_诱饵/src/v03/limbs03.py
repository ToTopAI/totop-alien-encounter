"""Swing links and deck contact. All long-bone joints have explicit 3D centres."""
limb03=[]
def chain(side,stylus,a0,b0,c0):
    name=side+' • '+stylus
    sk=pivot(name+' / humerus',a0),pivot(name+' / radius',b0),pivot(name+' / tarsus',c0)
    limb03.append((side,stylus,sk,a0,b0,c0))
    return sk
# Camera-side arm. No visible pivot spheres around the elbow.
upN,loN,tipN=chain('near','hand',at(409,620,2.183),at(150,714,1.929),at(277,1107,1.865))
upF,loF,tipF=chain('far','hand',at(598,663,2.689),at(756,832,3.292),at(812,1027,2.811))
thN,caN,footN=chain('near','foot',at(279,849,2.736),at(86,870,2.945),at(97,970,3.043))
thF,caF,footF=chain('far','foot',at(361,852,2.852),at(574,956,2.76),at(412,1017,2.962))
u=loft('Triceps / outer head',upN,ebony,[(477,627,2.222,17),(395,641,2.18,62),(327,670,2.121,55),(255,694,2.057,39),(197,702,1.992,38),(151,711,1.929,44),(122,701,1.918,14)],deep=.955,groove=.052,N=46,ret=True)
fibres(u,upN,fascia,9,.0041,seed=11)
loft('Arm / tendon',upN,ebony,[(409,626,2.115,4),(328,642,2.064,13),(260,664,2.001,7),(181,677,1.926,11),(136,689,1.873,.7)],deep=1.129,groove=.065)
loft('Cubital condyle',loN,oss,[(88,754,1.891,1),(108,705,1.908,11),(137,688,1.929,27),(173,714,1.934,43),(191,754,1.932,22)],deep=1.41)
l=loft('Flexor / radius',loN,ebony,[(137,683,1.938,11),(155,709,1.938,51),(177,769,1.926,68),(198,841,1.915,55),(221,929,1.901,37),(244,1006,1.876,34),(276,1092,1.864,41),(283,1119,1.865,28),(287,1133,1.865,12)],deep=.844,groove=.063,N=64,M=64,ret=True)
fibres(l,loN,fascia,15,.0037,seed=2)
for j in range(6):
    t=.11+j*.064
    pp=[l(mix(t,t+.337,i/12),.642+.13*j-.193*sin(i*.27),.003) for i in range(13)]
    pp[0]+=V((-.023,-.006,-.023))
    carve('Spur',pp,[.00046]+[.0045+.007*sin(pi*i/12) for i in range(1,12)]+[.0008],lacquer,loN)
# Rear arm emerges from the dark side of the chest.
u2=loft('Coracoid / rear arm',upF,ebony,[(568,657,2.617,31),(618,705,2.73,58),(669,757,2.871,54),(714,800,3.049,43),(755,830,3.292,34),(762,839,3.296,19)],deep=1.1,groove=.042,N=38,ret=True)
fibres(u2,upF,fascia,7,.0037,seed=16)
l2=loft('Ulna / rear arm',loF,ebony,[(728,805,3.258,6),(751,828,3.282,35),(763,872,3.221,36),(777,917,3.124,29),(800,978,2.911,22),(811,1017,2.821,26),(818,1033,2.807,8)],deep=1.,groove=.056,ret=True)
fibres(l2,loF,fascia,9,.0025,seed=15)
# Hand fan. Each digit follows separate metacarpal and claw arcs.
def manus(k,w,wr,d,anatomy,far=False):
    sca=.737 if far else 1.
    q=loft('Hand / compressed palm',k,ebony,[(w-8,wr-32*sca,d,14*sca),(w,wr,d,46*sca),(w+3,wr+36*sca,d-.01,61*sca),(w+12,wr+64*sca,d-.027,72*sca),(w+13,wr+86*sca,d-.043,53*sca),(w+14,wr+94*sca,d-.047,17*sca)],deep=.447,mode=-1,groove=.045,N=42,ret=True)
    for j,(a,b,c,e,f0) in enumerate(anatomy):
        x,y=f0
        contact=floor_d(x,y,-.001)
        # The far digits can land behind the carpus. Tip curvature is physical.
        u=[(w+(j-1.5)*14*sca,wr-11*sca,d-.02,16*sca)]
        for i,(v,r,f) in enumerate(zip((a,b,c,e),[24.6,24.1,17.7,19.8],[.09,.27,.56,.78])):
            u.append((v[0],v[1],mix(d,contact,f),r*sca))
        pp=loft('Metacarpal / phalanges',k,ebony,u,deep=.962,detail=1.27,groove=.041,ret=True)
        fibres(pp,k,fascia,3,.0023,seed=j)
        for i in [1,2,4]:
            x0,y0,d0,r0=u[i]
            # Irregular narrow keratin cups replace the spherical joint cover.
            if i!=4:
                node3('Knuckle / pulley',at(x0,y0,d0+.002),V((.963,.793,1.04))*(r0*d0*.00091),fascia,k,N=18)
            else:
                xx,yy,dd,rr=u[i-1]
                loft('Claw / socket',k,ebony,[(mix(xx,x0,.41),mix(yy,y0,.41),mix(dd,d0,.41),rr*.77),(mix(xx,x0,.762),mix(yy,y0,.762),mix(dd,d0,.762),rr*1.23),(x0,y0,d0,rr*1.075),(mix(x0,x,.174),mix(y0,y,.114),mix(d0,contact,.174),rr*.762)],detail=1.06,N=19,paint=.59)
        for line in (-1,1):
            path0=[at(w-10+(j-1.44)*13*sca+line*7,wr-51*sca,d-.055*sca),at(w+(j-1.47)*23*sca+line*7,wr-6*sca,d-.065*sca)]
            path0.extend([pp(b,.5*pi+line*.399,.002) for b in np.linspace(.21,.982,12)])
            fil('Finger / interlocking ligament',path0,[.0004,.006,.009,.007,.0057,.0048,.005,.0038,.0038,.0035,.0045,.005,.0041,.0007],fascia,k)
        ex,ey=e;px,py=c
        sign=1 if x>=ex else -1
        h0=mix(d,contact,.78)
        loft('Talon',k,hookmat,[(mix(px,ex,.78),mix(py,ey,.78),h0+.014,8*sca),(ex,ey-1,h0,15.93*sca),(mix(ex,x,.62)+3*sign,ey+(y-ey)*.247,mix(h0,contact,.46),12*sca),(mix(ex,x,.899)+3*sign,ey+(y-ey)*.682,mix(h0,contact,.86),6.35*sca),(x,y,contact,.19)],rim=.092,deep=1.03,detail=.53,N=20,M=21)
manus(tipN,276,1103,1.865,[
 [(239,1168),(202,1212),(169,1243),(151,1271),(134,1313)],
 [(284,1174),(258,1215),(250,1239),(246,1268),(240,1344)],
 [(332,1180),(352,1205),(369,1230),(381,1260),(399,1348)],
 [(378,1178),(422,1203),(455,1226),(482,1246),(520,1322)]])
manus(tipF,814,1022,2.811,[
 [(772,1077),(751,1094),(738,1105),(731,1119),(725,1147)],
 [(808,1082),(802,1099),(795,1115),(794,1129),(787,1158)],
 [(847,1077),(850,1096),(855,1111),(856,1127),(852,1164)],
 [(879,1077),(900,1094),(909,1108),(915,1128),(913,1165)]],True)
# Hips and folded hind legs
lf=loft('Posterior thigh / long extensor',thN,ebony,[(338,852,2.732,24),(292,855,2.749,60),(242,853,2.792,55),(184,859,2.839,46),(126,868,2.886,54),(76,874,2.951,48),(46,867,2.965,13)],deep=.936,groove=.032,N=41,ret=True,paint=.815)
# The near hip is occluded in the source. Borrow muscle pigmentation from the matching thigh.
for muscle_shell in thN.children:
    if muscle_shell.name.startswith('Posterior thigh'):
        uv_layer=muscle_shell.data.uv_layers.active
        for loop in muscle_shell.data.loops:
            u,v=uv_layer.data[loop.index].uv
            u=(315.-u*941)/257.
            v=(1-v)*1672
            uv_layer.data[loop.index].uv=((408+154*u+2.4*sin(v*.46))/941,1-(888+51*u+(v-853)*.424+4.4*cos(u*7))/1672)
fibres(lf,thN,fascia,8,.0049,seed=3)
loft('Gluteus crest',thN,ebony,[(140,843,2.876,2),(211,823,2.813,19),(258,816,2.747,23),(292,805,2.681,20),(321,811,2.66,7)],deep=1.13,rim=.185,paint=.37)
for j in range(6):
    u=j/5
    x,y=288+43*u,813+66*u
    loft('Pelvic ring',thN,ebony,[(x-43,y-34,2.641,.41),(x-26,y-22,2.607,10),(x-19,y,2.618,14),(x-24,y+22,2.611,8),(x-32,y+33,2.623,.35)],deep=1.43,N=19,paint=.49)
loft('Tibial blades',caN,ebony,[(69,836,2.932,14),(73,868,2.936,41),(79,904,2.963,38),(105,946,3.021,26),(103,972,3.041,24),(98,985,3.047,8)],groove=.041)
loft('Plantar hinge',footN,ebony,[(106,950,3.048,9),(101,968,3.048,29),(92,1007,3.044,24),(80,1040,3.047,30),(71,1066,3.041,48),(66,1081,3.04,12)],groove=.058,deep=.854)
ff=loft('Anterior thigh / flexor',thF,ebony,[(319,853,2.833,17),(378,885,2.834,47),(452,894,2.811,50),(520,912,2.806,50),(564,941,2.76,43),(585,961,2.747,25)],deep=.95,groove=.058,N=38,ret=True)
fibres(ff,thF,fascia,7,.0046,seed=7)
loft('Knee / plate',caF,oss,[(550,959,2.746,27),(576,955,2.751,35),(598,953,2.762,23),(610,956,2.766,2)],deep=.867)
loft('Crus',caF,ebony,[(583,948,2.744,14),(551,966,2.783,29),(496,978,2.838,28),(449,995,2.908,24),(408,1011,2.96,30),(394,1027,2.979,9)],groove=.039)
loft('Plantar / far',footF,ebony,[(392,1008,2.959,7),(410,1020,2.968,24),(436,1049,2.973,21),(461,1072,2.942,22),(486,1086,2.939,12)],groove=.055)
for k,x0,y0,d0,ends in [(footN,78,1042,3.045,[(4,1111),(28,1121),(61,1130),(101,1125),(142,1112)]),(footF,449,1059,2.966,[(425,1127),(456,1137),(496,1139),(535,1134),(572,1128)])]:
    for j,(x,y) in enumerate(ends):
        d=floor_d(x,y,-.0013)
        sgn=1 if x>x0 else -1
        xa=x-13*sgn
        loft('Hind toe',k,ebony,[(x0+(j-2)*4,y0-11,d0,8),(mix(x0,xa,.36),y0+8,d0,16),(mix(x0,xa,.78),y-38,mix(d0,d,.43),13),(xa,y-26,mix(d0,d,.66),12)],deep=1.23)
        loft('Spur',k,hookmat,[(xa-3*sgn,y-32,mix(d0,d,.58),3),(xa,y-26,mix(d0,d,.68),8),(x-3*sgn,y-15,mix(d0,d,.81),6),(x,y,d,.24)],detail=.38,N=16,M=11,paint=.63)


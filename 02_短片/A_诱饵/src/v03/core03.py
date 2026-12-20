"""Sculpted thorax, scutes, paired ribs and head."""
hip0=at(305,845,2.741);sternum0=at(481,646,2.448)
skull0=at(645,602,2.311)
hips=pivot('pelvis',hip0);chest=pivot('chest',sternum0);head=pivot('cranial hinge',skull0)
# Low pelvis rises into an articulated floating ribcage. Thin abdomen is deliberately exposed.
profile('Pelvis / girdle',hips,ebony,[(212,852,858,2.785),(254,816,911,2.775),(302,794,913,2.747),(347,782,896,2.702),(385,798,862,2.66),(410,807,812,2.642)],deep=1.18)
core=loft('Waist / transversus',chest,ebony,[(266,864,2.767,31),(301,854,2.735,59),(348,826,2.648,63),(375,779,2.594,65),(405,729,2.555,77),(457,687,2.51,104),(519,647,2.463,97),(584,629,2.404,32)],deep=1.23,groove=.028,ret=True)
fibres(core,chest,fascia,9,.0042,seed=63)
profile('Thoracic basket',chest,ebony,[(355,711,725,2.64),(382,619,790,2.588),(426,565,808,2.532),(503,537,802,2.476),(585,514,791,2.427),(659,529,750,2.389),(719,579,718,2.346),(757,651,653,2.312)],deep=.895,groove=.03,N=52)
profile('Sternocleidomastoid',chest,gristle,[(547,589,608,2.449),(601,542,737,2.383),(659,506,735,2.346),(721,539,712,2.304),(760,614,659,2.263)],deep=1.01)
for i in range(7):
    u=i/6
    x=266+u*113;y=784-u*85
    loft('Dorsal leaf',chest,oss,[(x-19,y+18,2.693-u*.197,.23),(x-4,y+7,2.685-u*.195,9),(x+22,y+8,2.691-u*.177,18),(x+54,y+26,2.675-u*.15,23),(x+63,y+43,2.63-u*.1,.45)],deep=1.7,paint=.76)
for i in range(8):
    u=i/7
    x=333+36*u;y=855-136*u;d=2.536-.159*u
    loft('Iliocostalis',chest,gristle,[(x-14,y-34,d,.65),(x-12,y-13,d-.012,9),(x-4,y+4,d-.014,11),(x+21,y+13,d,7),(x+55,y-11,d+.042,.56)],deep=1.33,paint=.83)
for i in range(11):
    u=i/10
    x=391+14*i+32*u*u
    z0=654-53*u
    y=811-31*sin(u*2.76)-15*u
    dep=2.395-.217*u
    pnts=[(x-16,z0,dep+.079,1),(x-7,z0+27,dep+.022,10),(x-6,702-u*24,dep-.005,14),(x+3,745-u*17,dep-.006,11),(x+19,y-11,dep+.011,8.1),(x+42,y-3,dep+.065,5),(x+64,y-16,dep+.109,.45)]
    loft('Ventral costal arch',chest,ribmat if i>2 else ebony,pnts,deep=1.44,N=24,rim=.03,detail=.82)
    # Opposite ribs have their own attachment.
    loft('Medial costal arch',chest,ebony,[(x0+23,y0-8,d0+.398,r) for x0,y0,d0,r in pnts],deep=1.45,N=18,paint=.58)
for i in range(3):
    x=540+i*26
    loft('Cervical accordion',chest,gristle,[(x,730,2.312,12),(x+22,773-i*12,2.296,9),(x+54,782-i*14,2.321,6),(x+106,751-i*14,2.39,.7)],N=22)
# Layers continue around the dorsal midline and rear shoulder.
profile('Rear scapular plate',chest,oss,[(381,549,555,2.674),(416,530,604,2.728),(493,520,655,2.754),(598,522,738,2.726),(688,611,733,2.699),(711,650,692,2.703)],deep=.884,rim=.074)
profile('Thoracic mantle',chest,oss,[(328,567,596,2.391),(404,530,637,2.326),(498,521,659,2.288),(569,548,705,2.259),(612,678,726,2.246)],deep=.887)
nearCap=profile('Near scapula / serrated shell',chest,oss,[(232,661,663,2.22),(252,615,658,2.213),(282,582,635,2.207),(331,539,632,2.186),(374,520,631,2.162),(410,533,642,2.136),(460,542,669,2.115),(507,565,676,2.093),(560,610,694,2.09),(591,675,718,2.102),(603,715,727,2.104)],deep=1.34,rim=.035,N=48,ret=True)
for k in range(4):
    u=k/3
    fil('Annealed edge',[nearCap(t,2.354-.41*u+.21*t,.001) for t in np.linspace(.076+.039*k,.92-k*.051,13)],[.0005,.004,.006,.008,.009,.006,.004,.003,.002,.001,.002,.001,.0001],lacquer,chest)
for j in range(3):
    x=j*18
    profile('Nape / opposing blade',chest,oss,[(417+x,519-j*19,522-j*19,2.314),(459+x,524-j*23,577-j*16,2.285),(537+x,538-j*25,642-j*18,2.239),(587+x,623-j*23,728-j*17,2.209),(607+x,721-j*19,745-j*21,2.15)],deep=1.03,rim=.044,paint=.88)
# The bony ring in front of the shoulder rotates independently of the face.
loft('Cervical sickle',chest,oss,[(460,476,2.233,1),(491,487,2.219,17),(542,509,2.181,42),(590,548,2.141,48),(632,607,2.08,37),(648,664,2.083,21),(644,707,2.116,12),(626,751,2.164,.45)],deep=1.48,detail=.78,N=36)
loadfile('vault03.py')

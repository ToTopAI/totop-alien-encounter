"""Posterior relief. Fibres lie on the final fitted mesh in the bone's rest frame."""
def rear_layers():
    rng=random.Random(96281)
    r=rng.uniform
    skin=tissue("Eidolon • crural ligaments",(.0032,.0027,.0037),(.038,.019,.022),63,.194,.41,.117,.24,720,.00068,.42)
    cap=tissue("Eidolon • abraded scutes",(.002,.003,.006),(.031,.038,.049),43,.171,.356,.31,.31,431,.00082,.43)
    ringmat=tissue("Eidolon • dermal edge",(.009,.009,.012),(.048,.043,.041),31,.223,.394,.31,.25,410,.00067,.41)
    # Exact longitudinal rows of previously fitted lofts.
    def form(name,n):
        ob=D.objects[name];m=ob.data
        assert len(m.vertices)%n==0,(name,len(m.vertices),n)
        h=len(m.vertices)//n
        pts=[[m.vertices[y*n+x].co.copy() for x in range(n)] for y in range(h)]
        center=[sum(row,V())/n for row in pts]
        def fn(t,theta,offset=0.):
            t=clamp(t)*(h-1);i=min(h-2,int(t));t-=i
            y=(theta%TAU)/TAU*n;k=int(y);u=y-k
            k%=n;k1=(k+1)%n
            a=pts[i][k].lerp(pts[i][k1],u);b=pts[i+1][k].lerp(pts[i+1][k1],u)
            z=a.lerp(b,t)
            return z+(z-center[i].lerp(center[i+1],t)).normalized()*offset
        return ob.parent,fn
    for name,n,fibres0,sc in [('Posterior thigh / long extensor',41,26,1.14),
      ('Tibial blades',32,23,.92),('Plantar hinge',32,13,.67),('Crus',32,14,.78),
      ('Anterior thigh / flexor',38,16,.9),('Plantar / far',32,10,.68),
      ('Waist / transversus',32,17,1.03),('Pelvis / girdle',32,19,.97)]:
        p,v=form(name,n)
        for j in range(fibres0):
            a0=TAU*(j+r(.03,.82))/fibres0
            pressure=r(.76,1.23)*sc
            strength=pressure*(.0092 if j%4==1 else .0054)
            off=r(-.002,.003)
            t0,t1=r(.018,.198),r(.792,.997)
            d=r(-.173,.118)
            pp=[];rr=[]
            for m in range(14):
                f=m/13;t=mix(t0,t1,f)
                s=sin(f*pi)**.756
                ang=a0+sin(t*5.33+.67)*.164+f*d
                pp.append(v(t,ang,off*s-.004*(1-s)))
                rr.append(strength*(.042+s*(1.22+.26*sin(12*t+.031*j))))
            pipe('Fascicle / '+name,pp,rr,skin if j%4 else cap,p,ring=1,steps=3)
        arcs=6 if name.startswith(('Posterior','Waist','Pelvis')) else 4
        for j in range(arcs):
            if name.startswith('Posterior'):t0=.492+j*.074
            elif name.startswith('Waist'):t0=.151+j*.119
            elif name.startswith('Pelvis'):t0=.147+j*.127
            else:t0=.086+j*.074
            # Partly embedded angled folds. Rear surfaces receive the same level of relief.
            a0=2.361+j*.197+r(-.12,.131)
            for k in range(2):
                pp=[];rr=[];edgepts=[]
                for m in range(22):
                    f=m/21;s=sin(pi*f)
                    ang=a0+pi*k+f*3.46
                    t=t0+.068*cos(ang+1.23*j)+.061*(s-.47)+.016*cos(ang*3.1+j)
                    width=sc*.0122*s**.625
                    pp.append(v(t,ang,-.0017+.0032*s))
                    rr.append(.00031+width)
                    edgepts.append(v(t+.018,ang,width*.89))
                pipe('Lamella / '+name,pp,rr,skin if j%2==0 else cap,p,ring=2,steps=2)
                if j%2:pipe('Keratin flange',edgepts,[.00017+.0024*sin(pi*h/21) for h in range(22)],ringmat,p,ring=1,steps=2)
    # Small scutes that follow the curve of the back in three dimensions.
    p,v=form('Waist / transversus',32)
    for j in range(9):
        t=.054+j*.086
        a0=pi+(.095-.22*t)
        for side in (-1,1):
            pts=[];rr=[]
            for k in range(15):
                f=k/14
                a1=a0+side*(1.29*(1-f))
                x=t+.125*(1-f)**2-.055*f**3
                pts.append(v(x,a1,.008+.026*sin(f*pi)**.9+.021*f))
                rr.append(.001+.026*sin(pi*f)**.48)
            tube('Paraspinal / hooked scute',pts,rr,cap,p,14,1,ref=(0,0,1))
    # Layered iliac flanges catch the cold light on the outside of the hips.
    for name,n in [('Posterior thigh / long extensor',41),('Anterior thigh / flexor',38)]:
        p,v=form(name,n)
        for k in range(6):
            a0=(pi if n==41 else 0)+.47*(k-2.5)
            for j in range(2):
                pts=[];rr=[]
                for m in range(12):
                    t=m/11;ang=a0+.16*sin(3*t)+.061*j
                    pts.append(v(.039+.434*t,ang,.008+.019*sin(pi*t)**1.4))
                    rr.append(.0005+(.017 if j else .021)*sin(t*pi)**.54)
                tube('Scute / ilium',pts,rr,cap if j else skin,p,13,1)
    # Posterior kneecap. Bend the exposed plate into the end of the femur.
    p,v=form('Posterior thigh / long extensor',41)
    shell=D.objects['Posterior thigh / long extensor']
    verts=shell.data.vertices
    axis=(sum((u.co for u in list(verts)[-41:]),V())/41-sum((u.co for u in list(verts)[-246:-205]),V())/41).normalized()
    centre=sum((u.co for u in list(verts)[-41:]),V())/41
    for j in range(12):
        ang=j*TAU/12
        path=[]
        for k in range(14):
            t=k/13
            w=t**1.218
            z=v(.753+.247*w,ang+.33*sin(t*3.14)+.088*sin(8*t+ang),.0018+.012*sin(t*pi)**.84)
            z=z.lerp(centre+axis*.009,smooth((t-.831)/.167))
            path.append(z)
        pipe('Patella / split end',path,[.0005+.0103*max(0.,sin(pi*k/13))**.6 for k in range(14)],cap if j%3 else skin,p,ring=2,steps=3)
    # No white plate on the foreshortened X-facing ends.
    heel=tissue('Eidolon • meniscus',(.0025,.0021,.0024),(.025,.018,.019),71,.357,.464,.07,.088,485,.0009,.43)
    for name,n in [('Posterior thigh / long extensor',41),('Tibial blades',32)]:
        q=D.objects[name];me=q.data
        me.materials.append(heel)
        endidx=len(me.vertices)-n*4
        for face in me.polygons:
            if (name.startswith('Posterior') and max(face.vertices)>endidx) or (name.startswith('Tibial') and min(face.vertices)<n*5):face.material_index=1
rear_layers()


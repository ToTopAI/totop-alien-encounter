"""Short palatal spines and viscous drainage. Geometry stays on the macro setup."""
from mathutils.geometry import interpolate_bezier
def palate():
    rnd=random.Random(823776);rand=rnd.uniform
    p=db['SUTURE / macro station'];v=db['05 / resonating cavity'].data.vertices
    def at(f,u):
        a=(f%1)*268;i=int(a);j=u*48;k=int(j)
        def near(row):
            return v[row*268+i].co.lerp(v[row*268+(i+1)%268].co,a-i)
        return near(k).lerp(near(k+1),j-k)
    def base_ma(n,col,spec,emit,rough):
        t=D.materials.new(n);t.use_nodes=True
        bs=t.node_tree.nodes['Principled BSDF']
        for tag,c in [('Base Color',(*col,1)),('Coat Weight',spec),('Coat Roughness',.147),('Roughness',rough),('Emission Color',(*col,1)),('Emission Strength',emit)]:bs.inputs[tag].default_value=c
        return t
    mucosa=base_ma('Hypopharynx / wet recess',(.025,.0064,.0053),.203,.181,.475)
    ch_ptr=base_ma('Hypopharynx / nacre',(.116,.075,.051),.318,.15,.296)
    gum=base_ma('Hypopharynx / venous bridge',(.039,.013,.012),.26,.126,.323)
    # Derive the posterior parts from the interior of the existing mouth.
    for start,stop,count in [(-.143,.153,15),(.313,.679,19)]:
        for j in range(count):
            t=start+(stop-start)*(j+.3+rand(-.16,.19))/count
            u=.311+.038*sin(t*34)+rand(-.027,.027)
            a=at(t,u);b=at(t,u+.238);d=at(t+.006,u)-at(t-.006,u)
            inside=V((-a.x,0,-a.z-.022)).normalized()
            axis=(inside+V((0,.103,0))+d.normalized()*rand(-.123,.132)).normalized()
            U=axis.cross(V((0,1,0))).normalized()
            W=axis.cross(U).normalized()
            L=rand(.0161,.0282)*(.863+.165*cos(j*2.47))
            a0=a+V((0,-.004,0))
            radius=rand(.0029,.00563)
            pp=[a.lerp(b,q)+inside*(.007*sin(pi*q)) for q in (0.,.23,.59,.96)]
            filament('Palatine / groove',pp,[.002,.004,.0045,.00064],mucosa,p)
            rows=[];faces=[];n=10
            for k,(h,w,curv) in enumerate([(-.4,.02,0.),(-.146,.91,0.),(.023,1.,0.),(.35,.81,-.14),(.74,.43,-.08),(.99,.051,.16),(1.,.001,.18)]):
                center=a0+h*L*axis+V((0,L*curv,0))
                for i in range(n):
                    ang=i*2*pi/n
                    rows.append(center+(U*cos(ang)+W*sin(ang)*1.2)*radius*w*(1+.086*cos(ang*5+h)))
                    if k:
                        a1=(k-1)*n+i;b1=(k-1)*n+(i+1)%n
                        faces.append((a1,b1,b1+n,a1+n))
            mesh('Palatine / secondary cusp',rows,faces,p,ch_ptr,1)
            if j%3==1:
                filament('Palate / bridge',[at(t-.018,u),a0+inside*.003,at(t+.026,u)], [.001,.0034,.001],gum,p)
    # Small drops adhere to the curved strands. The jaws keep their original hold.
    fluid=D.materials['10 / brine']
    lines=[q for q in p.children if q.name.startswith('Brine / viscous thread')]
    for j,line in enumerate(lines):
        if j not in (0,1,3,4):continue
        bp=line.data.splines[0].bezier_points
        pts=[]
        for b1,b2 in zip(bp,bp[1:]):
            pts+=list(interpolate_bezier(b1.co,b1.handle_right,b2.handle_left,b2.co,30))[:-1]
        pts+=[bp[-1].co.copy()]
        ds=np.cumsum([0.]+[(a-b).length for a,b in zip(pts[1:],pts)])
        def point(q):
            s=q*ds[-1];k=min(len(pts)-2,int(np.searchsorted(ds,s)))
            return pts[k-1].lerp(pts[k],(s-ds[k-1])/max(.000001,ds[k]-ds[k-1]))
        w=rand(.00057,.00122);xyz=[];ff=[];N=10
        for iv,(h,r0) in enumerate([(-1.93,.01),(-1.74,.834),(-.91,1.07),(.03,.72),(.965,.46),(1.69,.096),(2.15,.001)]):
            for kk in range(N):
                ang=2*pi*kk/N
                xyz.append(V((r0*cos(ang),r0*sin(ang),h))*w)
                if iv:
                    a=(iv-1)*N+kk;b=(iv-1)*N+(kk+1)%N
                    ff.append((a,b,b+N,a+N))
        x=mesh('Saliva / pendant glint',xyz,ff,p,fluid,1)
        q0=[.114,.3,.08,.24,.121][j];dur=rand(.332,.529)
        for f in range(195,242):
            g=max(0,(f-203)/32)
            loc=point(min(.987,q0+dur*g**1.82))
            keyshot(x,'location',f,loc)
palate()


"""Full-volume anatomical lofts in calibrated camera space. After construction
all vertices and UVs are local to the 3D part. No facing cards or live projections."""
atlas03=D.images.load(str(ROOT/'分镜'/'V04_制作参考'/'07_四肢着地短齿.png'))
atlas03.name='07 • osteoderm / pigment reference'
def pbr03(title,rough,energy,c0,c1,metal=.13,coat=.25,st=.92):
    m,b=base('Eidolon • '+title,c1,metal,rough,coat,.159)
    tc=node(m,'TexCoord',-1630,500)
    tx=node(m,'TexImage',-1030,660);tx.image=atlas03;tx.extension='EXTEND'
    feed(m,tc.outputs['UV'],tx.inputs['Vector'])
    broad=noise(m,25,5.7,.64,.26);micro=noise(m,341,4.9,.67,.24,y=-200)
    col=ramp(m,broad,[(.205,c0),(.714,c1)])
    attr=node(m,'Attribute',-760,820);attr.attribute_name='Chromatophores'
    weight=mathnode(m,'MULTIPLY',attr.outputs['Fac'],st)
    color=tint(m,weight,col,tx.outputs[0])
    feed(m,color,b.inputs['Base Color'])
    feed(m,color,b.inputs['Emission Color'])
    b.inputs['Emission Strength'].default_value=energy
    feed(m,ramp(m,micro,[(.18,rough*.63),(.72,rough*1.28)]),b.inputs['Roughness'])
    z=bump(m,b,broad,.00098,.25);z=bump(m,b,tx.outputs[0],.00066,.22,z)
    bump(m,b,micro,.00064,.35,z)
    return m
ebony=pbr03('abdominal keel',.312,.413,(.004,.003,.004),(.041,.023,.022),.17,.29)
oss=pbr03('armoured vault',.278,.509,(.003,.004,.006),(.021,.029,.037),.245,.362)
gristle=pbr03('intercostal folds',.349,.419,(.012,.004,.004),(.095,.036,.027),.11,.19)
ribmat=pbr03('rib edge',.311,.529,(.028,.017,.011),(.215,.154,.112),.09,.177,.86)
hookmat=pbr03('keratin',.236,.432,(.048,.03,.021),(.283,.236,.177),.24,.337,.78)
lining=pbr03('throat ridge',.418,.29,(.003,.002,.003),(.029,.005,.009),.07,.132,.85)
lacquer=tissue('Eidolon • wet carbon',(.0021,.0025,.004),(.018,.021,.026),25,.108,.251,.26,.4,365,.00036)
fascia=tissue('Eidolon • ligaments',(.012,.003,.002),(.076,.026,.019),47,.17,.305,.11,.276,335,.00037)
vein=tissue('Eidolon • vascular webs',(.008,.002,.003),(.09,.023,.017),87,.18,.38,.09,.25,479,.00042)
enam=tissue('Eidolon • teeth',(.143,.114,.101),(.549,.458,.381),121,.187,.321,.184,.315,592,.00021)
ebs=enam.node_tree.nodes['Principled BSDF']
ebs.inputs['Emission Color'].default_value=(.378,.329,.301,1)
ebs.inputs['Emission Strength'].default_value=.213
occl=tissue('Eidolon • canals',(.00045,.00047,.0006),(.006,.003,.004),52,.29,.39,.037,.146,464,.00032)
creature=obj('EIDOLON / motion')
creature.empty_display_size=.14
pivots={}
def pivot(n,p):
    o=obj('E / '+n,parent=creature,loc=p)
    o.rotation_mode='QUATERNION'
    pivots[o]=p.copy()
    return o
def carve(n,pp,rr,m,p,N=12,sd=1):
    points=[v-pivots[p] for v in pp]
    return tube(n,points,rr,m,p,N=N,sd=sd,ref=(0,1,0))
def fil(n,pp,rr,m,p,steps=4,ring=1):
    return pipe(n,[v-pivots[p] for v in pp],rr,m,p,steps=steps,ring=ring)
def node3(n,wp,r,m,p,rot=v0,N=16):
    return ball(n,wp-pivots[p],r,m,p,rot=rot,N=N)
def uvdata(o,uvs,weights):
    me=o.data
    arr=me.uv_layers.new(name='Pigment')
    i=np.empty(len(me.loops),np.int32);me.loops.foreach_get('vertex_index',i)
    arr.data.foreach_set('uv',np.ascontiguousarray(np.asarray(uvs,dtype=np.float32)[i].reshape(-1)))
    atb=me.attributes.new('Chromatophores','FLOAT','POINT')
    atb.data.foreach_set('value',np.array(weights,dtype=np.float32))
def interp(arr,s):
    t=(len(arr)-1)*s;i=min(len(arr)-2,int(t));t-=i
    a0,a1,a2,a3=[arr[max(0,min(len(arr)-1,j))] for j in (i-1,i,i+1,i+2)]
    return a1+.5*t*(a2-a0+t*(2*a0-5*a1+4*a2-a3+t*(3*(a1-a2)+a3-a0)))
def loft(n,p,m,ctrl,deep=.89,mode=0,rim=.025,detail=1.,groove=0.,N=32,M=0,paint=1.,ret=False):
    # Knots specify centre (u,v), distance from lens, section radius and optional
    # anteroposterior fullness. Kernel shape and depth are independent of UV.
    c=[np.array((*t,1.) if len(t)==4 else t,dtype=np.float64) for t in ctrl]
    M=M or (len(c)-1)*5
    arr=[];uv=[];weights=[]
    def surface(f,theta,offs=0):
        x,y,d,r,h=interp(c,f);r=max(.135,r)
        aa,bb=interp(c,min(1,f+.002)),interp(c,max(0,f-.002))
        theta0=atan2(aa[1]-bb[1],aa[0]-bb[0])
        if mode==1:normal=(0.,1.)
        elif mode==-1:normal=(-1.,0.)
        else:normal=(-sin(theta0),cos(theta0))
        a=cos(theta);b=sin(theta)
        scale=1+detail*(.017*sin(theta*3+f*7.7)+.013*sin(theta*6+f*3.6)+.011*sin(theta*4+f*18)+.005*cos(theta*11-6*f))
        scale+=groove*(.582*sin(theta*13-f*2.62)+.248*sin(theta*23+f*6.418)+.117*sin(theta*47+f*5.41))
        dist=r*a*scale
        xx=x+normal[0]*dist;yy=y+normal[1]*dist
        depth=max(.15,d-(b*deep*h*r*.937/LENS)*d*scale-offs)
        coord=at(xx,yy,depth)
        uv1=(x+normal[0]*dist*(1-rim))/941,1-(y+normal[1]*dist*(1-rim))/1672
        w=paint*float(smooth((b+.278)*1.785))
        return coord,uv1,w
    def point(q,a=pi/2,dz=0):return surface(q,a,dz)[0]
    for j in range(M+1):
        row=[]
        for k in range(N):
            pt,v,w=surface(j/M,TAU*k/N)
            row.append(pt-pivots[p]);uv.append(v);weights.append(w)
        arr.append(row)
    o=grid(n,arr,m,p,subd=1)
    # Reversed sections must keep outward winding.
    axis=point(.51,0)-point(.49,0)
    normal=(arr[M//2][1]-arr[M//2][0]).cross(axis)
    if normal.dot(arr[M//2][0]-arr[M//2][N//2])<0:o.data.flip_normals()
    uvdata(o,uv,weights)
    return point if ret else o
def profile(n,p,mat,ctrl,**kw):
    # x, top, bottom and axial distance
    return loft(n,p,mat,[(x,(a+b)*.5,d,(b-a)*.5) for x,a,b,d in ctrl],mode=1,**kw)
def fibres(surface,p,m,n=7,width=.003,span=(.06,.96),arc=(.42,2.71),seed=0):
    r=random.Random(seed+627)
    for j in range(n):
        start=span[0]+r.uniform(0.,.14);end=span[1]-r.uniform(0,.15)
        angle=mix(*arc,j/max(n-1,1))
        phase=r.uniform(0,TAU)
        pp=[surface(mix(start,end,i/11),angle+.086*sin(4.164*i/11+phase)+i*.014,.0016) for i in range(12)]
        t=r.uniform(.39,1.27)*width
        fil('Fibrous cable',pp,[t*(.11+.875*sin(pi*i/11)**.68) for i in range(12)],m,p,ring=1)
def tendon_line(n,p,m,pts,r,d):
    return carve(n,[at(x,y,h) for (x,y),h in zip(pts,d)],r,m,p)


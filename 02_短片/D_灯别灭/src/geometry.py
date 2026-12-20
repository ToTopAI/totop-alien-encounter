def cat(arr,u,wrap=False):
    m=len(arr);q=u*(m if wrap else m-1);i=math.floor(q);t=q-i
    a,b,c,d=[arr[k%m if wrap else min(m-1,max(k,0))] for k in (i-1,i,i+1,i+2)]
    return b+.5*t*(c-a+t*(2*a-5*b+4*c-d+t*(3*(b-c)+d-a)))
def worn(n,c,metallic=.19,rgh=.21,coat=.46,amp=.0014,freq=46,stain=.39):
    m=metal(n,c,metallic,rgh,coat)
    nt=m.node_tree
    def nd(t,x,y):
        o=nt.nodes.new('ShaderNode'+t);o.location=(x,y);return o
    b=nt.nodes['Principled BSDF'];link=nt.links.new
    tx=nd('TexCoord',-1240,190)
    noise=nd('TexNoise',-970,250);noise.inputs['Scale'].default_value=freq;noise.inputs['Roughness'].default_value=.68;noise.inputs['Detail'].default_value=6.5;noise.inputs['Distortion'].default_value=.28
    link(tx.outputs['Object'],noise.inputs[0])
    rampn=nd('ValToRGB',-635,284)
    link(noise.outputs['Fac'],rampn.inputs[0])
    el=rampn.color_ramp.elements
    el[0].position=.256;el[0].color=(*[v*(1-stain) for v in c],1)
    el[1].position=.752;el[1].color=(*[v*(1+stain) for v in c],1)
    link(rampn.outputs[0],b.inputs['Base Color'])
    val=nd('MapRange',-618,31);val.inputs[1].default_value=.25;val.inputs[2].default_value=.75
    val.inputs[3].default_value=rgh*.64;val.inputs[4].default_value=rgh*1.56
    link(noise.outputs[0],val.inputs[0]);link(val.outputs[0],b.inputs['Roughness'])
    bump=nd('Bump',-374,-267);bump.inputs['Strength'].default_value=.41;bump.inputs['Distance'].default_value=amp
    link(noise.outputs[0],bump.inputs['Height'])
    p=nd('TexNoise',-951,-220);p.inputs['Scale'].default_value=freq*8.44;p.inputs['Roughness'].default_value=.62;p.inputs['Detail'].default_value=3.44
    link(tx.outputs['Object'],p.inputs[0])
    s=nd('Bump',-168,-312);s.inputs['Strength'].default_value=.47;s.inputs['Distance'].default_value=amp*.16
    link(p.outputs[0],s.inputs['Height']);link(bump.outputs[0],s.inputs['Normal']);link(s.outputs[0],b.inputs['Normal'])
    return m
def fabric(n,rows,m,par=None,sd=0,ends=True,invert=False):
    v=[p for row in rows for p in row]
    N=len(rows[0]);fs=[]
    for i in range(len(rows)-1):
        for j in range(N):
            a=i*N+j;b=i*N+(j+1)%N
            fs.append((a,b,b+N,a+N))
    if ends:fs+=[tuple(range(N-1,-1,-1)),tuple(range(len(v)-N,len(v)))]
    if invert:fs=[k[::-1] for k in fs]
    return mesh(n,v,fs,m,par,True,sd)
def lathe(n,pr,m,par,N=88,lobes=0,amps=.0):
    rows=[]
    for item in pr:
        y,r0=item[:2]
        delta=item[2] if len(item)>2 else amps
        def pt(t):
            radius=(r0+delta*max(0,cos(t*lobes))**2.25)*.001
            return (radius*cos(t),y*.001,-radius*sin(t))
        rows.append([pt(TAU*j/N) for j in range(N)])
    return fabric(n,rows,m,par,0,False)
def path_skin(n,coords,rads,m,N=24,flat=1.,steps=30):
    pts=[V(p) for p in coords];rows=[];up=V((0,0,1))
    for i in range(steps+1):
        u=i/steps;o=cat(pts,u);T=(cat(pts,u+.001)-cat(pts,u-.001)).normalized()
        side=up.cross(T).normalized();up=T.cross(side)
        rows.append([o+max(.0001,cat(rads,u))*(side*cos(j*TAU/N)+up*flat*sin(j*TAU/N)) for j in range(N)])
    return fabric(n,rows,m)
def morph(obj0,t,positions):
    k=obj0.shape_key_add(name=f'Pose {t:03}',from_mix=False)
    k.data.foreach_set('co',np.asarray(positions,dtype=np.float32).ravel())
    for f,v in [(t-1,0.),(t,1.),(t+1,0.)]:key(k,'value',f,v)
def visible_between(x,i,j):
    for t,v in [(0,True),(i-1,True),(i,False),(j,False),(j+1,True),(242,True)]:
        key(x,'hide_render',t,v);key(x,'hide_viewport',t,v)


# A continuous plated appendage. Distance along a curved rail, then parallel transport a second
# coordinate system through the curling tip. Plates carry their own thickness and recessed meridians.
group('14 • Suture / caudal process')
shale=worn('D / aragonite over black shell',(.008,.011,.017),.318,.246,.313,.00335,48,.821)
sinew=worn('D / caudal sheath',(.027,.007,.005),.12,.267,.48,.0032,46,.76)
line=worn('D / keratin crests',(.074,.046,.035),.253,.239,.31,.00096,62,.76)
blade=worn('D / glaucous hook',(.024,.027,.034),.157,.233,.253,.00107,71,.57)
# Base pose turned away from the cargo floor corner, then into the blind spot
rail=[V(v) for v in [(.859,-1.425,.044),(.691,-1.268,.044),(.483,-1.226,.06),(.238,-1.177,.089),(.059,-1.027,.098),(.009,-.783,.11),(-.008,-.539,.116),(-.118,-.305,.128),(-.317,-.158,.104),(-.58,-.096,.138),(-.85,-.063,.137),(-1.116,.049,.183),(-1.42,.169,.223),(-1.74,.262,.327),(-2.109,.41,.381),(-2.42,.618,.411),(-2.717,.798,.417)]]
spacing=[cat(rail,j/800) for j in range(801)]
arc=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(np.asarray(spacing),axis=0),axis=1))]
def base_line(s0):
    return cat(rail,float(np.interp(s0,arc,np.linspace(0,1,len(arc)))))
# Construct sculpture as a table of (longitudinal, transverse, vertical) millimetres on moving path
tv=[];tf=[];ti=[]
def append_sections(rows,idx=0):
    init=len(tv);N=len(rows[0])
    for j,row in enumerate(rows):
        tv.extend(row)
        if j>0:
            for k in range(N):
                a=init+N*(j-1)+k;b=init+N*(j-1)+(k+1)%N
                tf.append((a,b,b+N,a+N));ti.append(idx if type(idx)==int else idx(k,j))
    tf.extend([tuple(range(init+N-1,init-1,-1)),tuple(range(len(tv)-N,len(tv)))]);ti.extend([0,0])
def tr(s0):return .0175+.068*(1.-exp(-s0*2.26))
rows=[]
for i in range(230):
    s0=.17+i*.00855;r0=tr(s0)*(.676+.04*sin(348*s0))
    rows.append([(s0,cos(t)*r0*(1+.034*sin(7*t)),sin(t)*r0*.89) for t in [j*TAU/30 for j in range(30)]])
append_sections(rows,1)
s0=.225
for i in range(18):
    r0=tr(s0)*(1+.045*sin(i*2.346)+.032*cos(i*3.707));pitch0=r0*(1.256+.122*sin(i*1.861)+.07*sin(i*4.267))
    profile=[(-.81,.62),(-.78,.957),(-.738,1.036),(-.673,1.042),(-.627,.961),(-.536,.946),(-.314,.997),(-.054,1.048),(.144,1.),(.243,.865),(.262,.72),(.325,.698)]
    def plate(t,p0,j):
        crest=max(0,sin(t))**7
        lobe=.059*cos(6*t)+.045*cos(19*t+1.3*p0)+.018*sin(9*t+i*2+p0*3.2)-.127*max(0,cos(4*t+.215*sin(i)))**11
        radius=r0*j*(1.+lobe)
        return (s0+pitch0*(p0-.291*crest-.104*cos(2*t)+.141*sin(4*t+i*.176)-.124*cos(t*3+i*.307)+.039*cos(t*5+.39*i)),cos(t)*radius,sin(t)*radius*(.886+.48*crest))
    rows=[[plate(k*TAU/48,t,j) for k in range(48)] for t,j in profile]
    append_sections(rows,lambda k,j: 3 if j==3 and 3<k<21 else (1 if j in (5,6) and k%4!=0 else 0))
    # ridged flexible scutes and articular pits
    spine=[]
    for l,h,w in [(.12,.67,.36),(.0,1.05,.387),(-.26,1.381,.316),(-.57,1.656,.231),(-.834,1.805,.11),(-1.21,1.936,.008)]:
        spine.append([(s0+r0*(l*(1.17+.145*sin(i*2.312))+.62*w*sin(t)),r0*(w*cos(t)+.102*h*sin(.76*i)),r0*(h*(1.+.119*sin(1.77*i))+.81*w*sin(t))) for t in [k*TAU/18 for k in range(18)]])
    append_sections(spine,lambda k,j:3 if j<5 else 2)
    # Backward-facing serrated side vanes interrupt the transverse rings.
    for side in (-1,1):
        base=(.8 if side==1 else 2.34)+.14*cos(i*2.49+side*.74)
        frill=[]
        for h,sw,fw in [(.072,.82,.167),(-.093,1.004,.217),(-.291,1.117,.138),(-.695,1.156,.087),(-1.118,1.093,.005)]:
            frill.append([(s0+r0*(h+fw*.42*sin(t)),r0*(cos(base)*sw+fw*cos(t)),r0*(sin(base)*sw*1.14+fw*sin(t))) for t in [TAU*g/16 for g in range(16)]])
        append_sections(frill,lambda k,j:0 if j<3 else 3)
    s0+=pitch0
# curved stinger, lateral cutting edges
rows=[]
for i in range(42):
    u=i/41;s0=.246*u;w=.038*(sin(u*pi*.686)**1.55)+.00024
    row=[]
    for k in range(32):
        a0=k*TAU/32
        row.append((s0,cos(a0)*w*.572,sin(a0)*w*(1.63+.125*cos(6*a0))+.082*(1-u)**3-.019*sin(u*pi)))
    rows.append(row)
append_sections(rows,lambda k,j:2 if k in (7,8,23,24) or j<7 else 3)
tailco=np.asarray(tv)
# A short impulse in the distal tip travels back as the body contracts
def slide(t):
    offset=value(t,[(0,.018),(16,.021),(20,.03),(23,.084),(25,.2),(27,.424),(29,.74),(31,1.18),(33,1.62),(37,2.05)])
    s=np.linspace(-.04,2.23,402)
    xyz=np.vstack([np.interp(s+offset,arc,j) for j in np.array(spacing).T]).T
    a0=.046*np.exp(-((s-.152)/.363)**2)*np.exp(-((t-24.8)/3.48)**2)
    xyz[:,1]+=a0*np.sin(.602*(t-16)+5*s)
    xyz[:,2]+=a0*(.45+.55*np.sin(.506*(t-19.5)+7*s))
    xyz[:,2]=np.minimum(xyz[:,2],.042+.047*(1-np.exp(-s*2.46))+a0*.32);xyz[:,2]=np.maximum(xyz[:,2],.035+.043*(1-np.exp(-s*2.46)))
    a=tailco[:,0]
    p=np.column_stack([np.interp(a,s,v) for v in xyz.T])
    T=np.gradient(xyz,axis=0);T/=np.maximum(np.linalg.norm(T,axis=1)[:,None],1e-7)
    U=np.cross([0,0,1],T);U/=np.maximum(np.linalg.norm(U,axis=1)[:,None],1e-7)
    W=np.cross(T,U)
    twist=.213*np.sin(10*s-.27*t)+.072*np.sin(16*s+.23*t)+.066*np.sin(t*.09)
    u=np.cos(twist)[:,None]*U+np.sin(twist)[:,None]*W;w=np.cross(T,u)
    return p+np.column_stack([np.interp(a,s,v) for v in u.T])*tailco[:,1,None]+np.column_stack([np.interp(a,s,v) for v in w.T])*tailco[:,2,None]
tail=mesh('Suture / streamlining of the tail',slide(0),tf,shale)
for m in [sinew,line,blade]:tail.data.materials.append(m)
tail.data.polygons.foreach_set('material_index',np.asarray(ti,dtype=np.int32))
tail.shape_key_add(name='Rest')
for f in range(1,38):morph(tail,f,slide(f))
visible_between(tail,1,36)


def mm(p):return V(p)*.001
def gauss(x,c,k):return exp(-((x-c)/k)**2)
def superpow(x,h):return math.copysign(abs(x)**h,x)
# continuous cross sections, pressed knuckle folds and double stitched panels
def digit(i,points):
    thumb=i==4
    pts=[mm(v) for v in points]
    R=[14.1,14.8,13.77,12.,18.9][i]*.001
    M=44;N=36
    rows=[];hints=[];verts=[];faces=[];mats=[]
    def quad(a,b,c,d,m):faces.append((a,b,c,d));mats.append(m)
    extra=[(.187,.985),(.394,.914),(.626,.761),(.814,.536),(.92,.323),(.983,.073)]
    prev=None
    for j in range(M+1+len(extra)):
        q=min(j/M,1.)
        o=cat(pts,q)
        T=(cat(pts,min(1,q+.015))-cat(pts,max(0,q-.015))).normalized()
        if j==0:
            prev=V((0,0,1)) if thumb else V((1,0,0))
        U=(prev-T*prev.dot(T)).normalized();prev=U
        W=T.cross(U).normalized()
        rr=(1.136-.306*q+.063*gauss(q,.406,.071)+.074*gauss(q,.715,.05)+.057*gauss(q,.943,.08)) if not thumb else (1.398-.612*q+.109*gauss(q,.51,.061)+.05*gauss(q,.937,.14))
        for v in ([.38,.698] if not thumb else [.47,.716]):
            rr+=.034*sin((q-v)*197)*gauss(q,v,.071)
        if j>M:
            d,k=extra[j-M-1]
            o=o+T*R*d*.87;rr*=k
        row=[]
        for t in range(N):
            a=t*TAU/N
            fold=(.028*cos(5*a+j*.41)+.017*sin(a*7+j*.57)+.015*cos(a*2-j*.79))
            inside=max(0,-sin(a))
            fold+=.091*inside*sin(q*105+a*1.4)*gauss(q,.625,.12)
            factor=R*rr*(1+fold)
            pos=o+(U*superpow(cos(a),.854)*1.012+W*superpow(sin(a),.843)*.916)*factor
            row.append(pos)
        rows.append(row)
        hints.append((o,U,W))
    for j,row in enumerate(rows):
        verts.extend(row)
        if j>0:
            for t in range(N):
                m=0
                if 3<=t<15 and (7<j<17 or 19<j<30 or 34<j<46):m=1
                if 21<t<32 and (8<j<16 or 21<j<28 or 36<j<45):m=4
                if t in (1,16,19,34):m=2
                a=(j-1)*N+t;b=(j-1)*N+(t+1)%N
                quad(a,b,b+N,a+N,m)
    faces+=[tuple(range(N-1,-1,-1)),tuple(range(len(verts)-N,len(verts)))];mats+=[0,0]
    # Flat seams are fitted directly onto the animated skin rather than floating.
    def braid(j0,j1,t,r,m):
        start=len(verts)
        for j in range(j0,j1+1):
            p=rows[j][t%N];n=(p-hints[j][0]).normalized()
            R0=(rows[j][(t+1)%N]-rows[j][(t-1)%N]).normalized()
            amp=r*.001
            verts.extend([p+n*(.00014+amp*sin(k*pi/4))+R0*(amp*cos(k*pi/4)) for k in range(5)])
            if j>j0:
                first=start+5*(j-j0-1)
                for k in range(4):
                    a=first+k;quad(a,a+5,a+6,a+1,m)
    for t in (2,16,20,34):
        braid(3,45,t,.66,2)
        for jj in range(5,43,3):
            braid(jj,jj+1,t+(1 if t in (2,20) else -1),.36,3)
    return verts,faces,mats

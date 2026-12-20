"""Choose the knee angle on an exact two-bone reach circle.
The path cost operates on hip-relative knee positions across the whole take."""
def plan_knee(i):
    idx=np.arange(81,135)
    side,kind,parts,a0,b0,c0=limb03[i]
    L=(a0-b0).length;H=(b0-c0).length
    near=i==2;sgn=-1 if near else 1
    bins=112
    ang=np.arange(bins)*TAU/bins
    candidates=[];loss=[];axes=[]
    for frameidx in idx:
        f=int(frameidx)
        A,R=position03(f,i)
        C,footq,lift=ground03(f,i)
        v0=C-A;dist0=v0.length;v=v0.normalized()
        d=max(abs(L-H)+.019,min(dist0,L+H-.016))
        center=(L*L-H*H+d*d)/(2*d)
        radius=sqrt(max(0.,L*L-center*center))
        lft=UP.cross(v).normalized()
        ux=np.array(lft);uy=np.array(v.cross(lft))
        circle=np.array(v)*center+radius*(ux[None,:]*np.cos(ang[:,None])+uy[None,:]*np.sin(ang[:,None]))
        candidates.append(circle)
        # Relative target. Rear knee folds laterally with a high heel and clear lower leg.
        w=smooth(1-abs(f-105.6)/5.3)
        if near:
            goal=[-.081+.315*v.x-.331*w,-.564+.267*w,-.152-.052*lift+.065*w]
        else:
            goal=[.496+.12*v.x+.099*w,.348-.451*w,-.178-.133*w]
        cost=np.sum(((circle-np.array(goal)[None,:])*np.array([.92,1.2,1.9])[None,:])**2,axis=1)
        z=circle[:,2]+A.z
        cost+=41*np.maximum(.434-z,0.)**2+23*np.maximum(z-A.z-.041,0.)**2
        cost+=8*np.maximum(.036-sgn*circle[:,1]-(.21*w if not near else 0.),0.)**2
        # Keep the knee on the anatomically correct side of both shin and ankle.
        cost+=2.14*np.maximum(-.027-.252*w+sgn*(v0.y-circle[:,1]),0.)**2
        loss.append(cost)
    scores=loss[0]
    back=[]
    for j in range(1,len(idx)):
        delta=candidates[j-1][:,None,:]-candidates[j][None,:,:]
        penalty=np.sum((delta*np.array([1.,1.,1.19]))**2,axis=2)
        op=scores[:,None]+penalty*4.98+np.maximum(0.,penalty-.049)**2*84.
        back.append(np.argmin(op,axis=0))
        scores=loss[j]+np.min(op,axis=0)
    chosen=[int(np.argmin(scores))]
    for item in reversed(back):chosen.append(int(item[chosen[-1]]))
    return {int(f):V(pts[k]) for f,k,pts in zip(idx,chosen[::-1],candidates)}
knees03={i:plan_knee(i) for i in (2,3)}

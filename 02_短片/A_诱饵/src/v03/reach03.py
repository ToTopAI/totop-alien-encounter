"""Inspect leg reach against fixed world contacts and the deck studs."""
print('CHAR_REF',origin if 'origin' in globals() else 'rest')
for side,kind,bones,a0,b0,c0 in limb03:
    c=bones[-1]
    l1=(a0-b0).length;l2=(b0-c0).length
    print('CHAIN',side,kind,'lengths',round(l1,4),round(l2,4),'reach',round((a0-c0).length,4),'margin',round(l1+l2-(a0-c0).length,4))
    print('HOME',side,kind,*[tuple(round(x,4) for x in p) for p in [a0,b0,c0]])
    for ob in c.children:
        if ob.type!='MESH':continue
        q=[v.co+pivots[c] for v in ob.data.vertices]
        mn=min(q,key=lambda p:p.z)
        if mn.z<=.006 or 'Talon' in ob.name or 'Spur' in ob.name:print('PAD',side,kind,ob.name,tuple(round(t,4) for t in mn))
print('CENTER',hip0,sternum0,skull0)


"""Small moving effects, haze and power fluctuations."""
group('11 • Vapour and spall')
def vapour(name,loc,radii,colr,amount,v):
    # True 3D density within an ellipsoidal region. No transparent cards.
    m=D.materials.new(name);m.use_nodes=True
    m.node_tree.nodes.remove(m.node_tree.nodes['Principled BSDF'])
    tex=node(m,'TexCoord',-1600,100).outputs['Generated']
    dist=node(m,'VectorMath',-1390,0);dist.operation='DISTANCE'
    feed(m,tex,dist.inputs[0]);dist.inputs[1].default_value=(.5,.5,.5)
    fall=ramp(m,dist.outputs[1],[(.09,1.),(.495,0.)])
    speed=node(m,'VectorMath',-1210,700);speed.operation='ADD'
    feed(m,tex,speed.inputs[0])
    for i,fac in [(1,0),(240,1)]: key(speed.inputs[1],'default_value',i,V(v)*fac)
    mist=noise(m,3.03,3,.59,.51,vec=speed.outputs[0])
    fog=mathnode(m,'MULTIPLY',ramp(m,mist,[(.33,0),(.535,.13),(.637,.82),(.725,1)]),fall)
    k=node(m,'VolumeScatter')
    k.inputs['Color'].default_value=rgba(colr)
    k.inputs['Anisotropy'].default_value=.21
    feed(m,mathnode(m,'MULTIPLY',fog,amount),k.inputs['Density'])
    m.node_tree.links.new(k.outputs[0],m.node_tree.nodes['Material Output'].inputs['Volume'])
    o=box(name,loc,[x*2 for x in radii],m);o.visible_shadow=False
    return o
vapour('Dry ice / right return',(2.872,2.864,.862),(.94,1.73,1.57),(.54,.672,.763),1.638,(-.919,.02,.821))
vapour('Dry ice / crossing',(-.442,2.728,2.59),(.94,.81,.887),(.569,.71,.786),2.12,(-.812,.113,.969))
vapour('Dry ice / leak',(-.87,-3.381,.276),(.974,1.623,.51),(.513,.73,.83),1.19,(-1.772,.031,.009))
for lampObject in D.objects:
    if lampObject.type!='LIGHT':continue
    if lampObject.name.startswith('Red spill') or lampObject.name.startswith('Red edge'):
        energy=lampObject.data.energy
        phase=lampObject.location.y*12.3
        for f in range(0,243,3):
            key(lampObject.data,'energy',f,energy*(.69+.51*sin(f*.159+phase)))
    if lampObject.name.startswith('Ballast'):
        e0=lampObject.data.energy
        jf=52 if lampObject.location.y<0 else 132
        phase=int((lampObject.location.y%1.)*9)
        for j,amp in [(-18,1),(-9,1),(-8,.241),(-7,.55),(-6,.93),(-4,.84),(-2,.93),(-1,.425),(5,.413),(7,.85),(17,.904)]:
            key(lampObject.data,'energy',jf+phase+j,e0*amp)
# chipped paint spalls break loose at the impact. Small speck sizes in metres.
for i in range(16):
    p=V((-.218+rng(-.012,.014),.466+rng(-.026,.012),1.103+rng(-.031,.031)))
    v=V((rng(.061,1.452),rng(-.98,.26),rng(.48,2.674)))
    w=rng(.00092,.0071)
    chip=box('Flake / shed',p,(w,w*.28,w*1.45),warn if i%4 else iron)
    pose(chip,154,sz=.0001)
    for f in range(155,175):
        u=(f-155)/24
        q=p+v*u+V((0,0,-4.9*u*u))
        pose(chip,f,q,(u*i*2+1.28,u*(i+22),-u*i),float(clamp(1-u**3*3)))


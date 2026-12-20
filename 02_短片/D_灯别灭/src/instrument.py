# Impact-resistant inspection torch. Lens at y=0, barrel points straight down the local +Y axis.
group('16 • Inspector / F11')
src('digit')
carbon=worn('F11 / etched alloy',(.055,.063,.077),.73,.312,.14,.00032,121)
rubber=worn('F11 / black neoprene',(.013,.015,.019),.05,.54,.02,.0005,290)
raw=worn('F11 / bead blasted aluminium',(.362,.392,.418),.861,.29,.13,.000125,192)
ochre=worn('F11 / worn safety collar',(.531,.205,.033),.44,.36,.12,.00024,151,.694)
band=worn('F11 / pale ceramic',(.71,.72,.68),.16,.22,.21,.00011,90)
brass=ma['EVA / oxidised fittings']
def ring(n,y,w,r0,dr,m):
    bevel=min(.51,w*.191,dr*.28)
    return lathe('F11 / '+n,[(y-w/2,r0),(y-w/2,r0+dr-bevel),(y-w/2+bevel,r0+dr),(y+w/2-bevel,r0+dr),(y+w/2,r0+dr-bevel),(y+w/2,r0)],m,torch)
lathe('F11 / turned core',[(-233,0),(-233,22),(-231,24),(-206,24),(-201,22),(-89,22),(-84,24.5),(-69,24.5),(-63,28),(-43,36),(-41,37.4),(-22,38.5),(-14,41),(-1,41.4),(1,40.7),(1,37),(-9,36),(-14,2),(-14,.001)],carbon,torch)
for i in range(5):
    ring('dissipator',-66+i*5.01,3.28,25+i*2.23,6.87-i*.41,carbon)
for i in range(10):
    ring('head knurl',-39+i*1.71,.88,36.51+.076*i,2.41,carbon)
ring('safety band',-18.2,6.1,38,2.99,ochre)
ring('lip',-13.9,1.23,38.91,2.76,raw)
ring('rubber seat',-8,9.71,39.35,3.64,rubber)
ring('lip',-2.61,2.22,39,4.18,raw)
ring('seal',-80.23,3.54,24.45,2.5,brass)
ring('crown',-91.1,7.55,21.7,3.37,rubber)
ring('stop',-218,9.83,22.8,2.7,carbon)
ring('rear cap',-230,5.81,23,1.86,ochre)
ring('rear switch',-234,3.31,.03,17.64,rubber)
lathe('F11 / thermal slots',[(-44,33),(-42,36,2),(-40.5,37,2.48),(-20,38,2.48),(-18,38,.2)],carbon,torch,256,16)
lathe('F11 / front protector',[(-3.15,41.014),(-2.19,42.316),(-1.0,43.72),(4.4,43.72),(5.7,42.74),(5.7,40.29),(4.8,39.11),(-2,39.11)],rubber,torch)
for i in range(9):
    theta=i*TAU/9
    box('F11 / grip pad',(.04236*cos(theta),.0046,.04236*sin(theta)),(.0047,.014,.01),rubber,.00171,torch,(0,-theta,0))
# Anodised index strip with tiny engraved separators
for i in range(3):
    ring('collar',-74.4-i*1.8,.59,24,1.16,raw)
for i in range(36):
    theta=i*TAU/36
    box('F11 / detent',(.0411*cos(theta),-.0182,.0411*sin(theta)),(.00023,.0044 if i%6==0 else .0023,.00123),raw if i%6==0 else carbon,.00006,torch,(0,-theta,0))
# Grip. A new closed hand wraps the same continuous glove panels around a 44 mm barrel.
digits=[
 [(-41,43,-10),(-46,38,11),(-47,31,27),(-46,17,40),(-44,-1,44),(-42,-15,41),(-40,-25,31),(-39,-27,22)],
 [(-17,43,-3),(-17,39,15),(-17,32,33),(-15,16,45),(-14,-1,47),(-14,-17,43),(-14,-27,30),(-14,-28,18)],
 [(11,44,-7),(12,39,13),(13,32,31),(14,17,43),(15,1,46),(15,-15,42),(14,-25,33),(12,-27,23)],
 [(34,42,-15),(39,39,3),(41,33,21),(40,23,35),(39,8,41),(38,-6,39),(37,-18,34),(36,-24,26)],
 [(-43,33,-56),(-58,21,-49),(-63,3,-36),(-61,-15,-27),(-52,-26,-20),(-39,-32,-15),(-25,-33,-9),(-13,-33,-7)]]
for i,n in enumerate(['index','middle','ring','little','opposed thumb']):
    ob=db['EVA / '+n];ob.shape_key_clear()
    vv,_,_=digit(i,digits[i])
    assert len(vv)==len(ob.data.vertices)
    ob.data.vertices.foreach_set('co',np.asarray(vv,dtype=np.float32).reshape(-1))
    ob.data.update()
glove.parent=torch
rq=Q((0,1,0),rad(24))@Q((0,0,1),-pi/2)
glove.rotation_mode='QUATERNION';glove.rotation_quaternion=rq
glove.location=V((0,-.154,0))-rq@V((0,.0065,.0085))
for f,(p0,cq,lamp,axis,tq) in tracks.items():
    lever=glove.location+rq@fore.location
    wrist=lamp+tq@lever
    elbow=p0+cq@V((-.25,-.426,-.071))
    fq=(tq@rq).inverted()@V((0,0,-1)).rotation_difference((elbow-wrist).normalized())@Q((0,0,1),-.726)
    pose(fore,f,rot=fq)

# Frosted rear face of the lens gasket. A minute amount of the same beam returns through the
# lower lip, revealing the fluted bonnet and glove when the main beam is on. No pilot light.
lipmat=D.materials.new('F11 / diffuse return within the bezel')
lipmat.use_nodes=True;nt=lipmat.node_tree
em=nt.nodes.new('ShaderNodeEmission');em.inputs['Color'].default_value=(.795,.906,1.,1.)
nt.links.new(em.outputs[0],nt.nodes['Material Output'].inputs['Surface'])
for f in tracks:
    key(em.inputs['Strength'],'default_value',f,.195*value(f,output)**.795*48.**.205*(1-ramp(f,175,206)))
ring0=lathe('F11 / internal gasket scatter',[(-2.1,42),(-2.2,53),(-2.3,59.6)],lipmat,torch,72)
ring0.location.z=.0094
ring0.visible_camera=False
ring0.visible_glossy=False;ring0.visible_shadow=False
ring0.visible_volume_scatter=False

# The grip catches grazing light on its worn knuckles.
ring0.visible_glossy=True
path0=nt.nodes.new('ShaderNodeLightPath');path0.location=(-420,580)
frac0=nt.nodes.new('ShaderNodeMixRGB');frac0.location=(-195,643);em.location=(54,549)
frac0.inputs[1].default_value=(.795,.906,1.,1.)
frac0.inputs[2].default_value=(.052,.061,.071,1.)
nt.links.new(path0.outputs['Is Glossy Ray'],frac0.inputs[0]);nt.links.new(frac0.outputs[0],em.inputs['Color'])
def recondition(m,amount):
    nt=m.node_tree;b=nt.nodes.get('Principled BSDF')
    if b is None:return
    s=b.inputs['Base Color']
    if s.is_linked:
        orig=s.links[0].from_socket
        k=nt.nodes.new('ShaderNodeMixRGB');k.location=(-262,660);k.blend_type='MULTIPLY'
        k.inputs[0].default_value=1.;k.inputs[2].default_value=(amount,amount*1.036,amount*1.065,1)
        nt.links.new(orig,k.inputs[1]);nt.links.new(k.outputs[0],s)
    else:s.default_value=(*[q*amount for q in s.default_value[:3]],1)
    b.inputs['Sheen Weight'].default_value=.098
    b.inputs['Sheen Roughness'].default_value=.493
for material_name,gain in [('EVA / oiled oxhide',3.08),('EVA / ballistic backing',4.45),('EVA / chafed welts',2.53),('EVA / thumb grip',3.66),('EVA / flax',2.04)]:
    recondition(ma[material_name],gain)


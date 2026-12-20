# A single muscle cage drives the jaw, neighbouring plates, strands and droplets together.
group('18 • Suture / deglutition')
l=D.lattices.new('Suture / mandibular cage')
l.points_u=11;l.points_v=9;l.points_w=17
l.interpolation_type_u='KEY_BSPLINE';l.interpolation_type_v='KEY_BSPLINE';l.interpolation_type_w='KEY_BSPLINE'
cage=obj('Suture / gape and pressure',l,face,(0,.175,0))
size=np.ptp(np.asarray([p.co_deform for p in l.points]),axis=0)
cage.scale=V((.86,.752,.849))/1.
cage.scale=V(np.asarray(cage.scale)/size)
cage.hide_render=True;cage.display_type='WIRE'
for o in face.children_recursive:
    if o is cage or o.type not in ('MESH','CURVE'):continue
    mod=o.modifiers.new('Gape and pressure','LATTICE');mod.object=cage
cage.shape_key_add(name='Open / rest')
scl=np.array(cage.scale)
def reflex(tag,keys,rule):
    k=cage.shape_key_add(name=tag,from_mix=False);k.slider_min=-1;k.slider_max=1.2
    for p in k.data:
        xyz=np.array(p.co)*scl+np.array(cage.location)
        p.co=V(np.array(p.co)+np.array(rule(*xyz))/scl)
    for t,v in keys:key(k,'value',t,v)
def jaw(x,y,z):
    # Hold the hard palate in place. Close against an eccentric pivot under the ear, then release.
    g=(1.-smooth((z+.175)/.18))*(1.-.8*smooth((y-.021)/.38))
    return (-x*.062*g,.178*(z+.01)*g+.01*g,(.075-.159*y)*g)
def throat_pulse(x,y,z):
    q=exp(-((z+.05)/.184)**4)*exp(-((y-.013)/.188)**2)
    return (x*.143*q,-.016*q,(z+.022)*.054*q)
def snarl(x,y,z):
    v=exp(-((z-.09)/.118)**2)*exp(-((y-.002)/.24)**2)
    return (.0042*v*sin(x*14),-.011*v*(.58+.41*sin(x*25)),.014*v*(.73-.26*sin(x*18)))
reflex('Mandible / breath',[(195,.325),(211,.323),(213,.264),(216,.096),(218,-.324),(220,-.518),(222,-.462),(225,-.29),(228,.054),(230,.073),(233,-.117),(235,-.228)],jaw)
reflex('Gill / pressure',[(195,.0),(211,.0),(213,.061),(217,.512),(219,.94),(222,.51),(225,.68),(228,.343),(230,.134),(234,.72)],throat_pulse)
reflex('Labrum / snarl',[(195,.0),(211,.01),(214,.285),(216,.9),(219,.77),(221,1.01),(225,.65),(229,.23),(233,1.1)],snarl)

# The vault and the last row of palatal cusps hold the light. Recess the inner tissue.
def absorb(m,sc):
    nt=m.node_tree
    original=nt.nodes['Material Output'].inputs['Surface']
    feed0=original.links[0].from_socket
    mix=nt.nodes.new('ShaderNodeMixShader');mix.location=(593,24);mix.inputs[0].default_value=sc
    nt.links.new(feed0,mix.inputs[2]);nt.links.new(mix.outputs[0],original)
    nt.nodes['Material Output'].location=(825,47)
absorb(ma['SUTURE / palatine'],.207)
absorb(ma['Hypopharynx / wet recess'],.297)
absorb(ma['Hypopharynx / venous bridge'],.342)
absorb(ma['Hypopharynx / nacre'],.618)

# Keep the bounding carapace clear of the inner throat for the entire recoil.
db['Cranium'].location.y+=.154
db['Cranium'].data.materials[0]=metal('D / behind the larynx',(.0008,.00042,.00031),.053,.866,.0)

# Blend the outermost UV margin into the black shell. The lens can now roll outside the
# frontal projection without the terminal texel streaking past the silhouette.
def fade_plate(m):
    nt=m.node_tree;link=nt.links.new
    def nd(t,x,y):
        o=nt.nodes.new('ShaderNode'+t);o.location=(x,y);return o
    b=nt.nodes['Principled BSDF']
    uv=nd('TexCoord',-1520,950)
    split=nd('SeparateXYZ',-1270,950);link(uv.outputs['UV'],split.inputs[0])
    s=split.outputs[0]
    inv=nd('Math',-1070,910);inv.operation='SUBTRACT';inv.inputs[0].default_value=1.;link(s,inv.inputs[1])
    small=nd('Math',-861,950);small.operation='MINIMUM'
    link(s,small.inputs[0]);link(inv.outputs[0],small.inputs[1])
    mask=nd('MapRange',-655,950);mask.interpolation_type='SMOOTHERSTEP';mask.clamp=True
    mask.inputs[1].default_value=.0002;mask.inputs[2].default_value=.023
    link(small.outputs[0],mask.inputs[0])
    plug=b.inputs['Base Color'];col0=plug.links[0].from_socket
    blend=nd('MixRGB',-239,947);blend.inputs[1].default_value=(.0012,.00151,.0021,1.)
    link(mask.outputs[0],blend.inputs[0]);link(col0,blend.inputs[2]);link(blend.outputs[0],plug)
    # Discontinue the old embossed border in out-of-bounds UVs
    for b0 in list(nt.nodes):
        if b0.type=='BUMP':
            for a in b0.inputs['Height'].links:
                if a.from_node.type=='TEX_IMAGE':link(blend.outputs[0],b0.inputs['Height'])
for name in ('SUTURE / black nacre','SUTURE / operculum','SUTURE / sensory pits','SUTURE / lip'):
    m=ma.get(name)
    if m:fade_plate(m)


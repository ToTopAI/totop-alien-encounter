# One photometric profile, attached to the emitter. Soft penumbra, stray spill and reflector cutoff.
bulb.use_nodes=True
nt=bulb.node_tree
def ln(t,x,y):
    o=nt.nodes.new('ShaderNode'+t);o.location=(x,y);return o
def wire(a,b):nt.links.new(a,b)
out=next(x for x in nt.nodes if x.type=='OUTPUT_LIGHT')
em=next((x for x in nt.nodes if x.type=='EMISSION'),None)
if not em:em=ln('Emission',0,0)
em.inputs['Strength'].default_value=1
wire(em.outputs[0],out.inputs['Surface'])
g=ln('NewGeometry',-1230,20)
d=ln('VectorMath',-1020,20);d.operation='DOT_PRODUCT';wire(g.outputs['Incoming'],d.inputs[0])
ab=ln('Math',-830,20);ab.operation='ABSOLUTE';wire(d.outputs[1],ab.inputs[0])
ang=ln('Math',-656,20);ang.operation='SUBTRACT';ang.inputs[0].default_value=1.;wire(ab.outputs[0],ang.inputs[1])
zoom=ln('Math',-481,20);zoom.operation='MULTIPLY';wire(ang.outputs[0],zoom.inputs[0])
colr=ln('ValToRGB',-295,20);colr.label='Reflector / hot centre and outer spill'
wire(zoom.outputs[0],colr.inputs[0])
e=colr.color_ramp.elements;e.remove(e[1])
e[0].color=(1.76,1.89,2.06,1)
for d0,l,c in [(.04,1.72,(.885,.962,1.04)),(.084,1.14,(.835,.9,1.)),(.125,.775,(.815,.926,1.)),(.149,.82,(.8,.923,1.)),(.182,.626,(.85,.938,1.)),(.286,.569,(.816,.918,1.)),(.61,.49,(.768,.895,1.)),(.75,.54,(.666,.816,1.)),(.89,.21,(.72,.88,1.)),(.985,.031,(.72,.817,1.))]:
    e.new(d0).color=(*[v*l for v in c],1.)
colr.color_ramp.interpolation='EASE'
wire(colr.outputs[0],em.inputs[0])
bulb.color=(1.,1.,1.)
bulb.spot_blend=.685
for f,(_,_,_,axis,_) in tracks.items():
    key(d.inputs[1],'default_value',f,axis)
    key(zoom.inputs[1],'default_value',f,4.79-3.72*ramp(f,192,206))


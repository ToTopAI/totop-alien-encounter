"""Sink the posterior cusp roots into the recess and taper the wet highlights."""
from pathlib import Path
import bpy,random
from mathutils import Vector as V
import math
D=bpy.data
def refine_recess():
    rnd=random.Random(1637);R=rnd.uniform
    gum=D.materials['Hypopharynx / wet recess'].node_tree.nodes['Principled BSDF']
    gum.inputs['Emission Strength'].default_value=.021
    gum.inputs['Base Color'].default_value=(.008,.0021,.0019,1)
    gum.inputs['Specular IOR Level'].default_value=.193;gum.inputs['Coat Weight'].default_value=.084
    enamel=D.materials['Hypopharynx / nacre']
    nt=enamel.node_tree;bs=nt.nodes['Principled BSDF']
    bs.inputs['Emission Strength'].default_value=.026
    bs.inputs['Metallic'].default_value=.041
    bs.inputs['Specular IOR Level'].default_value=.242
    bs.inputs['Coat Weight'].default_value=.137
    bs.inputs['Roughness'].default_value=.304
    att=nt.nodes.new('ShaderNodeAttribute');att.attribute_name='Oxide';att.location=(-850,146)
    g=nt.nodes.new('ShaderNodeValToRGB');g.location=(-583,136)
    g.color_ramp.elements[0].position=.086
    g.color_ramp.elements[0].color=(.0022,.0006,.00053,1)
    e=g.color_ramp.elements.new(.474);e.color=(.0095,.0043,.0031,1)
    g.color_ramp.elements[-1].color=(.081,.047,.034,1)
    nt.links.new(att.outputs['Fac'],g.inputs[0]);nt.links.new(g.outputs[0],bs.inputs['Base Color'])
    nt.links.new(g.outputs[0],bs.inputs['Emission Color'])
    tc=nt.nodes.new('ShaderNodeTexCoord');tc.location=(-1100,-333)
    v=nt.nodes.new('ShaderNodeTexNoise');v.location=(-860,-307)
    v.inputs['Scale'].default_value=721.;v.inputs['Detail'].default_value=3.53
    b=nt.nodes.new('ShaderNodeBump');b.location=(-399,-300)
    b.inputs['Strength'].default_value=.415;b.inputs['Distance'].default_value=.000335
    nt.links.new(tc.outputs['Object'],v.inputs['Vector']);nt.links.new(v.outputs[0],b.inputs['Height']);nt.links.new(b.outputs['Normal'],bs.inputs['Normal'])
    for o in D.objects:
        if o.name.startswith('Palate / bridge'):
            o.hide_viewport=True;o.hide_render=True
        if o.name.startswith('Palatine / groove'):
            o.location.y+=.006
            o.data.bevel_depth=.61
        if not o.name.startswith('Palatine / secondary cusp'):continue
        me=o.data
        attr=me.attributes.new('Oxide','FLOAT','POINT')
        vv=me.vertices;N=10
        centres=[sum((vv[k*N+i].co for i in range(N)),V())/N for k in range(7)]
        xdir=V((1.,0.,0.))
        spread=R(.76,1.03)
        tilt=R(-.0038,.0038);glisten=R(.57,.984)
        length=R(.86,1.16)
        for k in range(7):
            t=[0.,.12,.237,.439,.747,.969,1.][k]
            rise=[.0075,.006,.0022,-.0027,-.005,-.0052,-.005][k]
            ctr=centres[2]+(centres[k]-centres[2])*length+V((tilt*t*t,rise,.0004*math.sin(4*t)))
            for i in range(N):
                vx=vv[k*N+i];fac=1.+.15*math.cos(i*2.6+t*.35)
                vx.co=ctr+spread*(vx.co-centres[k])*fac
                attr.data[k*N+i].value=t*glisten*R(.96,1.04)
        me.update()
    D.scenes[0]['posterior_material']='v2'
refine_recess()
if __name__=='__main__':
    root=Path(__file__).resolve().parents[2]
    bpy.context.preferences.filepaths.temporary_directory=str(root/'work'/'temp')
    bpy.context.preferences.filepaths.save_version=0
    bpy.context.scene.frame_set(106)
    if Path(D.filepath).stem!='FETCH_master01':raise RuntimeError('Source scene mismatch')
    bpy.ops.wm.save_as_mainfile(filepath=str(root/'project'/'FETCH_Film.blend'),compress=True)


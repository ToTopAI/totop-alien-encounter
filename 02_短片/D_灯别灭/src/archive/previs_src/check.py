from pathlib import Path
import bpy as b
D=b.data
for o in D.objects:
    if o.name.startswith("07 Cargo"):
        print('BOX',o.name,o.type,str(o.instance_collection),str(o.data),[round(v,2) for v in o.location],len(o.children))
    if o.parent and o.parent.name.startswith('SUTURE / macro') and o.type=='MESH' and not '.' in o.name:
        g=o.data.shape_keys
        print('SHAPE',o.name,len(o.data.vertices),o.location[:], [k.name for k in g.key_blocks] if g else '')
    if o.type=='FONT' and o.data.body in ('HOLD','07'):print('STENCIL',o.name,o.data.body)
for c in D.collections:
    if 'Cargo' in c.name:print('PACK',c.name,len(c.objects),[x.name for x in c.objects][:3])

"""Audit actual saved scene data. No writes to the project or the preview cache."""
from pathlib import Path
import bpy as b, numpy as np, json
root=Path(__file__).resolve().parents[2]
folder=root/'review'/'v03';folder.mkdir(parents=True,exist_ok=True)
db=b.data;scene=b.context.scene;obs=db.objects
data={'project':Path(db.filepath).name,'objects':len(obs),'fps':scene.render.fps,
      'resolution':[scene.render.resolution_x,scene.render.resolution_y],
      'samples':scene.cycles.samples,'packed':{},'frames':{},'legs':{},'problems':[]}
for image in db.images:
    if image.source=='FILE' and image.users:
        data['packed'][image.name]=dict(file=Path(image.filepath).name,packed=bool(image.packed_file))
        if not image.packed_file:data['problems'].append('Unpacked image: '+image.name)
data['macro_hooks']=len([x for x in obs if x.name.startswith('Hook | primary')])
data['sabres']=len([x for x in obs if x.name.startswith('Sickle |')])
data['drawing_teeth']=len([x for x in obs if x.name.startswith('Enamel / hooked short cusp')])
data['glove']={j:len(obs['EVA / '+j].data.shape_keys.key_blocks) for j in ['index','middle','ring','little','opposed thumb']}
data['meshes_by_rig']={}
for name in ('PILOT / left hand','SUTURE / macro station','EIDOLON / motion'):
    ch=obs[name].children_recursive
    data['meshes_by_rig'][name]=dict(meshes=sum(1 for k in ch if k.type=='MESH'),curves=sum(1 for k in ch if k.type=='CURVE'),vertices=sum(len(k.data.vertices) for k in ch if k.type=='MESH'))
if data['sabres'] or data['macro_hooks']<42 or data['drawing_teeth']<20:data['problems'].append('Dental geometry')
names=['near • hand','far • hand','near • foot','far • foot']
pairs=[[obs['E / '+nm+' / '+j] for j in ('humerus','radius','tarsus')] for nm in names]
pts={}
# The feet do not deform with time. Cache the subdivided, local talon points.
scene.frame_set(106)
dg=b.context.evaluated_depsgraph_get()
for i,triplet in enumerate(pairs):
    foot=triplet[-1];pts[i]=[]
    for talon in foot.children:
        if not talon.name.startswith(('Talon','Spur')):continue
        child=talon.evaluated_get(dg)
        T=np.array(child.matrix_basis)
        x=np.empty(len(child.data.vertices)*3,dtype=np.float32)
        child.data.vertices.foreach_get('co',x)
        pts[i].append(x.reshape(-1,3)@T[:3,:3].T+T[:3,3])
for f in range(93,127):
    scene.frame_set(f)
    d={}
    for i,(a,bone,c) in enumerate(pairs):
        M=np.array(c.matrix_world);p,q,r=[np.array(k.matrix_world.translation) for k in [a,bone,c]]
        tips=[np.min(x@M[2,:3]+M[2,3]) for x in pts[i]]
        d[names[i]]=dict(lengths=[float(np.linalg.norm(p-q)),float(np.linalg.norm(r-q))],seat=[round(float(k),6) for k in p],knee=[round(float(k),6) for k in q],ankle=[round(float(k),6) for k in r],tips_z_mm=[round(float(k)*1000.,3) for k in tips])
    data['frames'][f]=d
for i,nm in enumerate(names):
    ps=[v[nm] for v in data['frames'].values()]
    lengths=np.array([d['lengths'] for d in ps])
    drift=np.ptp(lengths,axis=0).max()*1e3
    minz=min(min(d['tips_z_mm']) for d in ps)
    steps=np.diff(np.array([d['knee'] for d in ps]),axis=0)
    drop=float(np.max(abs(steps[:,2])))
    pinned=[idx for idx,d in data['frames'].items() if max(abs(h) for h in d[nm]['tips_z_mm'])<2.05]
    data['legs'][nm]=dict(bone_lengths_m=lengths.mean(axis=0).round(6).tolist(),drift_mm=round(float(drift),5),all_contacts_frames=pinned,lowest_z_mm=minz,peak_vertical_change_m=round(drop,4))
    if drift>.1 or minz<-3. or not pinned:data['problems'].append('Reach or footing: '+nm)
print('AUDIT',json.dumps({k:v for k,v in data.items() if k!='frames'},ensure_ascii=False))
(folder/'rig_audit.json').write_text(json.dumps(data,indent=2,ensure_ascii=False),encoding='utf8')
if data['problems']:raise ValueError(data['problems'])


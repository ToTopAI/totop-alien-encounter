"""Evaluate the approved saved take against the same contact tests as the draft."""
from pathlib import Path
import bpy,json
root=Path(__file__).resolve().parents[2]
out=root/'review'/'master01'
out.mkdir(parents=True,exist_ok=True)
assert Path(bpy.data.filepath).name in ('FETCH_Film.blend','FETCH_Release.blend')
for name in ['audit.py','glove_check.py','release_check.py']:
    src=root/'src'/'v03'/name
    text=src.read_text(encoding='utf-8-sig').replace("'review'/'v03'","'review'/'master01'").replace("'review'/'puck_clearance03.json'","'review'/'master01'/'grip.json'")
    exec(compile(text,str(src),'exec'),{'__file__':str(src),'__name__':'__main__'})
rig=json.loads((out/'rig_audit.json').read_text(encoding='utf8'))
release=json.loads((out/'release.json').read_text())
grip=json.loads((out/'grip.json').read_text())
data=dict(legs_on_metal_106=sum(106 in leg['all_contacts_frames'] for leg in rig['legs'].values()),
    upper_lower_teeth=rig['macro_hooks'],long_teeth=rig['sabres'],full_body_teeth=rig['drawing_teeth'],
    internal_cusps=sum(o.name.startswith("Palatine / secondary cusp") for o in bpy.data.objects),
    bridge_hidden=all(o.hide_render for o in bpy.data.objects if o.name.startswith('Palate / bridge')),
    spray_events=sum(o.name.startswith("Contact fan /") for o in bpy.data.objects),
    frame80_grip_mm=grip['80'],
    min_release_gap_mm=min(min(gap['finger_gaps_mm']) for k,gap in release.items() if float(k)>=89),
    frame90_gap_mm=min(release['90.0']['finger_gaps_mm']))
print('MECHANICS',json.dumps(data),flush=True)
(out/'mechanics.json').write_text(json.dumps(data,indent=2))
assert data['legs_on_metal_106']==4 and data['bridge_hidden'] and data['min_release_gap_mm']>0 and data['long_teeth']==0


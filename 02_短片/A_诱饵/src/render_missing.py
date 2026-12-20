"""Recover missing frames only from the packed 540 x 960 preview scenes."""
from pathlib import Path
import bpy, sys
root=Path(__file__).resolve().parent.parent
packs={'FETCH_v01':'anim01','FETCH_v02':'anim02','FETCH_v02B':'anim02B'}
cache=root/'work'/'preview'/packs[Path(bpy.data.filepath).stem]
cache.mkdir(parents=True,exist_ok=True)
s=bpy.context.scene
assert (s.render.resolution_x,s.render.resolution_y,s.render.resolution_percentage,s.cycles.samples)==(540,960,100,6)
assert s.render.image_settings.file_format=='PNG'
bpy.context.preferences.filepaths.temporary_directory=str(root/'work'/'temp')
settings=bpy.context.preferences.addons['cycles'].preferences
settings.compute_device_type='OPTIX'
settings.refresh_devices()
for device in settings.devices:device.use=device.type=='OPTIX'
assert any(d.use for d in settings.devices)
for f in map(int,sys.argv[sys.argv.index('--')+1].split(',')):
    if not 1<=f<=234:raise ValueError(f)
    target=cache/f'{f:04d}.png'
    if target.is_file():continue
    s.frame_set(f)
    s.render.filepath=str(target)
    bpy.ops.render.render(write_still=True)
    print('Recovered',target,flush=True)

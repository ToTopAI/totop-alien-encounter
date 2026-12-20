"""Resumable, disk-based Cycles negative. Run inside Blender 5.2 on a packed scene."""
from pathlib import Path
import os,sys,argparse,json,time,math,bpy,struct
from mathutils import Vector,Quaternion
root=Path(__file__).resolve().parents[2]
os.chdir(root)
p=argparse.ArgumentParser()
p.add_argument('--take',default='quality')
p.add_argument('--frames',default='106,80,220')
p.add_argument('--width',type=int,default=1080)
p.add_argument('--samples',type=int,default=48)
p.add_argument('--minimum',type=int,default=12)
p.add_argument('--threshold',type=float,default=.029)
p.add_argument('--cpu-denoise',action='store_true')
p.add_argument('--save',action='store_true')
p.add_argument('--tune',action='store_true')
p.add_argument('--tiles',type=int,default=0)
p.add_argument('--hero',type=int,default=0)
p.add_argument('--sdr',action='store_true')
p.add_argument('--laptop',action='store_true')
args=p.parse_args(sys.argv[sys.argv.index('--')+1:])
C=bpy.context;D=bpy.data;sc=C.scene;r=sc.render;cy=sc.cycles
assert C.preferences and D.filepath and sc.camera
assert args.take.isidentifier() and args.width%9==0
dst=root/'work'/'render'/args.take
dst.mkdir(parents=True,exist_ok=True)
C.preferences.filepaths.temporary_directory=str(root/'work'/'temp')
C.preferences.filepaths.save_version=0
C.preferences.edit.keyframe_new_interpolation_type='LINEAR'
cp=C.preferences.addons['cycles'].preferences
cp.compute_device_type='OPTIX';cp.refresh_devices()
for dev in cp.devices:dev.use=dev.type=='OPTIX'
print('OPTIX',[(d.name,d.type) for d in cp.devices if d.use],flush=True)
if not any(d.use for d in cp.devices):raise RuntimeError('No OptiX device')
r.engine='CYCLES';cy.device='GPU'
r.resolution_x=args.width;r.resolution_y=16*args.width//9;r.resolution_percentage=100
r.image_settings.file_format='OPEN_EXR';r.image_settings.exr_codec='ZIP';r.image_settings.color_depth='16'
r.image_settings.color_mode='RGB'
r.use_motion_blur=True;r.use_persistent_data=True;r.fps=24;r.fps_base=1.
r.use_file_extension=True
cy.samples=args.samples
cy.use_adaptive_sampling=True;cy.adaptive_min_samples=args.minimum;cy.adaptive_threshold=args.threshold
cy.use_denoising=True;cy.denoiser='OPENIMAGEDENOISE';cy.denoising_input_passes='RGB_ALBEDO_NORMAL'
cy.denoising_prefilter='ACCURATE'
if hasattr(cy,'denoising_quality'):cy.denoising_quality='HIGH'
if hasattr(cy,'denoising_use_gpu'):cy.denoising_use_gpu=not args.cpu_denoise
cy.use_animated_seed=False;cy.seed=7123
cy.max_bounces=6;cy.diffuse_bounces=2;cy.glossy_bounces=3;cy.transparent_max_bounces=8
cy.transmission_bounces=5;cy.volume_bounces=0
cy.sample_clamp_indirect=4.5
if args.tiles:cy.use_auto_tile=True;cy.tile_size=args.tiles
else:cy.use_auto_tile=False
r.filepath='//../work/render/'+args.take+'/'
if args.tune:
    src=Path(__file__).resolve().parent/'polish.py'
    exec(compile(src.read_text(encoding='utf-8-sig'),str(src),'exec'),globals())
if args.save:
    sc.frame_set(106)
    assert Path(D.filepath).stem=='FETCH_v03'
    bpy.ops.wm.save_as_mainfile(filepath=str(root/'project'/'FETCH_master01.blend'),compress=True)
ff=[]
for k in args.frames.split(','):
    if k=='none':continue
    if '-' in k:
        i,j=map(int,k.split('-'));ff+=list(range(i,j+1))
    else:ff.append(int(k))
if ff:assert 1<=min(ff)<=max(ff)<=234
ff=list(dict.fromkeys(ff))
print('SETTINGS',r.resolution_x,r.resolution_y,cy.samples,cy.adaptive_min_samples,cy.adaptive_threshold,cy.denoising_prefilter,cy.denoising_use_gpu,'frames',len(ff),flush=True)
def config(f):
    hero=69<=f<=94 or 97<=f<=118 or 205<=f<=234
    if args.hero and hero:
        cy.samples=args.hero;cy.adaptive_min_samples=max(args.minimum,round(args.minimum*1.5))
        cy.adaptive_threshold=.78*args.threshold
    else:
        cy.samples=args.samples;cy.adaptive_min_samples=args.minimum;cy.adaptive_threshold=args.threshold
def device_rest(f):
    # Respect the host's thermal controls. Leave clocks and fan settings alone.
    import subprocess,shutil
    if shutil.disk_usage(str(dst)).free < 9_000_000_000:raise RuntimeError('Too little space for remaining negative')
    try:
        for n in range(15):
            txt=subprocess.run(['nvidia-smi','--query-gpu=temperature.gpu,memory.used,power.draw','--format=csv,noheader,nounits'],capture_output=True,text=True,timeout=6,creationflags=0x08000000,check=True).stdout.splitlines()[0]
            a0=[v.strip() for v in txt.split(',')]
            t=int(float(a0[0]))
            if n==0:print('GPU prior to',f,txt,flush=True)
            if t<=72:
                if n:print('COOLED',f,t,'after',n*2,'s',flush=True)
                break
            if n>=7 and t<=76:
                print('COOLED',f,t,'after',n*2,'s',flush=True)
                break
            time.sleep(2.)
    except (OSError,ValueError,subprocess.SubprocessError,IndexError):pass
def render_one(f):
    target=dst/f'{f:04d}.exr'
    if target.is_file():
        with target.open('rb') as file:
            assert file.read(4)==b'\x76\x2f\x31\x01'
        return
    if (dst/'PAUSE').exists():raise RuntimeError('Paused at a completed frame')
    if args.laptop:device_rest(f)
    config(f)
    tmp=target.with_name('.working_'+target.name)
    r.filepath=str(tmp)
    sc.frame_set(f)
    t0=time.monotonic()
    print('BEGIN',f,cy.samples,flush=True)
    result=bpy.ops.render.render(write_still=True)
    if 'FINISHED' not in result or not tmp.exists() or tmp.stat().st_size<65536:raise RuntimeError('Render failed '+str(f))
    tmp.replace(target)
    if args.sdr:
        r.image_settings.file_format='PNG';r.image_settings.color_mode='RGB';r.image_settings.color_depth='16'
        r.image_settings.compression=8
        D.images['Render Result'].save_render(filepath=str(target.with_suffix('.png')),scene=sc)
        r.image_settings.file_format='OPEN_EXR';r.image_settings.exr_codec='ZIP';r.image_settings.color_depth='16';r.image_settings.color_mode='RGB'
    record=dict(frame=f,seconds=round(time.monotonic()-t0,2),width=r.resolution_x,height=r.resolution_y,max_samples=cy.samples,min_samples=cy.adaptive_min_samples,noise=round(cy.adaptive_threshold,5),size=target.stat().st_size)
    with (dst/'frames.jsonl').open('a',encoding='utf8') as fn:fn.write(json.dumps(record)+'\n')
    print('FRAME',json.dumps(record),flush=True)
for f in ff:
    if (dst/'PAUSE').exists():
        print('PAUSED before frame',f,flush=True)
        break
    render_one(f)
else:
    print('COMPLETE',args.take,len(ff),flush=True)


"""Let the overhead reflection disappear behind a real approaching head rather than switching off."""
from pathlib import Path
import sys,bpy,os,math
D=bpy.data;sc=bpy.context.scene;r=sc.render;cy=sc.cycles
root=Path(__file__).resolve().parents[2]
os.chdir(root)
assert Path(D.filepath).name=='FETCH_Film.blend'
head=D.objects['SUTURE / macro station']
C=bpy.context
C.preferences.filepaths.temporary_directory=str(root/'work'/'temp')
C.preferences.filepaths.save_version=0
C.preferences.edit.keyframe_new_interpolation_type='LINEAR'
opts=sys.argv[sys.argv.index('--')+1:]
tag=opts[0]
sc.frame_set(190)
match=head.location.copy()
sc.frame_set(183)
park=head.location.copy()
# The exposure of frames 183 and 191 is outside the replacement move.
poses=[(183.22,*park),(183.68,1.59,.861,2.25),(184,.843,.487,1.298),(185,.592,.347,1.197),(186,.524,.321,1.173),(187,.457,.294,1.158),(188,.386,.267,1.148),(189,.278,.231,1.136),(189.66,.186,.208,1.131),(190,*match)]
for f,x,y,z in poses:
    head.location=(x,y,z)
    head.keyframe_insert(data_path='location',frame=f)
sc.frame_set(190)
assert (head.location-match).length<.00001
sc.frame_set(106)
if 'save' in opts:
    sc.frame_start=1
    sc.frame_end=234
    r.filepath='//../work/render/manual/'
    sc['Film timeline']='FETCH | 24 fps | Cycles 1-234 | editorial black 235-240 | see finish_film.ps1'
    sc['Shot']='The overhead reflection is physically occluded by the advancing creature on 184-190.'
    bpy.ops.wm.save_as_mainfile(filepath=str(root/'project'/'FETCH_Release.blend'),compress=True)
else:
    folder=root/'work'/'render'/tag
    folder.mkdir(exist_ok=True)
    r.engine='CYCLES'
    cy.device='CPU'
    r.threads_mode='FIXED';r.threads=5
    r.resolution_percentage=100;r.resolution_x=225;r.resolution_y=400
    r.image_settings.file_format='PNG';r.image_settings.color_mode='RGB';r.image_settings.color_depth='8'
    r.use_persistent_data=True;r.use_motion_blur=False
    cy.samples=4;cy.use_adaptive_sampling=False;cy.use_denoising=True;cy.denoising_use_gpu=False
    cy.denoising_prefilter='FAST';cy.max_bounces=3
    for f in range(183,192):
        sc.frame_set(f)
        r.filepath=str(folder/f'{f:04d}.png')
        bpy.ops.render.render(write_still=True)


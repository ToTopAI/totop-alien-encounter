cp=C.preferences.addons['cycles'].preferences
cp.compute_device_type='OPTIX';cp.refresh_devices()
for dev in cp.devices:dev.use=dev.type=='OPTIX'
assert any(d.use for d in cp.devices)
cy.device='GPU'
r.resolution_x=args.width;r.resolution_y=16*args.width//9
r.image_settings.file_format='PNG';r.image_settings.color_depth='8';r.image_settings.color_mode='RGB'
r.use_motion_blur=args.blur;r.use_persistent_data=True
cy.samples=args.samples;cy.use_adaptive_sampling=False
cy.use_denoising=True;cy.denoiser='OPENIMAGEDENOISE' if args.oidn else 'OPTIX';cy.denoising_input_passes='RGB_ALBEDO_NORMAL'
cy.denoising_use_gpu=True
cy.use_auto_tile=False
cy.max_bounces=5;cy.diffuse_bounces=2;cy.glossy_bounces=3;cy.transmission_bounces=4;cy.volume_bounces=1
dst=ROOT/'work'/'preview'/args.tag;dst.mkdir(parents=True,exist_ok=True)
print('View',sc.view_settings.view_transform,sc.view_settings.look,sc.view_settings.exposure,sc.view_settings.gamma,r.motion_blur_shutter)
for f in [int(i) for i in args.frames.split(',')]:
    sc.frame_set(f);r.filepath=str(dst/f'{f:04}.png')
    if args.dark:
        for o in sc.objects:
            if o.type=='LIGHT':o.data.animation_data_clear();o.data.energy=0.
    print('F',f,nxyz(cam.location),nxyz(sun.location),sun.data.energy,flush=True)
    B.ops.render.render(write_still=True)


"""MCP job for Blender on a local machine. No file is modified in place."""
import bpy
from pathlib import Path
import json
import sys
import time


def configure(scene, requested, info):
    prefs = bpy.context.preferences.addons['cycles'].preferences
    if requested!='CPU':
        try:
            prefs.compute_device_type = requested
        except (TypeError,ValueError):
            info['issue'] = f'{requested} backend is unavailable in this Blender build.'
    prefs.refresh_devices()
    devices = list(prefs.devices)
    info.update(available=[dict(type=d.type,name=d.name) for d in devices])
    if requested=='CPU':
        scene.cycles.device='CPU'
        info['chosen']='CPU'
        return
    matches = [d for d in devices if d.type==requested]
    if not matches:
        info['issue']=f'No {requested} device. Check Blender version and GPU driver.'
        return
    if info.get('issue'):
        return
    for d in devices:
        d.use = d.type==requested
    scene.cycles.device='GPU'
    info.update(chosen=requested,active_cards=[d.name for d in devices if d.use])


def is_overcast(view):
    return view.startswith(('fudi_spring','fudi_rims','fudi_stone','fudi_west'))


def regime(year,view):
    if is_overcast(view):
        return 'spring'
    if year=='2017' and (view in ('clock_west','traffic_west') or view.startswith('west_')):
        return 'E17'
    return 'district'


def main(args):
    source,out,device,view,width,spp,tile,quality=args
    if ',' not in view:
        return render(args)
    # Reuse the same loaded geometry only inside a fixed lighting regime.
    # A single shot or device probe still uses the cold-load pathway.
    views=view.split(',')
    year=Path(source).stem.rsplit('-',1)[-1]
    if (not int(width) or len(set(views))!=len(views) or year not in ('2017','2025')
            or any(not v or not v.replace('_','').isalnum() for v in views)):
        raise ValueError('Use distinct named cameras and a numbered master for a batch')
    if len({regime(year,v) for v in views})!=1:
        raise ValueError('Keep each batch within one lighting regime')
    for i,name in enumerate(views):
        folder=Path(out)/(year+'-'+name)
        render((source,folder,device,name,width,spp,tile,quality),batch=True,reuse=bool(i))
        status=json.loads((folder/'blender.json').read_text(encoding='utf-8'))
        if status.get('issue') or not status.get('file'):
            raise RuntimeError(status.get('issue','Render did not complete'))


def render(args,batch=False,reuse=False):
    source,out,device,view,width,spp,tile,quality = args
    folder=Path(out)
    folder.mkdir(exist_ok=True,parents=True)
    path=Path(source).resolve()
    if not reuse:
        bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False)
    elif Path(bpy.data.filepath).resolve()!=path:
        raise RuntimeError('Batch scene changed between views')
    s=bpy.context.scene
    s.render.engine='CYCLES'
    info=dict(blender=bpy.app.version_string,model=path.name,requested=device,
              scene=s.name,cameras=sorted(o.name for o in s.objects if o.type=='CAMERA'),
              missing_assets=[],libraries=len(bpy.data.libraries),batch=batch,reused_scene=reuse)
    def persist():
        (folder/'blender.json').write_text(json.dumps(info,ensure_ascii=False,indent=1)+'\n',
                                          encoding='utf-8')
    for lib in bpy.data.libraries:
        if not Path(bpy.path.abspath(lib.filepath,library=lib.parent)).is_file():
            info['missing_assets'].append(lib.name)
    for im in bpy.data.images:
        if (im.source=='FILE' and not im.packed_file and
                not Path(bpy.path.abspath(im.filepath,library=im.library)).is_file()):
            info['missing_assets'].append(im.name)
    info['missing_assets'].extend(obj.name for obj in bpy.data.objects if obj.is_missing)
    configure(s,device,info)
    info['cycles_device']=s.cycles.device
    if info['missing_assets']:
        info['issue']='Missing model assets. Keep model, tiles and people in the same layout.'
    if int(width) and view not in info['cameras']:
        info['issue']=f'Unknown camera {view}. See cameras in blender.json.'
    persist()
    print('Device',info.get('chosen'),'Blender',info['blender'],'Cameras',len(info['cameras']))
    if 'issue' in info:
        print('Device/model issue',info['issue'])
        return
    if int(width)==0:
        return
    s.camera=s.objects[view]
    s.render.resolution_percentage=100
    s.render.resolution_x=int(width)
    s.render.resolution_y=round(int(width)/s.camera.get('width_height_ratio',1.5))
    # Keep the file resident for consecutive shots but free per-camera
    # Cycles data. Competing WDDM allocations can otherwise stall a batch.
    s.render.use_persistent_data=False
    s.cycles.samples=int(spp)
    s.cycles.use_adaptive_sampling=True
    s.cycles.adaptive_threshold=.011 if int(spp)>=128 else .024
    if hasattr(s.cycles,'use_auto_tile'):
        s.cycles.use_auto_tile=True
        s.cycles.tile_size=int(tile)
    s.cycles.use_denoising = quality!='raw'
    if s.cycles.use_denoising:
        # Use the CPU for Open Image Denoise, leaving device memory for Cycles.
        s.cycles.denoiser='OPENIMAGEDENOISE'
        if hasattr(s.cycles,'denoising_use_gpu'):
            s.cycles.denoising_use_gpu=False
        if hasattr(s.cycles,'denoising_input_passes'):
            s.cycles.denoising_input_passes='RGB_ALBEDO_NORMAL'
    info['lighting']=regime(str(s.get('targetMonth',''))[:4],view)
    if not reuse and info['lighting']=='spring':
        from look import overcast
        overcast(s)
    if not reuse and info['lighting']=='E17':
        from west_light import winter_sky
        info['sun']=winter_sky(s)
    s.render.image_settings.file_format='PNG'
    s.render.image_settings.color_mode='RGB'
    s.render.image_settings.color_depth='16'
    target=folder/(view+'.png')
    s.render.filepath=str(target.resolve())
    info.update(camera=view,width=s.render.resolution_x,height=s.render.resolution_y,
                denoise=quality!='raw',samples=int(spp),tile=int(tile),
                exposure=s.view_settings.exposure,transform=s.view_settings.view_transform)
    persist()
    started=time.monotonic()
    try:
        result=bpy.ops.render.render(write_still=True)
        if 'FINISHED' not in result:
            raise RuntimeError(f'Render failed for {view} with status {result}')
    except Exception as exc:
        info['issue']=str(exc)
        persist()
        raise
    info.update(render_seconds=round(time.monotonic()-started,2),file=target.name,
                size_bytes=target.stat().st_size)
    persist()
    print(info['width'],info['height'],info['samples'],info['render_seconds'])


if __name__=='__main__':
    main(sys.argv[sys.argv.index('--')+1:])

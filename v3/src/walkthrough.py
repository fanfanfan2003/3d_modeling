"""Render a continuous physical route and export auxiliary passes for review.

This script is sent to Blender by MCP. The full scene may be linked from
multiple tiles. Only the inspection camera and render settings are transient.
"""
import bpy
from contextlib import contextmanager
import numpy as np
import sys
import time
import json
from mathutils import Vector, Quaternion
from pathlib import Path
from look import camera, overcast


def sample_route(keys, count):
    # Interpolate the measured polyline by distance, without overshooting treads.
    if count < 2 or len(keys)<2:
        raise ValueError('A route needs at least two cameras and two samples')
    p, q, lens = [], [], []
    for eye, target, mm, *rest in keys:
        p.append(Vector(eye))
        q.append((Vector(target)-p[-1]).to_track_quat('-Z','Y'))
        lens.append(mm)
    distances = np.r_[0., np.cumsum([(a-b).length for a,b in zip(p,p[1:])])]
    if np.min(np.diff(distances))<1e-6:
        raise ValueError('Repeated key position')
    for distance in np.linspace(0., distances[-1], count):
        i = min(len(p)-2,np.searchsorted(distances,distance,side='right')-1)
        amount = float((distance-distances[i])/(distances[i+1]-distances[i]))
        yield (float(distance),p[i].lerp(p[i+1],amount),q[i].slerp(q[i+1],amount),
               (1.-amount)*lens[i]+amount*lens[i+1])


def passes(s):
    layer = s.view_layers[0]
    layer.cycles.denoising_store_passes = True
    layer.use_pass_z = True
    layer.use_pass_normal = True
    layer.use_pass_diffuse_direct = True
    layer.use_pass_diffuse_color = True
    s.render.use_persistent_data = True
    s.cycles.use_animated_seed = False
    s.cycles.seed = 576
    s.cycles.use_denoising = False
    s.render.resolution_percentage = 100


def shoot(s, out, key):
    out.mkdir(parents=True,exist_ok=True)
    s.render.filepath = str((out/(key+'.exr')).resolve())
    ims = s.render.image_settings
    if hasattr(ims,'media_type'):
        ims.media_type = 'MULTI_LAYER_IMAGE'
    ims.file_format = 'OPEN_EXR_MULTILAYER'
    ims.color_depth = '32'
    ims.exr_codec = 'ZIP'
    bpy.ops.render.render(write_still=True)
    if hasattr(ims,'media_type'):
        ims.media_type = 'IMAGE'
    ims.file_format = 'PNG'
    ims.color_depth = '8'
    ims.color_mode = 'RGB'
    bpy.data.images['Render Result'].save_render(filepath=str((out/(key+'.png')).resolve()),scene=s)


def run(s, out, name, keys, count):
    cam = camera(s.collection,'校验视角 · '+name,*keys[0][:3],16/9)
    cam.rotation_mode = 'QUATERNION'
    s.camera = cam
    frames = []
    for i, (walk, p, q, lens) in enumerate(sample_route(keys,count)):
        key = f'{i:04}'
        cam.location, cam.rotation_quaternion, cam.data.lens = p,q,lens
        bpy.context.view_layer.update()
        frame = dict(key=key,metres=walk,matrix=[list(row) for row in cam.matrix_world],
                     f_px=s.render.resolution_x*cam.data.lens/cam.data.sensor_width,
                     exposure=s.view_settings.exposure,layer=s.view_layers[0].name)
        start = time.monotonic()
        shoot(s,out,key)
        frame['seconds'] = round(time.monotonic()-start,3)
        frames.append(frame)
        (out/'cameras.json').write_text(json.dumps(frames,indent=1))
    bpy.data.objects.remove(cam, do_unlink=True)


def routes(s):
    paths = json.loads(s.get('paths','{}'))
    for coll in bpy.data.collections:
        if 'paths' in coll:
            paths.update(json.loads(coll['paths']))
    return paths


@contextmanager
def weather(s, request):
    lamps = [(o,o.data.energy,o.data.angle,tuple(o.data.color),o.rotation_euler.copy()) for o in s.objects
             if o.type=='LIGHT' and o.data.type=='SUN']
    bg = s.world.node_tree.nodes['Background'].inputs[1]
    world,light,exposure = s.world,bg.default_value,s.view_settings.exposure
    try:
        if request.startswith(('fudi_spring','fudi_rims','fudi_stone','fudi_west')):
            overcast(s)
        if s.get('targetMonth')=='2017-12' and (
                request in ('clock_west','traffic_west') or request.startswith('west_')):
            from west_light import winter_sky
            winter_sky(s)
        yield
    finally:
        s.world = world
        bg.default_value,s.view_settings.exposure = light,exposure
        for obj,power,angle,color,rot in lamps:
            obj.data.energy,obj.data.angle,obj.data.color = power,angle,color
            obj.rotation_euler=rot


def main(argv):
    file, folder, request, count, width, samples, *backend = argv
    path = Path(file)
    bpy.ops.wm.open_mainfile(filepath=str(path.resolve()),load_ui=False)
    s = bpy.context.scene
    paths = routes(s)
    passes(s)
    device = None
    if backend:
        if backend != ['OPTIX']:
            raise ValueError('Expected OPTIX or no extra argument')
        sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'local'))
        from cycles_job import configure
        device = dict(model=path.name,month=s.get('targetMonth'),blender=bpy.app.version_string,
                      width=int(width),samples=int(samples),denoise='OpenImageDenoise CPU')
        configure(s,'OPTIX',device)
        if device.get('issue') or device.get('chosen')!='OPTIX' or s.cycles.device!='GPU':
            raise RuntimeError(device)
        s.cycles.use_denoising = True
        s.cycles.denoiser = 'OPENIMAGEDENOISE'
        if hasattr(s.cycles,'denoising_use_gpu'):
            s.cycles.denoising_use_gpu = False
        s.cycles.denoising_input_passes = 'RGB_ALBEDO_NORMAL'
        s.cycles.adaptive_threshold = .024
        Path(folder).mkdir(exist_ok=True,parents=True)
        (Path(folder)/'device.json').write_text(json.dumps(device,indent=1)+'\n',encoding='utf-8')
        print(device)
    s.render.resolution_x = int(width)
    s.cycles.samples = int(samples)
    print('Available routes',list(paths))
    if int(count)==1:
        for name in request.split(','):
            s.camera = s.objects[name]
            s.render.resolution_y = round(int(width)/s.camera.get('width_height_ratio',1.5))
            with weather(s,name):
                shoot(s,Path(folder),name)
    else:
        s.render.resolution_y = round(int(width)*9/16)
        for name in request.split(','):
            with weather(s,name):
                target = Path(folder)/name
                if device:
                    target.mkdir(exist_ok=True,parents=True)
                    (target/'device.json').write_text(json.dumps(device,indent=1)+'\n',encoding='utf-8')
                run(s,target,name,paths[name],int(count))


if __name__=='__main__':
    main(sys.argv[sys.argv.index('--')+1:])

"""Blender 4.3 CPU workflow. Run from the checkout with -- STAGE ANGLES WIDTH SAMPLES."""
import bpy,os,math,json,sys
from pathlib import Path
import numpy as np
from mathutils import Vector
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
stage,view,W,samples=sys.argv[sys.argv.index('--')+1:]
from epoch import YEAR,MODEL,MONTH,OLD
prefix=MODEL if stage=='3' else f'work/v2/{YEAR}/pass{stage}'
out=Path('work/v2')/YEAR
out.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=os.path.abspath(prefix+'.glb'))
s=bpy.context.scene
s.name='江阴老城 · '+MONTH
s['targetMonth']=MONTH
s['origin']='WGS84 120.266511 E 31.9082347 N'
s.render.engine='CYCLES'
s.cycles.samples=int(samples)
s.cycles.max_bounces=2
s.cycles.diffuse_bounces=1
s.cycles.use_denoising=False
s.cycles.sample_clamp_indirect=3
s.world=bpy.data.worlds.new('江南 · 漫射天光')
s.world.use_nodes=True
s.world.cycles.sampling_method="NONE"
world=s.world.node_tree
bg=world.nodes.get('Background')
bg.inputs[0].default_value=(.69,.8,1,1)
bg.inputs[1].default_value=1.06
s.view_settings.view_transform='AgX'
s.view_settings.look='AgX - Medium High Contrast'
s.view_settings.exposure=.39
s.render.resolution_percentage=100
s.render.resolution_x=int(W)
s.render.image_settings.file_format='PNG'
s.render.image_settings.color_mode='RGB'
bpy.ops.object.light_add(type='SUN',location=(0,0,470))
sun=bpy.context.object
sun.data.energy=3.4
sun.data.angle=.115
sun.data.color=(1,.91,.78)
sun.rotation_euler=Vector((.4,.61,-.99)).to_track_quat('-Z','Y').to_euler()
def sky():
    # Keep diffuse lighting soft. Directional haze and cloud colour for the sky and reflections.
    n=world.nodes;link=world.links.new
    ray=n.new('ShaderNodeLightPath');ray.location=(-850,240)
    tc=n.new('ShaderNodeTexCoord');tc.location=(-1160,-250)
    coord=n.new('ShaderNodeSeparateXYZ');coord.location=(-930,-70)
    link(tc.outputs['Normal'],coord.inputs[0])
    ramp=n.new('ShaderNodeMapRange');ramp.location=(-700,-170)
    ramp.inputs['From Min'].default_value=.025
    ramp.inputs['From Max'].default_value=-.64
    link(coord.outputs[2],ramp.inputs[0])
    mix=n.new('ShaderNodeMixRGB');mix.location=(-460,-190)
    mix.inputs[1].default_value=(1.45,1.62,1.84,1);mix.inputs[2].default_value=(.265,.567,1.06,1)
    link(ramp.outputs[0],mix.inputs[0])
    clouds=n.new('ShaderNodeTexNoise');clouds.location=(-930,-480)
    clouds.inputs['Scale'].default_value=5.
    clouds.inputs['Detail'].default_value=6.
    link(tc.outputs['Normal'],clouds.inputs[0])
    weight=n.new('ShaderNodeMapRange');weight.location=(-650,-490)
    weight.inputs[1].default_value=.491;weight.inputs[2].default_value=.704
    weight.inputs[4].default_value=.85
    link(clouds.outputs['Fac'],weight.inputs[0])
    haze=n.new('ShaderNodeMixRGB');haze.location=(-244,-220)
    link(weight.outputs[0],haze.inputs[0]);link(mix.outputs[0],haze.inputs[1])
    haze.inputs[2].default_value=(1.77,1.78,1.75,1)
    path=n.new('ShaderNodeMath');path.operation='MAXIMUM';path.location=(-450,180)
    link(ray.outputs['Is Camera Ray'],path.inputs[0]);link(ray.outputs['Is Glossy Ray'],path.inputs[1])
    env=n.new('ShaderNodeMixRGB');env.location=(-40,155)
    link(path.outputs[0],env.inputs[0])
    env.inputs[1].default_value=(.74,.828,1,1)
    link(haze.outputs[0],env.inputs[2]);link(env.outputs[0],bg.inputs[0])
    bg.location=(202,173);n.get("World Output").location=(452,177)
if stage=='3':sky()
def shade(mat):
    nodes=mat.node_tree.nodes;link=mat.node_tree.links.new
    bs=next(n for n in nodes if n.type=='BSDF_PRINCIPLED')
    if mat.name.startswith('棚灯'):
        bs.inputs['Emission Strength'].default_value=3
        return
    if mat.name.startswith(('S1 ','反射','拉丝')):return
    water=mat.name.startswith('公园水')
    base=bs.inputs['Base Color']
    color=base.links[0].from_socket
    geo=nodes.new('ShaderNodeNewGeometry');geo.location=(-1140,-540)
    def detail(scale,loc):
        a=nodes.new('ShaderNodeTexNoise');a.location=loc
        a.inputs['Scale'].default_value=scale
        a.inputs['Detail'].default_value=3.5
        link(geo.outputs['Position'],a.inputs['Vector'])
        return a.outputs['Fac']
    if stage=='3':
        dirt=detail(1.46,(-895,-210))
        grain=detail(5.2 if water else 42,(-895,-580))
        tone=nodes.new('ShaderNodeMixRGB');tone.blend_type='MULTIPLY';tone.location=(-381,-165)
        tone.inputs[0].default_value=.36
        link(color,tone.inputs[1]);link(dirt,tone.inputs[2]);link(tone.outputs[0],base)
        bump=nodes.new('ShaderNodeBump');bump.location=(-324,-462)
        bump.inputs['Strength'].default_value=.34;bump.inputs['Distance'].default_value=.043 if water else .013
        link(grain,bump.inputs['Height']);link(bump.outputs[0],bs.inputs['Normal'])
    if not water:bs.inputs['Roughness'].default_value=.66
for mat in bpy.data.materials:
    if mat.use_nodes:shade(mat)
if stage=='3':
    for x,y,orient in ([] if OLD else [(16,-28,-1),(-41,-28,-1),(19,105,1)]):
        for off in (6.62,2.14,-2.4):
            key=bpy.data.lights.new('站口棚内照明',type='AREA')
            key.shape='RECTANGLE';key.size=4.44;key.size_y=3.24
            key.energy=93;key.color=(1,.957,.844)
            lamp=bpy.data.objects.new(key.name,key);s.collection.objects.link(lamp)
            lamp.location=(x,y+off*orient,4.09 if x==16 else 3.394)
    import foliage
    foliage.canopies(json.load(open(prefix+'-plants.json')))
angles=[
('overview',(428,-939,1146),(227,51,5),923,42,1.34),
('plan',(230.5,53.5,1111),(230.5,53.5,0),714,42,1.11),
('park',(216,-251,271),(92,143,3),411,43,1.21),
('fudi',(475,-262,233),(264,-4,5),305,45,1.34),
('west',(-28,-7,1.82),(79,-45,29.8),0,28,4/3),
('tower',(94,229,1.66),(96,246,3.4),0,26,4/3),
('gate',(65,-13,1.8),(58.5,0,3.2),0,22,1.5),
('yimen',(58.93,9.95,2.1),(61.92,29.55,4.09),0,24,1.5),
('hall',(64,45,1.95),(67,64,2.7),0,24,1.5),
('street',(124,-43.3,2.35),(280,-97,5.3),0,32,1.60),
('square',(375,-129,1.74),(420,-140,5.6),0,26,1.52),
('east',(404,-138,1.82),(361,-129,6.76),0,28,1.5),
('station',(15.84,-43.38,1.96),(15.84,-28,2.94),0,27,4/3),
('exit1',(-41,-45.85,1.75),(-41,-28,2.68),0,27,4/3),
('plaza',(-15,-6,13.7),(34,-22,2.2),0,28,1.5),
('retail',(141.5,-55.75,1.88),(156,-36.5,5.85),0,23,1.5),
('exit3',(19,123.85,1.64),(19,105,2.57),0,27,4/3),
('spring',(184,-14,1.85),(191,-14,1.76),0,23.4,1.5),
('well',(189.9,-12.6,2.52),(191,-14,.4),0,18,1.5),
('lane',(354,-109,2.2),(362,-46,4.34),0,26,1.5)]
ratios={}
for label,pos,target,span,lens,ratio in angles:
    cam=bpy.data.objects.new(label,bpy.data.cameras.new(label))
    s.collection.objects.link(cam);cam.location=pos
    cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.clip_end=3400;cam.data.lens=lens
    if span:
        cam.data.type='ORTHO';cam.data.ortho_scale=span
    cam['width_height_ratio']=ratio
    ratios[label]=ratio
s.camera=bpy.data.objects['overview']
s.render.filepath='//render/'
s.render.use_file_extension=True
s.render.resolution_y=round(int(W)/ratios['overview'])
for ar in bpy.context.screen.areas:
    if ar.type=='VIEW_3D':
        p=ar.spaces.active;p.clip_end=4100;p.region_3d.view_distance=665
        p.region_3d.view_location=(227,48,5);p.region_3d.view_perspective='CAMERA'
        p.shading.color_type='VERTEX';p.shading.show_cavity=True;p.shading.cavity_type='WORLD';p.overlay.show_overlays=False
if view=='save':
    bpy.ops.object.select_all(action='DESELECT')
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(prefix+'.blend'),compress=True)
else:
    s.render.use_persistent_data=True
    for label in view.split(','):
        s.camera=bpy.data.objects[label]
        s.render.resolution_y=round(int(W)/ratios[label])
        s.render.filepath=os.path.abspath(out/f'{stage}-{label}.png')
        bpy.ops.render.render(write_still=True)

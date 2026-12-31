"""Build a Blender library or render a CPython-generated tile."""
import bpy
import json
import math
import numpy as np
import os
import sys
from pathlib import Path
from mathutils import Vector
sys.path.insert(0, str(Path(__file__).resolve().parent))
from finishes import Nodes, add_geometry


def reference_sky(s,study=False):
    s.world = bpy.data.worlds.new('江南天光')
    s.world.use_nodes = True
    s.world.cycles.sampling_method = 'NONE'
    tree = s.world.node_tree
    bg = tree.nodes.get('Background')
    t = Nodes(tree)
    normal = t.make('TexCoord', -1600, -50).outputs['Normal']
    xyz = t.make('SeparateXYZ', -1381, 80)
    t.link(normal, xyz.inputs[0])
    elevation = t.remap(xyz.outputs[2], .01, -.56, 0, 1, -1075, 330)
    grad = t.mix(elevation, (1.51,1.65,1.89,1), (.261,.586,1.23,1), -809, 350)
    cloud = t.noise(normal, 5., -1314, -200, 6, .177)
    fog = t.remap(cloud, .464, .75, 0, .93, -1023, -119)
    sky = t.mix(fog, grad, (1.73,1.795,1.81,1), -581, 214)
    # A diffuse October sky used only in the W study. The sun vector,
    # date-specific district environment and display exposure stay separate.
    ray = t.make('LightPath', -1107, 783)
    if study:
        # Higher luminance towards the eastern horizon. Glazing reflects
        # adjacent buildings and the darker western half of the cloud cover.
        east = t.remap(xyz.outputs[0], -.58, -.947, 0, 1, -778, -342)
        pale = t.mix(elevation, (4.46,4.56,4.78,1), (2.78,3.22,4.1,1), -575, -177)
        sky = t.mix(east,sky,pale,-350,194)
    light = t.make('Math', -729, 679, operation='MAXIMUM')
    t.link(ray.outputs['Is Camera Ray'], light.inputs[0])
    t.link(ray.outputs['Is Glossy Ray'], light.inputs[1])
    indirect = (.839,.882,.967,1) if study else (.79,.882,1.,1)
    env = t.mix(light.outputs[0], indirect, sky, -299, 361)
    t.link(env, bg.inputs[0])
    bg.inputs[1].default_value = 1.08
    bg.location = (27, 356)
    tree.nodes.get('World Output').location = (246, 356)


def setup(s, year):
    s.name = '江阴老城 · '+year+('-12' if year == '2017' else '-09')
    s['targetMonth'] = year+('-12' if year == '2017' else '-09')
    s['origin'] = 'WGS84 120.266511 E 31.9082347 N'
    s.render.engine = 'CYCLES'
    s.cycles.use_denoising = False
    s.cycles.max_bounces = 5
    s.cycles.diffuse_bounces = 3
    s.cycles.glossy_bounces = 3
    s.cycles.transparent_max_bounces = 16
    s.cycles.sample_clamp_indirect = 3.
    s.cycles.samples = 48
    s.cycles.use_adaptive_sampling = True
    s.cycles.adaptive_threshold = .034
    reference_sky(s)
    s.view_settings.view_transform = 'AgX'
    s.view_settings.look = 'AgX - Medium High Contrast'
    s.view_settings.exposure = .36
    s.render.resolution_percentage = 100
    s.render.resolution_x = 3840
    s.render.resolution_y = 2560
    s.render.image_settings.file_format = 'PNG'
    s.render.image_settings.color_mode = 'RGB'
    s.render.filepath = '//render/'
    old = year == '2017'
    a = bpy.data.lights.new('江南 · 日光', type='SUN')
    a.energy, a.angle = (3.42,.028) if old else (3.78,.089)
    a.color = (1,.873,.725) if old else (1,.932,.811)
    sun = bpy.data.objects.new(a.name, a)
    s.collection.objects.link(sun)
    sun.location = (0,0,470)
    ray = (.6649,.6705,-.3292) if old else (.457,.64,-1.13)
    sun.rotation_euler = Vector(ray).to_track_quat('-Z','Y').to_euler()


def overcast(s):
    """Photo study at Guangji Spring. The master scenes retain date-specific sunlight."""
    for obj in s.objects:
        if obj.type == 'LIGHT' and obj.data.type == 'SUN':
            obj.data.energy, obj.data.angle = 1.01, .86
            obj.data.color = (1., .967, .916)
    reference_sky(s,study=True)
    s.world.node_tree.nodes['Background'].inputs[1].default_value = 1.534
    s.view_settings.exposure = .244


def camera(coll, label, pos, target, lens, ratio=1.5, focus=None, fstop=5.6, roll_deg=0):
    c = bpy.data.objects.new(label, bpy.data.cameras.new(label))
    coll.objects.link(c)
    c.location = pos
    c.rotation_euler = (Vector(target)-Vector(pos)).to_track_quat('-Z', 'Y').to_euler()
    c.rotation_euler.rotate_axis('Z', math.radians(roll_deg))
    c.data.clip_end = 3700
    c.data.clip_start = .015
    c.data.lens = lens
    c.data.sensor_width = 36
    c.data.sensor_fit = 'HORIZONTAL'
    c['width_height_ratio'] = ratio
    if focus:
        c.data.dof.use_dof = True
        c.data.dof.focus_distance = (Vector(target)-Vector(pos)).length if focus is True else focus
        c.data.dof.aperture_fstop = fstop
        c.data.dof.aperture_blades = 9
    return c


def add_light(coll, x,y,z,w,d,watts,kelvin,angle):
    a = bpy.data.lights.new(f'照明 · {kelvin} K', type='AREA')
    a.shape, a.size, a.size_y, a.energy = 'RECTANGLE', w, d, watts
    temp = np.clip((kelvin-2600)/3900, 0., 1.)
    a.color = (1, .53+.47*temp**.66, .226+.774*temp)
    o = bpy.data.objects.new(a.name, a)
    coll.objects.link(o)
    o.location = (x,y,z)
    o.rotation_euler.z = angle
    return o


def add_package(s, path):
    data = np.load(path, allow_pickle=False)
    meta = json.loads(str(data['meta']))
    coll = bpy.data.collections.new(meta['tile']+' · '+meta['year'])
    s.collection.children.link(coll)
    for i, group in enumerate(meta['groups']):
        add_geometry(coll, group['name'], data[f'v{i}'], data[f'f{i}'],
                     data[f'c{i}'], data[f'm{i}'], group['kinds'])
    if meta['tile']=='canopy':
        from plant_stage import populate
        populate(coll,meta['placements'])
    for light in meta['lights']:
        add_light(coll, *light)
    for label, spec in meta['cameras'].items():
        c = camera(coll, label, *spec)
        if not s.camera:
            s.camera = c
    for k in ['holes','replace','paths']:
        coll[k] = json.dumps(meta.get(k, {} if k=='paths' else []), ensure_ascii=False)
    return coll


def viewport(s):
    if s.camera:
        s.render.resolution_y = round(s.render.resolution_x/s.camera.get('width_height_ratio', 1.5))
    for area in bpy.context.screen.areas:
        if area.type != 'VIEW_3D':
            continue
        p = area.spaces.active
        p.clip_end = 4200
        p.clip_start = .013
        p.region_3d.view_distance = 665
        p.region_3d.view_location = (227,48,5)
        p.region_3d.view_perspective = 'CAMERA'
        if 'opening_eye' in s and 'opening_focus' in s:
            focus=Vector(s['opening_focus'])
            offset=focus-Vector(s['opening_eye'])
            r=p.region_3d
            r.view_perspective='PERSP'
            r.view_rotation=offset.to_track_quat('-Z','Y')
            r.view_distance=offset.length
            r.view_location=focus
            p.lens=49.
            p.clip_start=.047
            p.lock_camera=False
            p.shading.type='SOLID'
            p.shading.light='STUDIO'
            p.shading.show_object_outline=False
        p.shading.color_type = 'VERTEX'
        p.shading.show_cavity = True
        p.shading.cavity_type = 'WORLD'
        p.overlay.show_overlays = False


def save(s, target):
    viewport(s)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.object.select_all(action='DESELECT')
    target.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(target.resolve()), compress=True)


def render(s, folder, views, width, samples):
    s.render.resolution_x = int(width)
    s.cycles.samples = int(samples)
    s.render.use_persistent_data = True
    folder.mkdir(parents=True, exist_ok=True)
    for label in views.split(','):
        s.camera = s.objects[label]
        s.render.resolution_y = round(int(width)/s.camera.get('width_height_ratio', 1.5))
        s.render.filepath = str((folder/(label+'.png')).resolve())
        bpy.ops.render.render(write_still=True)


def main():
    tile, year, view, width, samples = sys.argv[sys.argv.index('--')+1:]
    bpy.ops.wm.read_homefile(use_empty=True)
    s = bpy.context.scene
    setup(s, year)
    folder = Path('work/v3')/tile
    add_package(s, folder/(year+'.npz'))
    if view == 'save':
        save(s, Path(os.environ.get('JY_TILE_DIR','v3/model/tiles'))/(tile+'-'+year+'.blend'))
    else:
        if tile in ('fudi','sculpture') and view.startswith(('fudi_spring','fudi_rims','fudi_stone','sculpture')):
            overcast(s)
        if not os.environ.get('OMIT_GROUND'):
            bpy.ops.mesh.primitive_plane_add(size=750, location=(192,15,-.096))
        render(s, folder/year, view, width, samples)


if __name__ == '__main__':
    main()

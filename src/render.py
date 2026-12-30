"""blender -b --factory-startup -t 4 -P src/render.py -- STAGE VIEW WIDTH SAMPLES"""
import bpy,sys,math,os
from mathutils import Vector
stage,view,W,samples=sys.argv[sys.argv.index('--')+1:]
bpy.ops.wm.read_factory_settings(use_empty=True)
source='model/jiangyin.glb' if stage=='3' else f'work/s{stage}.glb'
bpy.ops.import_scene.gltf(filepath=os.path.abspath(source))
s=bpy.context.scene
s.render.engine='CYCLES'
s.cycles.samples=int(samples)
s.cycles.max_bounces=2
s.cycles.diffuse_bounces=1
s.cycles.use_denoising=False
s.world=bpy.data.worlds.new('日光')
s.world.use_nodes=True
bg=s.world.node_tree.nodes.get('Background')
bg.inputs[0].default_value=(.74,.85,1,1)
bg.inputs[1].default_value=.74
s.view_settings.view_transform='AgX'
s.view_settings.look='AgX - Medium High Contrast'
s.view_settings.exposure=0.04
s.render.resolution_percentage=100
s.render.resolution_x=int(W)
s.render.resolution_y=int(int(W)*.73)
s.render.image_settings.file_format='PNG'
s.render.image_settings.color_mode='RGB'
bpy.ops.object.light_add(type='SUN',location=(0,0,350))
sun=bpy.context.object
sun.data.energy=3.95
sun.data.angle=.105
sun.data.color=(1,.89,.73)
sun.rotation_euler=Vector((.45,.58,-1)).to_track_quat('-Z','Y').to_euler()
# Name, camera position, target, ortho width, focal length
views=[
('overview',(295,-875,1010),(40,73,5),865,45),
('park',(-36,-145,147),(-104,92,2),219,48),
("gate",(-115,3.5,2.9),(-118,30,4),0,21),
('fudi',(256,-167,106),(175,16,6),178,45),
('lane',(177,-40,2.6),(187,57,5.3),0,25),
('street',(125,-75,3.15),(33,-44,5.6),0,27),
('plan',(40,76.5,1300),(40,76.5,0),796,45)]
for label,pos,target,scale,lens in views:
    bpy.ops.object.camera_add(location=pos)
    cam=bpy.context.object
    cam.name=label
    cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.clip_end=3500
    cam.data.lens=lens
    if scale:
        cam.data.type='ORTHO'
        cam.data.ortho_scale=scale
    if label=='overview':s.camera=cam
for ar in bpy.context.screen.areas:
    if ar.type=='VIEW_3D':
        space=ar.spaces.active
        space.clip_end=4000
        space.region_3d.view_distance=580
        space.region_3d.view_location=(40,75,0)
        space.region_3d.view_perspective='CAMERA'
        space.shading.color_type='VERTEX'
        space.overlay.show_overlays=False
if view=='save':
    bpy.ops.object.select_all(action='DESELECT')
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('model/jiangyin.blend'),compress=True)
else:
    for label in view.split(','):
        s.camera=bpy.data.objects[label]
        s.render.filepath=os.path.abspath(f'renders/{stage}-{label}.png')
        bpy.ops.render.render(write_still=True)

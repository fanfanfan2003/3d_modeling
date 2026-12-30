"""Blender file and camera integrity check. Pass after the .blend on command line."""
import bpy
from math import isfinite
scene=bpy.context.scene
meshes=[o for o in scene.objects if o.type=='MESH']
cams=[o for o in scene.objects if o.type=='CAMERA']
assert len(cams)==7 and scene.camera.name=='overview'
assert all(m.data.color_attributes and len(m.data.materials) for m in meshes)
assert all(m.data.polygons and all(isfinite(v) for point in m.bound_box for v in point) for m in meshes)
base=next(o for o in meshes if '街区基座' in o.name)
assert abs(base.dimensions.x-610)<.01 and abs(base.dimensions.y-557)<.01
assert len(meshes)>=40
for tag in ('仪门','福地2幢','中山公园','人民路步行街'):
    assert any(tag in o.name for o in meshes)
print('OK',len(meshes),'meshes,',len(cams),'cameras,',sum(len(o.data.polygons) for o in meshes),'triangles')

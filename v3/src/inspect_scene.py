"""MCP scene readback. Inspect the saved Blender file, including linked collections."""
import bpy
import sys
from pathlib import Path
import json
import math
import hashlib
import numpy as np
from collections import Counter


def vec(a):
    return [round(float(v),6) for v in a]


def sha(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream,'sha256').hexdigest()


def inspect_mesh(mesh):
    vertices = np.empty(len(mesh.vertices)*3,dtype='f')
    mesh.vertices.foreach_get('co',vertices)
    vertices = vertices.reshape(-1,3)
    assert np.isfinite(vertices).all(), mesh.name
    idx = np.empty(len(mesh.loop_triangles)*3,dtype='i')
    mesh.loop_triangles.foreach_get('vertices',idx)
    if not idx.size:
        return dict(vertices=len(vertices),triangles=0,invalid='empty')
    assert idx.min()>=0 and idx.max()<len(vertices),mesh.name
    idx = idx.reshape(-1,3)
    p = vertices[idx[:,0]].astype('d')
    cross = np.cross(vertices[idx[:,1]]-p,vertices[idx[:,2]]-p)
    mag = .5*np.linalg.norm(cross,axis=1)
    slots = np.empty(len(mesh.polygons),dtype='i')
    mesh.polygons.foreach_get('material_index',slots)
    assert slots.min()>=0 and slots.max()<len(mesh.materials),mesh.name
    degenerate = int(np.sum(mag<1.e-12))
    used = np.zeros(len(vertices),bool)
    used[idx] = True
    return dict(vertices=len(vertices), triangles=len(idx),
                loose_vertices=int(np.sum(~used)), zero_area=degenerate,
                area_m2_local=round(float(mag.sum()),6), minimum_local_m=vec(vertices.min(0)),
                maximum_local_m=vec(vertices.max(0)),
                finishes=[m.name if m else None for m in mesh.materials])


def inspect_material(mat):
    record = dict(name=mat.name)
    if not mat.use_nodes:
        record['nodes'] = 0
        return record
    nodes = mat.node_tree.nodes
    record['nodes'] = len(nodes)
    record['linked_output'] = any(n.inputs['Surface'].is_linked for n in nodes if n.type=='OUTPUT_MATERIAL')
    record['shader_types'] = sorted(set(n.type for n in nodes if n.type.startswith('BSDF')))
    record['image_maps'] = sum(n.type=='TEX_IMAGE' for n in nodes)
    def socket(input):
        return 'linked' if input.is_linked else round(float(input.default_value),6)
    for node in nodes:
        if node.type=='BSDF_PRINCIPLED':
            record.update(roughness=socket(node.inputs['Roughness']),metalness=socket(node.inputs['Metallic']),
                          ior=socket(node.inputs['IOR']),subsurface=socket(node.inputs['Subsurface Weight']))
            break
    record['relief_mm'] = [round(n.inputs['Distance'].default_value*1000,5) for n in nodes if n.type=='BUMP']
    record['texture_scales'] = [socket(n.inputs['Scale']) for n in nodes if n.type in ('TEX_NOISE','TEX_VORONOI')]
    return record


def inspect(path):
    bpy.ops.wm.open_mainfile(filepath=str(path.resolve()), load_ui=False)
    s = bpy.context.scene
    bpy.context.view_layer.update()
    assert s.unit_settings.scale_length==1
    lights,cameras,objects,geometry,materials = [],[],[],{},{}
    broken = []
    lib_records = []
    for lib in bpy.data.libraries:
        file = Path(bpy.path.abspath(lib.filepath,library=lib.parent))
        if not file.is_file():
            broken.append(lib.name)
        lib_records.append(dict(name=lib.name,relative=lib.filepath.startswith('//'),present=file.is_file()))
    for image in bpy.data.images:
        if image.source=='FILE' and not image.packed_file:
            if not Path(bpy.path.abspath(image.filepath,library=image.library)).is_file():
                broken.append(image.name)
    def unique(item):
        return (item.library.name+'/' if item.library else '')+item.name
    # The library mesh is counted once. Scenes can reuse the same mesh through many placements.
    for obj in sorted(bpy.data.objects,key=unique):
        if obj.is_missing:
            broken.append(unique(obj))
            continue
        if obj.type=='CAMERA':
            cameras.append(dict(name=obj.name,lens=round(obj.data.lens,5),
                                position=vec(obj.matrix_world.translation)))
        elif obj.type=='LIGHT':
            lig = obj.data
            assert math.isfinite(lig.energy) and lig.energy>=0
            if lig.type=='SUN':
                d = obj.matrix_world.to_3x3().col[2].normalized()
                lights.append(dict(name=obj.name,energy=round(lig.energy,4),type='SUN',
                                   altitude=round(math.degrees(math.asin(d.z)),4),
                                   azimuth=round(math.degrees(math.atan2(d.x,d.y))%360,4)))
            else:
                lights.append(dict(name=obj.name,type=lig.type,energy=round(lig.energy,4)))
        elif obj.type in ('MESH','CURVES'):
            assert all(math.isfinite(x) for row in obj.matrix_world for x in row),obj.name
            mesh = obj.data
            key = unique(mesh)
            if key not in geometry:
                if obj.type=='MESH':
                    geometry[key] = inspect_mesh(mesh)
                else:
                    geometry[key] = dict(strands=len(mesh.curves),points=len(mesh.points))
            for m in mesh.materials:
                if m and unique(m) not in materials:
                    materials[unique(m)] = inspect_material(m)
            objects.append(dict(name=unique(obj),mesh=key,dimensions_m=vec(obj.dimensions),
                                position_m=vec(obj.matrix_world.translation),hidden=bool(obj.hide_render)))
    assert not broken,broken
    assert all(m.get('linked_output',True) for m in materials.values())
    totals = {k:sum(g.get(k,0) for g in geometry.values()) for k in
              ['triangles','vertices','loose_vertices','zero_area','strands','points']}
    totals.update(unique_geometry=len(geometry), materials=len(materials), scene_objects=len(s.objects),
                  lights=len(lights),cameras=len(cameras),external_files_missing=len(broken))
    return dict(file=path.name,sha256=sha(path),app=bpy.app.version_string,scene=s.name,
                month=s.get('targetMonth'),unit_metres=s.unit_settings.scale_length,
                engine=s.render.engine,exposure=s.view_settings.exposure,
                view_transform=s.view_settings.view_transform,totals=totals,
                libraries=lib_records,lights=lights,cameras=cameras,materials=materials,
                geometry=geometry,objects=objects)


def main(args):
    target, *files = args
    dest = Path(target)
    dest.mkdir(exist_ok=True,parents=True)
    for item in files:
        path = Path(item)
        result = inspect(path)
        print(item,result['totals'],[l for l in result['lights'] if l['type']=='SUN'])
        (dest/(path.stem+'.json')).write_text(json.dumps(result, ensure_ascii=False,indent=1)+'\n',encoding='utf-8',newline='\n')


if __name__=='__main__':
    main(sys.argv[sys.argv.index('--')+1:])

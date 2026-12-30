"""MCP entry point for an actor library or a close inspection render."""
import bpy
import numpy as np
import json
import sys
from pathlib import Path
from mathutils import Vector

from look import camera, setup, save, render, add_light
from people.textiles import make_material

ACTORS = Path('work/v3/people')


def make_mesh(package, i, info, objname, collection):
    v, f = package['v'+i],package['f'+i]
    mesh = bpy.data.meshes.new(objname)
    obj = bpy.data.objects.new(objname,mesh)
    collection.objects.link(obj)
    mesh.vertices.add(len(v))
    mesh.vertices.foreach_set('co',v.ravel())
    mesh.loops.add(f.size)
    mesh.loops.foreach_set('vertex_index',f.ravel())
    mesh.polygons.add(len(f))
    mesh.polygons.foreach_set('loop_start',np.arange(0,f.size,f.shape[1],dtype='i'))
    mesh.polygons.foreach_set('use_smooth',np.full(len(f),info['smooth'],dtype=bool))
    mesh.update(calc_edges=True)
    if 'u'+i in package:
        layer = mesh.uv_layers.new(name='UVMap')
        layer.data.foreach_set('uv',package['u'+i].ravel())
    if 'c'+i in package:
        c = mesh.color_attributes.new(name='Skin',type='FLOAT_COLOR',domain='POINT')
        a = np.ones((len(v),4),'f')
        a[:,:3] = package['c'+i]
        c.data.foreach_set('color',a.ravel())
        mesh.color_attributes.active_color = c
    mesh.update()
    if info['level']>0:
        subd = obj.modifiers.new('曲面 · Catmull Clark', 'SUBSURF')
        subd.levels = min(info['level'],1)
        subd.render_levels = info['level']
        subd.show_only_control_edges = True
    if info['solid']:
        shell = obj.modifiers.new('厚度 · 米', 'SOLIDIFY')
        shell.thickness = info['solid']
        shell.offset = 0.
    return obj


def make_fibres(package, i, objname, coll):
    path, radii = package['v'+i],package['r'+i]
    hair = bpy.data.hair_curves.new(objname)
    obj = bpy.data.objects.new(objname, hair)
    coll.objects.link(obj)
    hair.add_curves([path.shape[1]]*len(path))
    pos = hair.attributes['position']
    pos.data.foreach_set('vector',path.ravel())
    r = hair.attributes.get('radius') or hair.attributes.new('radius','FLOAT','POINT')
    r.data.foreach_set('value',radii.ravel())
    return obj


def actor(key, target):
    data = np.load(ACTORS/(key+'.npz'),allow_pickle=False)
    meta = json.loads(str(data['meta']))
    config = meta['config']
    label = config['label']
    coll = bpy.data.collections.new('行人 · '+key)
    target.children.link(coll)
    coll['character'] = label
    coll['stats'] = json.dumps(meta['stats'])
    coll['reference'] = 'Fictional adult. HM08/MPFB CC0 assets, original morphs, clothing and pose.'
    mats = {}
    for j, info in enumerate(meta['parts']):
        i = str(j)
        name = label[0]+' · '+info['name']
        if info['kind']=='mesh':
            obj = make_mesh(data,i,info,name,coll)
        else:
            obj = make_fibres(data,i,name,coll)
        mat = info['material']
        if mat not in mats:
            mats[mat] = make_material(mat,config)
        obj.data.materials.append(mats[mat])
        obj.color = mats[mat].diffuse_color
    return coll, meta


def surround(s):
    # Matte cyclorama for checking proportions and real contact shadows.
    bpy.ops.mesh.primitive_plane_add(size=100, location=(0,0,-.0002))
    grd = bpy.context.object
    mat = bpy.data.materials.new('浅灰色影棚地面')
    mat.use_nodes = True
    mat.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.18,.18,.163,1)
    grd.data.materials.append(mat)
    s.world.node_tree.nodes['Background'].inputs[1].default_value = .554
    s.view_settings.exposure = .197
    for loc, size, power in [((1.35,-1.05,2.38),1.16,51), ((-.83,.87,2.5),1.25,46),
                             ((-.49,-1.18,1.97),.278,17)]:
        lamp = add_light(s.collection, *loc,size,size,power,4900,0)
        lamp.rotation_euler = (Vector((0,0,1.41))-lamp.location).to_track_quat('-Z','Y').to_euler()
    for item in s.objects:
        if item.type=='LIGHT' and item.data.type=='SUN':
            item.data.energy = 3.16
            item.data.angle = .116


def main():
    key, view, width, samples = sys.argv[sys.argv.index('--')+1:]
    bpy.ops.wm.read_homefile(use_empty=True)
    s = bpy.context.scene
    setup(s,'2025')
    c, meta = actor(key,s.collection)
    print(key,meta['stats'])
    for label, spec in meta['cameras'].items():
        camera(s.collection,label,*spec)
    s.camera = s.objects['walk']
    surround(s)
    if view=='save':
        save(s,Path('v3/model/people')/(key+'.blend'))
    else:
        render(s,ACTORS/key,view,width,samples)


if __name__=='__main__':
    main()

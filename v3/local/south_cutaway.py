"""Show the four construction layers of a single bay, in-memory via Blender MCP.

These are new explanatory sections cut from the linked south asset, not earlier
working files. Run client.py v3/local/south_cutaway.py MODEL_DIR YEAR OUTPUT CHECK.
No model is saved or changed on disk. Omit the upper floors and the rear mass,
keeping 125 mm of backing. Local lighting is for legibility only.
"""
from math import cos,sin
import json
from pathlib import Path
import sys

import bmesh
import bpy
from mathutils import Vector

sys.path.insert(0,str(Path(__file__).resolve().parent))
from cycles_job import render
from look import camera


def section(o,local,inside):
    bm=bmesh.new()
    bm.from_mesh(o.data)
    bad=[]
    # Remove complete disconnected solids, avoiding torn edges in cut walls.
    visited=set()
    for root in bm.verts:
        if root in visited:continue
        comp=[root]
        visited.add(root)
        for v in comp:
            for e in v.link_edges:
                other=e.other_vert(v)
                if other not in visited:
                    comp.append(other)
                    visited.add(other)
        zmin=min(v.co.z for v in comp)
        if ('首层壳体' in o.name and zmin>3.8 or
                '铺内推演' in o.name and zmin>3.41 or
                '品类示意' in o.name and abs(local(root.co)[0])>5.07):
            bad.extend(comp)
        elif '首层壳体' in o.name:
            for v in comp:
                x,y,z=local(v.co)
                if y>11.09:v.co-=inside*(y-11.09)
                if z>3.85:v.co.z=3.85
    bmesh.ops.delete(bm,geom=bad,context='VERTS')
    bm.to_mesh(o.data)
    bm.free()
    o.data.update()


def main(model,year,out,checks,width='1440',samples='48'):
    path=(Path(model)/'tiles'/f'south-{year}.blend').resolve()
    data=json.loads(Path(checks).read_text(encoding='utf8'))
    cfg=next(d for d in data if d['year']==year)['controls'][0]
    x,y,a=cfg['position']
    u,v=Vector((cos(a),sin(a),0)),Vector((-sin(a),cos(a),0))
    offset=-cfg['length_m']/2+cfg['bays_m'][0]+cfg['bays_m'][1]/2
    origin=Vector((x,y,0))+u*offset
    def local(p):
        d=p-origin
        return d.dot(u),d.dot(v),d.z
    def world(x,y,z):
        return origin+u*x+v*y+Vector((0,0,z))
    bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False)
    s=bpy.context.scene
    sets=[[],[],[],[]]
    tags=[('首层壳体',),('铺内推演','丝绒颈托'),('二次陈设',),('分格玻璃','雨棚及招牌','品类示意')]
    for obj in list(s.objects):
        if obj.type=='MESH':
            obj.hide_render=True
            if ('西段 · 02 · ' not in obj.name and '品类示意' not in obj.name):
                continue
            for i,keys in enumerate(tags):
                if any(t in obj.name for t in keys):
                    if i==0 or '铺内推演' in obj.name or '品类示意' in obj.name:
                        section(obj,local,v)
                    sets[i].append(obj)
                    break
        elif obj.type=='LIGHT':
            if obj.data.type=='SUN':
                obj.data.angle=.211
                obj.data.energy=2.19
                obj.rotation_euler=(u*.28+v*.36+Vector((0,0,-1))).to_track_quat('-Z','Y').to_euler()
            else:
                px,py,_=local(obj.location)
                obj.hide_render=not(abs(px)<4.85 and 0<py<11.1)
    if not all(sets):raise ValueError([[o.name for o in l] for l in sets])
    bpy.ops.mesh.primitive_plane_add(size=90,location=world(0,4.6,.022))
    base=bpy.context.object
    mat=bpy.data.materials.new('解剖展示台')
    mat.use_nodes=True
    mat.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=(.33,.38,.395,1)
    base.data.materials.append(mat)
    view='south_cutaway'
    cam=camera(s.collection,view,world(-8,-17,18.12),world(0,4.24,2.13),45,1.45)
    cam.data.type='ORTHO'
    cam.data.ortho_scale=20.42
    folder=Path(out)
    folder.mkdir(parents=True,exist_ok=True)
    for i,group in enumerate(sets,1):
        for o in group:o.hide_render=False
        bpy.context.view_layer.update()
        dest=folder/f'{i}-{year}-{view}'
        render((path,str(dest),'OPTIX',view,width,samples,'512','denoise'),reuse=True)
        info=json.loads((dest/'blender.json').read_text(encoding='utf8'))
        if info.get('issue') or not info.get('file'):raise ValueError(info.get('issue'))
        info['section_added']=[o.name for o in group]
        info['section_excludes']='upper floors, ceiling, back rooms, district and adjoining bays'
        (dest/'blender.json').write_text(json.dumps(info,ensure_ascii=False,indent=1)+'\n',
                                         encoding='utf8',newline='\n')


if __name__=='__main__':
    main(*sys.argv[sys.argv.index('--')+1:])

"""Evaluate route clearance against Blender renderable meshes, via MCP.

All distances in metres. The lens centre and a point 32 cm below it are
checked against evaluated linked geometry. Bounds are conservative culling
only. Nearest surfaces and intersections use transformed triangles.
"""
import json
import sys
from pathlib import Path
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from walkthrough import routes, sample_route


def ticks(path):
    length = sum((Vector(a[0])-Vector(b[0])).length for a,b in zip(path,path[1:]))
    return list(sample_route(path, max(2,int(np.ceil(length/.045))+1)))


def scan(s, names):
    paths = routes(s)
    probes = [(key,*q) for key in names or sorted(paths) for q in ticks(paths[key])]
    if not probes:
        return {}
    xyz = np.array([p[:] for key,d,p,*_ in probes])
    lo,hi = xyz.min(0)-[1.,1.,1.7],xyz.max(0)+1.
    values = {k:np.full(len(xyz),np.inf) for k in ('head','shoulder','floor','ceiling')}
    owners = {k:np.full(len(xyz),'',object) for k in values}
    pierces = set()
    lower = Vector((0,0,-.32))
    down = Vector((0,0,-1))
    graph = bpy.context.evaluated_depsgraph_get()
    for item in graph.object_instances:
        o = item.object
        if o.type!='MESH' or o.hide_render or not o.visible_camera:
            continue
        M = item.matrix_world
        box = np.array([(M@Vector(p))[:] for p in o.bound_box])
        a,b = box.min(0),box.max(0)
        if (b<lo).any() or (a>hi).any():
            continue
        candidates = np.nonzero(((xyz>=a-[1,1,3])&(xyz<=b+[1,1,2.6])).all(axis=1))[0]
        if not len(candidates):
            continue
        mesh = o.data
        verts = np.empty(len(mesh.vertices)*3,dtype='f')
        mesh.vertices.foreach_get('co', verts)
        verts = verts.reshape(-1,3)@np.array(M.to_3x3(),dtype='f').T+np.array(M.translation,'f')
        idx = np.empty(len(mesh.loop_triangles)*3,dtype='i')
        mesh.loop_triangles.foreach_get('vertices',idx)
        if not len(idx):
            continue
        # Restrict BVH to the path's bounding box for district-sized road meshes.
        idx = idx.reshape(-1,3)
        if len(idx)>9000:
            tri = verts[idx]
            keep = ((tri.max(1)>=lo)&(tri.min(1)<=hi)).all(1)
            idx = idx[keep]
            if not len(idx):
                continue
        tree = BVHTree.FromPolygons(verts.tolist(),idx.tolist(),all_triangles=True)
        for i in candidates:
            key,d,p,q,f = probes[i]
            for k,pt in [('head',p),('shoulder',p+lower)]:
                dist = tree.find_nearest(pt,min(values[k][i],.99))[3]
                if dist is not None and dist<values[k][i]:
                    values[k][i],owners[k][i] = dist,o.name
            for k,vec in [('floor',down),('ceiling',-down)]:
                dist = tree.ray_cast(p,vec,min(2.985,values[k][i]))[3]
                if dist is not None and dist<values[k][i]:
                    values[k][i],owners[k][i] = dist,o.name
            if i and probes[i-1][0]==key:
                start = probes[i-1][2]
                delta = p-start
                if tree.ray_cast(start,delta.normalized(),delta.length)[0] is not None:
                    pierces.add((key,round(d,3),o.name))
        del tree
    reports = {}
    for name in names or sorted(paths):
        indices = np.array([i for i,q in enumerate(probes) if q[0]==name])
        result = dict(samples=len(indices),metres=round(probes[indices[-1]][1],4))
        for k,field in values.items():
            vals = field[indices]
            warn = vals<dict(head=.105,shoulder=.173,floor=1.14,ceiling=.238)[k]
            ids = indices[np.isfinite(vals)]
            def extreme(fn):
                i = ids[fn(field[ids])]
                return dict(clearance_m=round(float(field[i]),4),at_m=round(probes[i][1],3),
                            surface=owners[k][i],eye=[round(v,4) for v in xyz[i]])
            result[k] = dict(near=extreme(np.argmin) if len(ids) else None,
                             far=extreme(np.argmax) if k=='floor' and len(ids) else None,
                             warnings=int(sum(warn)),
                             no_surface_within_range=int(len(indices)-len(ids)))
        result['camera_contacts'] = [[d,o] for key,d,o in sorted(pierces) if key==name]
        reports[name] = result
        print(name,len(indices),'samples',[(k,result[k]['warnings']) for k in values],
              'contacts',len(result['camera_contacts']))
    return reports


def main(args):
    file, out, *requested = args
    bpy.ops.wm.open_mainfile(filepath=str(Path(file).resolve()),load_ui=False)
    s = bpy.context.scene
    bpy.context.view_layer.update()
    reports = scan(s,requested)
    dest = Path(out)
    dest.parent.mkdir(parents=True,exist_ok=True)
    dest.write_text(json.dumps(reports,ensure_ascii=False,indent=1)+'\n',encoding='utf-8',newline='\n')


if __name__=='__main__':
    main(sys.argv[sys.argv.index('--')+1:])

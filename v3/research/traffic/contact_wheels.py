"""MCP readback of the support below the low tyre patches. Does not modify geometry."""
import json
from pathlib import Path
import sys

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree


def patches(obj):
    if not obj.matrix_world.is_identity:raise ValueError('Expect ENU tile geometry')
    m=obj.data
    verts=np.empty(len(m.vertices)*3,dtype='f')
    m.vertices.foreach_get('co',verts)
    verts=verts.reshape(-1,3).astype('d')
    # There is no bodywork this low. A wheel contact region fits inside
    # a 0.32 m disc and is well clear of every other wheel.
    low=verts[(verts[:,2]<-.049)&(verts[:,2]>-.095)]
    while len(low):
        seed=low[0,:2]
        match=np.linalg.norm(low[:,:2]-seed,axis=1)<.323
        pts=low[match]
        low=low[~match]
        bottom=pts[pts[:,2]<pts[:,2].min()+.0004]
        yield bottom


def contacts(path):
    bpy.ops.wm.open_mainfile(filepath=str(path.resolve()),load_ui=False)
    bpy.context.view_layer.update()
    s=bpy.context.scene
    graph=bpy.context.evaluated_depsgraph_get()
    surfaces=[o for o in s.objects if o.type=='MESH' and (
              o.name.startswith(('D3 · 道路','D3 · 城市地表')) or
              (o.library and o.library.name.startswith('paving-')))]
    assert all(o.matrix_world.is_identity for o in surfaces)
    bvh={o.name:BVHTree.FromObject(o,graph) for o in surfaces}
    down=Vector((0,0,-1))
    def ground(pt):
        hits=[]
        for label,tree in bvh.items():
            loc=tree.ray_cast(Vector((pt[0],pt[1],.063)),down,.242)[0]
            if loc is not None:hits.append((float(loc.z),label))
        return max(hits) if hits else (None,'')
    rows=[]
    for obj in sorted(s.objects,key=lambda o:o.name):
        if obj.type!='MESH' or not obj.name.startswith('T3 · '):continue
        for patch in patches(obj):
            points=[patch.mean(axis=0)]
            for dim in (0,1):
                points.extend([patch[patch[:,dim].argmin()],patch[patch[:,dim].argmax()]])
            checks=[ground(pt) for pt in points]
            gaps=[round((pt[2]-z)*1000,3) if z is not None else None
                  for pt,(z,_) in zip(points,checks)]
            rows.append(dict(name=obj.name,mean_xyz_m=np.round(points[0],5).tolist(),
                             vertices=len(patch),gaps_mm=gaps,surfaces=sorted(set(x[1] for x in checks))))
    extreme=[r for r in rows if any(x is None or abs(x)>3 for x in r['gaps_mm'])]
    print(path.name,len(rows),'tyres >3 mm or no support',len(extreme))
    return dict(model=path.name,patch_count=len(rows),outliers=len(extreme),results=rows)


def main(folder,out):
    result=[contacts(Path(folder)/f'jiangyin-{year}.blend') for year in (2017,2025)]
    Path(out).write_text(json.dumps(result,ensure_ascii=False,indent=1)+'\n',encoding='utf8',newline='\n')

if __name__=='__main__':
    main(*sys.argv[sys.argv.index('--')+1:])

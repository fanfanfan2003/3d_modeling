"""MCP readback of the street and west entrance positions and evaluated shoe soles."""
from pathlib import Path
import json
import sys

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree


def check(file):
    bpy.ops.wm.open_mainfile(filepath=str(file.resolve()),load_ui=False)
    bpy.context.view_layer.update()
    s = bpy.context.scene
    year = s['targetMonth'][:4]
    layout = json.loads(Path(f'v3/data/people-{year}.json').read_text(encoding='utf-8'))
    people = sorted((o for o in s.objects if o.name.startswith('步行 ') and o.instance_collection),
                    key=lambda o:o.name)
    assert len(people)==len(layout)
    for i,(o,want) in enumerate(zip(people,layout)):
        assert o.name==f"步行 {i:03d} · {want['person']} · {want['location']}"
        assert (o.location-Vector(want['position'])).length<.00003 and abs(o.rotation_euler.z-want['yaw'])<.00001
        assert Path(o.instance_collection.library.filepath.removeprefix('//').replace('\\','/')).stem==want['person']
    graph = bpy.context.evaluated_depsgraph_get()
    layers = [o for o in s.objects if o.type=='MESH' and (o.name.startswith('W3 · 西南侧铺装') or
              (o.library and o.library.name.startswith('paving-')))]
    assert layers and all(o.matrix_world.is_identity for o in layers)
    paving = [(o.name,BVHTree.FromObject(o,graph)) for o in layers]
    results = []
    extra = [i for i,q in enumerate(layout) if q['location'].startswith('西口')]
    for i in ([0,4] if year=='2025' else [0]+extra):
        actor = people[i]
        feet = {}
        for obj in actor.instance_collection.all_objects:
            if '鞋底' not in obj.name or obj.type!='MESH':
                continue
            side = 'left' if '左鞋底' in obj.name else 'right'
            mat = actor.matrix_world @ obj.matrix_world
            co = [mat @ v.co for v in obj.evaluated_get(graph).data.vertices]
            feet.setdefault(side,[]).extend(co)
        assert len(feet)==2
        report = dict(actor=actor.name,position_m=list(actor.location),soles={})
        for side,vertices in feet.items():
            z0 = min(v.z for v in vertices)
            gaps = []
            for v in vertices:
                if v.z > z0+.006:
                    continue
                ground = [(p.z,name) for name,tree in paving
                          if (p:=tree.ray_cast((v.x,v.y,.19),(0,0,-1),.22)[0]) is not None]
                assert ground,(actor.name,v[:])
                z,name = max(ground)
                gaps.append((v.z-z,name))
            narrow,name = min(gaps)
            report['soles'][side] = dict(samples=len(gaps),lowest_z_m=round(z0,6),
                min_gap_mm=round(narrow*1000,3),paving=name)
        results.append(report)
    return dict(month=s['targetMonth'],verified_sites=len(people),moved=results)


if __name__=='__main__':
    model,out = map(Path,sys.argv[sys.argv.index('--')+1:])
    rows = [check(model/f'jiangyin-{year}.blend') for year in ('2017','2025')]
    out.parent.mkdir(exist_ok=True,parents=True)
    out.write_text(json.dumps(rows,ensure_ascii=False,indent=1)+'\n',encoding='utf-8',newline='\n')
    print(rows)

"""MCP. Regenerate named mesh groups without reauthoring the rest of a tile.

Input and output are separate .blend files. Never replace a neighbouring asset
on a partial name, silently add missing groups, or drop lights in a cache.
"""
import json
from pathlib import Path
import sys

import bpy
import numpy as np
from look import save
from finishes import add_geometry


def apply(source,cache,destination):
    source,cache,destination=map(Path,(source,cache,destination))
    if source.resolve()==destination.resolve() or source.name!=destination.name:
        raise ValueError('Use the same tile name in a separate staging directory')
    tile,year=source.stem.rsplit('-',1)
    with np.load(cache,allow_pickle=False) as data:
        info=json.loads(str(data['meta']))
        assert info['year']==year and info['groups']
        assert not any(info.get(k) for k in ('lights','paths','placements','cameras','holes','replace'))
        bpy.ops.wm.open_mainfile(filepath=str(source.resolve()),load_ui=False)
        s=bpy.context.scene
        coll=bpy.data.collections[tile+' · '+year]
        before={o.name for o in coll.objects}
        names=[g['name'] for g in info['groups']]
        assert len(names)==len(set(names)) and set(names)<=before
        for i,g in enumerate(info['groups']):
            name=g['name']
            old=coll.objects[name]
            assert not old.library and old.type=='MESH' and old.data.users==1
            assert old.matrix_world.is_identity and len(old.users_collection)==1
            mesh=old.data
            print('Replacing',name,len(mesh.polygons),'->',g['triangles'])
            bpy.data.objects.remove(old,do_unlink=True)
            bpy.data.meshes.remove(mesh)
            add_geometry(coll,name,data[f'v{i}'],data[f'f{i}'],data[f'c{i}'],data[f'm{i}'],g['kinds'])
            assert len(coll.objects[name].data.polygons)==g['triangles']
        assert before=={o.name for o in coll.objects}
        bpy.context.view_layer.update()
        save(s,destination)


if __name__=='__main__':
    apply(*sys.argv[sys.argv.index('--')+1:])

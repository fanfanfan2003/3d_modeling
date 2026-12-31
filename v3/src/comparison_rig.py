"""Reproduce new front elevation views on an older file without changing its geometry."""
import json
import sys
from pathlib import Path

import bpy
import numpy as np
from look import camera,save


def rig(source,cache,out):
    source,cache,out = map(Path,(source,cache,out))
    if source.resolve()==out.resolve() or 'work' not in out.parts:
        raise ValueError('Comparison masters belong under work/')
    bpy.ops.wm.open_mainfile(filepath=str(source.resolve()),load_ui=False)
    s=bpy.context.scene
    with np.load(cache,allow_pickle=False) as pack:
        meta=json.loads(str(pack['meta']))
    if not s['targetMonth'].startswith(meta['year']):
        raise ValueError('Mismatched year')
    for name,spec in meta['cameras'].items():
        assert name not in s.objects
        camera(s.collection,name,*spec)
    print('Added cameras',list(meta['cameras']))
    save(s,out)


if __name__=='__main__':
    rig(*sys.argv[sys.argv.index('--')+1:])

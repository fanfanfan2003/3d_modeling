"""Trace pixel centres sampled from dark 8-bit walk frames. Blender MCP only.

The first geometric hit may be transparent. A denoised pixel also averages many
rays. Treat this as a pointer for inspecting an image, not material attribution.
"""
from collections import Counter
import json
from pathlib import Path
import sys

import bpy
from mathutils import Vector, Matrix
import numpy as np


def main(master,raw,frames,out):
    raw = Path(raw)
    cameras = {r['key']:r for r in json.loads((raw/'cameras.json').read_text())}
    bpy.ops.wm.open_mainfile(filepath=str(Path(master).resolve()),load_ui=False)
    s = bpy.context.scene
    bpy.context.view_layer.update()
    graph = bpy.context.evaluated_depsgraph_get()
    result = []
    for row in json.loads(Path(frames).read_text(encoding='utf-8')):
        if row['black_clip_pct']<=.65:
            continue
        key = row['frame']
        cam = cameras[key]
        mat = Matrix(cam['matrix'])
        eye, axes = mat.translation,mat.to_3x3()
        im = bpy.data.images.load(str((raw/(key+'.png')).resolve()))
        im.colorspace_settings.name = 'Non-Color'
        w,h = im.size
        pixels = np.empty(w*h*4,'f')
        im.pixels.foreach_get(pixels)
        bpy.data.images.remove(im)
        mask = pixels.reshape(h,w,4)[:,:,:3].max(2)<.025
        y,x = np.where(mask[::-1])
        assert abs(len(y)*100/(w*h)-row['black_clip_pct'])<.0001
        sample = np.random.default_rng(int(key)).choice(len(y),min(320,len(y)),replace=False)
        total = Counter()
        for i in sample:
            d = axes @ Vector((x[i]+.5-w/2,h/2-y[i]-.5,-cam['f_px']))
            hit,p,n,f,o,m = s.ray_cast(graph,eye,d.normalized(),distance=3700)
            total[o.name if hit else 'background']+=1
        result.append(dict(frame=key,black_pixels=len(y),sampled=len(sample),
                           first_hit=dict(total.most_common())))
        print(key,len(y),total.most_common(3))
    Path(out).write_text(json.dumps(result,ensure_ascii=False,indent=1)+'\n',
                         encoding='utf8',newline='\n')


if __name__=='__main__':
    main(*sys.argv[sys.argv.index('--')+1:])

"""Georeferenced geometry bridge. Build with CPython, read in Blender without pip."""
import importlib
import json
import math
import os
import sys
from pathlib import Path
from mesh import Mesh
import numpy as np


class Detail(Mesh):
    def __init__(self):
        self.lights = []
        super().__init__()

    def area(self, x, y, z, width, depth, watts, kelvin=3700):
        u, v, w, c, s = self.t
        self.lights.append([u+x*c-y*s, v+x*s+y*c, w+z, width, depth,
                            watts, kelvin, math.atan2(s, c)])

    def pack(self, filename, **meta):
        info, data = [], {}
        for name, (verts, faces, colors) in self.groups.items():
            if not faces:
                continue
            i = len(info)
            v = np.array(verts, '<f4')[:, [0, 2, 1]]
            v[:, 1] *= -1
            f = np.array(faces, '<i4')
            assert f.max() < len(v) and f.min() >= 0 and np.isfinite(v).all()
            # A tapered spire or a pole can produce one redundant triangle.
            edge = v[f[:, 0]]
            cross = np.cross(v[f[:, 1]] - edge, v[f[:, 2]] - edge)
            f = f[(cross**2).sum(axis=1) > 1.e-22]
            if not len(f):
                continue
            palette = {k: j for j, k in enumerate(sorted(set(colors)))}
            kinds, nums, rgb = [], [], []
            for k in palette:
                kind, _, hx = k.rpartition(':')
                kind = kind or 'stone'
                if kind not in kinds:
                    kinds.append(kind)
                nums.append(kinds.index(kind))
                hx = hx.strip().lstrip('#')
                if len(hx) == 3:
                    hx = ''.join(a+a for a in hx)
                if len(hx) != 6:
                    raise ValueError(f'Invalid finish {k!r} for {name}')
                rgb.append(tuple(bytes.fromhex(hx)))
            idx = np.fromiter(map(palette.__getitem__, colors), '<i4', len(v))
            used = np.zeros(len(v),dtype=bool)
            used[f.ravel()] = True
            if not np.all(used):
                f = (np.cumsum(used,dtype='<i4')-1)[f]
                v,idx = v[used],idx[used]
            data[f'v{i}'] = v
            data[f'f{i}'] = f
            data[f'c{i}'] = np.array(rgb, 'u1')[idx]
            data[f'm{i}'] = np.array(nums, 'u1')[idx[f[:, 0]]]
            info.append(dict(name=name, kinds=kinds, triangles=len(f), vertices=len(v)))
            print(name, len(f), 'triangles')
        meta.update(groups=info, lights=self.lights)
        Path(filename).parent.mkdir(parents=True, exist_ok=True)
        data['meta'] = json.dumps(meta, ensure_ascii=False)
        np.savez_compressed(filename, **data)
        print(filename, sum(a['triangles'] for a in info), 'triangles,', len(self.lights), 'area lights')


def build(tile, year):
    assert year in ('2017', '2025')
    os.environ['JIANGYIN_YEAR'] = year
    module = importlib.import_module(tile+'_detail')
    g = Detail()
    module.build(g, year)
    g.pack(f'work/v3/{tile}/{year}.npz', tile=tile, year=year,
           cameras=getattr(module, 'CAMERAS', {}),
           paths=getattr(module, 'PATHS', {}),
           replace=getattr(module, 'REPLACE', []),
           placements=getattr(module, 'placements', lambda t: [])(year),
           holes=getattr(module, 'HOLES', []))


if __name__ == '__main__':
    build(*sys.argv[1:])

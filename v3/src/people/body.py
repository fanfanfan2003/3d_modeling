"""Clothed adult pedestrians. HM08 geometry, MakeHuman CC0 assets only.

Yoga-free FK in the rest-world reference frame. Local X is anatomical left,
Y is up, Z is forward, all in metres. No UI or code from MakeHuman is used.
"""
from pathlib import Path
import json
import math
import os
from functools import lru_cache
from collections import defaultdict
import numpy as np
from scipy.spatial.transform import Rotation

SOURCE = Path(os.environ.get('JIANGYIN_PEOPLE', 'work/v3/people'))
MH = SOURCE/'mh/makehuman/data'
MPFB = SOURCE/'mpfb2/src/mpfb/data'


def read_obj(path):
    pos, uv = [], []
    groups = defaultdict(list)
    group = 'default'
    for line in path.read_text().splitlines():
        if line.startswith('v '):
            pos.append([float(a) for a in line.split()[1:4]])
        elif line.startswith('vt '):
            uv.append([float(a) for a in line.split()[1:3]])
        elif line.startswith('g '):
            group = line.split()[1]
        elif line.startswith('f '):
            groups[group].append([[int(a)-1 for a in corner.split('/')[:2]]
                                  for corner in line.split()[1:]])
    return np.asarray(pos), np.asarray(uv), groups


@lru_cache(None)
def base():
    return read_obj(MH/'3dobjs/base.obj')


@lru_cache(220)
def target(name):
    path = MH/('targets/'+name+'.target')
    if not any(s.strip() and not s.startswith('#') for s in path.read_text().splitlines()):
        return np.empty(0, int), np.empty((0, 3))
    a = np.loadtxt(path, ndmin=2)
    return a[:,0].astype(int), a[:,1:]


def rot(axis, degrees):
    if isinstance(axis, str):
        return Rotation.from_euler(axis, degrees, degrees=True).as_matrix()
    unit = np.asarray(axis)/np.linalg.norm(axis)
    return Rotation.from_rotvec(unit*math.radians(degrees)).as_matrix()


def load(path):
    return json.loads(path.read_text())


def make_shapes(config):
    sex = config['sex']
    age = config.get('age', .15)
    extra = config.get('shape', {})
    muscle = config.get('muscle', 0.)
    weight = config.get('weight', 0.)
    result = defaultdict(float)
    for period, amount in [('young', 1-age), ('old', age)]:
        result[f'macrodetails/asian-{sex}-{period}'] += amount
        for adj, a in [('average', 1-abs(muscle)), ('max' if muscle>0 else 'min', abs(muscle))]:
            for bmi, b in [('average', 1-abs(weight)), ('max' if weight>0 else 'min', abs(weight))]:
                result[f'macrodetails/universal-{sex}-{period}-{adj}muscle-{bmi}weight'] += a*b*amount
    for name, val in extra.items():
        if '*' in name:
            for side, f in zip('lr', val if isinstance(val, tuple) else (val, val)):
                result[name.replace('*', side)] += f
        else:
            result[name] += val
    return {k:v for k,v in result.items() if abs(v)>1e-6}


class Adult:
    def __init__(self, config):
        self.config = config
        self.rules = make_shapes(config)
        pos, self.uv, self.groups = base()
        self.rest = pos.copy()
        for name, weight in self.rules.items():
            idx, delta = target(name)
            self.rest[idx] += weight*delta
        self.trunk = np.unique([x[0] for face in self.groups['body'] for x in face])
        self.scale = config['height']/np.ptp(self.rest[self.trunk,1])
        self.rest *= self.scale
        self.floor = self.rest[self.trunk,1].min()
        self.rest[:,1] -= self.floor
        skel = load(MH/'rigs/default.mhskel')
        w = load(MH/'rigs/default_weights.mhw')
        assert skel['license'] == w['license'] == 'CC0'
        self.bones = skel['bones']
        self.head = {}
        self.tail = {}
        for name, bone in self.bones.items():
            for attr, points in [('head', self.head), ('tail', self.tail)]:
                points[name] = self.rest[skel['joints'][bone[attr]]].mean(axis=0)
        self.weights = {}
        self.weight_sum = np.zeros(len(pos))
        for name, pairs in w['weights'].items():
            idx, weights = np.array(pairs).T
            idx = idx.astype(int)
            self.weights[name] = (idx, weights)
            self.weight_sum[idx] += weights
        self.transforms = {}
        self.posture({})

    def posture(self, rotations):
        """Local joint pivots in shaped rest space, with angles in degrees."""
        self.transforms.clear()

        def fk(name):
            if name is None:
                return np.eye(3), np.zeros(3)
            if name in self.transforms:
                return self.transforms[name]
            p, b = fk(self.bones[name]['parent'])
            pivot = self.head[name]
            a = p@rotations[name] if name in rotations else p
            shift = b + p@pivot - a@pivot
            self.transforms[name] = (a, shift)
            return a, shift
        for name in self.bones:
            fk(name)
        self.pose = self.deform(self.rest)
        return self

    def deform(self, coords):
        result = np.zeros_like(coords)
        for k,(idx,w) in self.weights.items():
            result[idx] += self.rigid(k, coords[idx])*w[:,None]
        valid = self.weight_sum > 1e-10
        result[valid] /= self.weight_sum[valid,None]
        result[~valid] = coords[~valid]
        return result

    def rigid(self, bone, coords):
        rotation, translation = self.transforms[bone]
        return np.asarray(coords)@rotation.T+translation

    def joint(self, bone):
        return self.rigid(bone, self.head[bone])

    def group_indices(self, label):
        return np.unique([v[0] for face in self.groups[label] for v in face])


if __name__ == '__main__':
    a = Adult(dict(height=1.77, sex='male'))
    for key in ['root','spine05','spine01','neck01','neck03','head','eye.L','jaw',
                'pelvis.L','upperleg01.L','lowerleg01.L','foot.L','toe1-1.L',
                'clavicle.L','shoulder01.L','upperarm01.L','upperarm02.L',
                'lowerarm01.L','lowerarm02.L','wrist.L','finger1-1.L','finger2-1.L',
                'finger3-1.L','finger4-1.L','finger5-1.L','finger2-3.L']:
        if key in a.head:
            print(f'{key:18} {a.bones[key]["parent"] or "":16}', np.round(a.head[key],3), np.round(a.tail[key],3))
    for k in ['body','helper-hair','helper-tights','helper-l-eye','helper-l-eyelashes-1','joint-l-upperlid']:
        idx = a.group_indices(k)
        pts = a.rest[idx]
        print(k,len(idx),np.round(pts.min(0),3),np.round(pts.max(0),3))
    print('dm to m',a.scale,'max deformation of rest',np.max(np.abs(a.pose-a.rest)))

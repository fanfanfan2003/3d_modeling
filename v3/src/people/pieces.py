"""Authoring primitives for clothed pedestrians and curved, tapered fibres."""
import json
import numpy as np
from pathlib import Path
from scipy.interpolate import CubicSpline


def unit(v):
    v = np.asarray(v)
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1.e-12)


def grid(n, m, close_u=True, close_v=False):
    """Quad indices joining n rows of m vertices."""
    idx = np.arange(n*m).reshape(n, m)
    if close_u:
        idx = np.concatenate([idx,idx[:,:1]], axis=1)
    if close_v:
        idx = np.concatenate([idx,idx[:1]], axis=0)
    return np.stack([idx[:-1,:-1], idx[:-1,1:], idx[1:,1:], idx[1:,:-1]], axis=2).reshape(-1, 4)


def tubes(points, radius, n=8, close=False):
    """Parallel transport frame for a wire, shoelace, or point-by-point rim."""
    p = np.asarray(points)
    if close:
        tangents = unit(np.roll(p,-1,axis=0)-np.roll(p,1,axis=0))
    else:
        tangents = unit(np.gradient(p,axis=0))
    t = tangents[0]
    up = unit(np.cross(t, np.eye(3)[np.argmin(np.abs(t))]))
    u = [up]
    for v in tangents[1:]:
        u.append(unit(u[-1] - np.dot(v,u[-1])*v))
    u = np.array(u)
    v = np.cross(tangents,u)
    theta = np.arange(n)*(2*np.pi/n)
    if close:
        twist = np.arctan2(np.dot(u[0],v[-1]), np.dot(u[0],u[-1]))
        theta = theta[None,:] + np.linspace(0,twist,len(p),endpoint=False)[:,None]
    q = u[:,None,:]*np.cos(theta)[...,None]+v[:,None,:]*np.sin(theta)[...,None]
    verts = p[:,None,:]+q*np.asarray(radius).reshape((-1,1,1))
    return verts.reshape(-1,3), grid(len(p), n, True, close)


def oval(pos, radii, n=20, m=10):
    x = np.linspace(-np.pi/2+.001, np.pi/2-.001, m)[:,None]
    y = np.arange(n)*2*np.pi/n
    p = np.stack([np.cos(x)*np.sin(y), np.sin(x)+y*0, np.cos(x)*np.cos(y)], axis=2)
    return p.reshape(-1,3)*radii+pos, grid(m,n)


def loft(*rows, closed=True):
    return np.vstack(rows), grid(len(rows), len(rows[0]), closed)


def smooth(points, count, close=False):
    a = np.asarray(points)
    if close:
        a = np.vstack((a,a[:1]))
    t = np.r_[0,np.cumsum(np.linalg.norm(np.diff(a,axis=0),axis=-1))]
    return CubicSpline(t, a, bc_type='periodic' if close else 'natural')(
        np.linspace(0, t[-1], count, endpoint=not close))


def enu(p):
    return p[..., [0,2,1]] * (1,-1,1)


class Pieces:
    def __init__(self, a):
        self.a = a
        self.data = {}
        self.info = []
        self.rng = np.random.default_rng(a.config['seed'])
        self.cameras = {}
        self.stats = {}

    def mesh(self, name, v, f, material, uv=None, color=None, level=1, solid=0,
             attributes=None, smooth_faces=True):
        i = str(len(self.info))
        v, f = np.asarray(v), np.asarray(f)
        if not len(f):
            return
        assert v.shape[1] == 3 and f.shape[1] in (3,4)
        idx, remap = np.unique(f.reshape(-1), return_inverse=True)
        assert np.isfinite(v[idx]).all()
        self.data['v'+i] = v[idx].astype('f')
        self.data['f'+i] = remap.reshape(f.shape).astype('i')
        if uv is not None:
            assert uv.shape[:2] == f.shape and np.isfinite(uv).all()
            self.data['u'+i] = uv.astype('f')
        if color is not None:
            self.data['c'+i] = np.asarray(color,dtype='f')[idx]
        attributes = attributes or {}
        for key, values in attributes.items():
            self.data[key+i] = np.asarray(values,dtype='f')[idx]
        self.info.append(dict(name=name, kind='mesh', material=material, level=level,
                              solid=solid, smooth=smooth_faces, attrs=list(attributes)))

    def multi(self, name, items, material, **kw):
        vertices, polygons = [], []
        n = 0
        for v, f in items:
            vertices.append(v)
            polygons.append(f+n)
            n += len(v)
        if n:
            self.mesh(name, np.vstack(vertices), np.vstack(polygons), material, **kw)

    def fibres(self, name, v, r, material):
        """Equal point count per bundle. Native Cycles hair curves, no polygon strips."""
        i = str(len(self.info))
        p = np.asarray(v, 'f')
        if len(p) == 0:
            return
        assert p.ndim == 3 and p.shape[2] == 3 and np.isfinite(p).all()
        self.data['v'+i] = p
        self.data['r'+i] = np.broadcast_to(np.asarray(r, 'f'),p.shape[:-1]).copy()
        self.info.append(dict(name=name, kind='curves', material=material))

    def save(self, path):
        ymin = min(v[...,1].min() for k,v in self.data.items() if k.startswith('v') and k[1:].isdigit())
        ymax = max(v[...,1].max() for k,v in self.data.items() if k.startswith('v') and k[1:].isdigit())
        soles = []
        for i, part in enumerate(self.info):
            v = self.data[f'v{i}']
            v[...,1] -= ymin
            self.data[f'v{i}'] = enu(v).astype('f')
            if '鞋底' in part['name']:
                soles.append(round(float(np.min(v[...,1]))*1000,2))
        self.stats.update(height=float(ymax-ymin), sole_clearance_mm=soles,
                          meshes=sum(1 for p in self.info if p['kind']=='mesh'),
                          strands=sum(len(self.data['v'+str(i)]) for i,p in enumerate(self.info)
                                      if p['kind']=='curves'),
                          quads=sum(len(arr) for k,arr in self.data.items()
                                    if k.startswith('f') and k[1:].isdigit()))
        for key, camera in self.cameras.items():
            p, q, *more = camera
            self.cameras[key] = [enu(np.asarray(x)-(0,ymin,0)).tolist() for x in (p,q)]+more
        meta = dict(parts=self.info, stats=self.stats, config=self.a.config,
                    morphs=self.a.rules, cameras=self.cameras)
        print(self.a.config['label'], self.stats)
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        self.data['meta'] = json.dumps(meta, ensure_ascii=False)
        np.savez_compressed(path, **self.data)

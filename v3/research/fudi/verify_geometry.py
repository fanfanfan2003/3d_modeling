"""Recheck photo controls, walking clearances and central sight lines.

Run at repository root, with the same PYTHONPATH as v3/src/detail.py.
Optional positional arguments are CPython geometry archives, e.g.
    python v3/research/fudi/verify_geometry.py work/v3/fudi/2025.npz
The default reports to the terminal. --save updates the CSVs in this folder.
"""
import argparse
import csv
import json
from pathlib import Path

import numpy as np
from shapely.geometry import LineString

from fudi_detail import CAMERAS, SPRING
from fudi_spring import RIDGE, offset, octagon, perimeter

OUT = Path(__file__).resolve().parent


def write(filename, headers, rows):
    with (OUT/filename).open('w', encoding='utf-8-sig') as fp:
        table = csv.writer(fp, lineterminator='\n')
        table.writerow(headers)
        table.writerows(rows)


def project(camera, pt):
    """Horizontal sensor model, local ENU, no correction for lens distortion."""
    p, q, lens, ratio = CAMERAS[camera]
    width = 3568 if camera == 'fudi_spring' else 960
    z = np.subtract(q, p)
    z /= np.linalg.norm(z)
    x = np.cross(z, [0, 0, 1])
    x /= np.linalg.norm(x)
    y = np.cross(x, z)
    xyz = (np.array(pt) + np.array([*SPRING, 0])-p) @ np.array([x, y, z]).T
    focal = width*lens/36
    return xyz[:2]/xyz[2] * np.array([focal, -focal]) + [width*.5, width/ratio*.5]


def controls(save):
    """Three sets of hand-read marks. These include fitted controls."""
    data = []

    def point(view, label, pt, u, v):
        uv = project(view, pt)
        d = np.linalg.norm(uv-[u, v])
        data.append([view, label, *pt, u, v, *np.round(uv, 1), round(d, 1)])

    def west(*args):
        point('fudi_spring', *args)

    west('文保碑面左上',(-2.733,.7655,1.598),1395,1188)
    west('文保碑面右上',(-2.733,-.5855,1.598),2082,1188)
    west('文保碑面左下',(-2.733,.7655,.704),1395,1641)
    west('文保碑面右下',(-2.733,-.5855,.704),2082,1641)
    west('文保碑台座左下',(-3.061,.899,.026),1304,2042)
    west('文保碑台座右下',(-3.061,-.719,.026),2167,2042)
    west('前排左柱心底',(-.034,4.062,.541),485,1526)
    west('前排右柱心底',(-.034,-3.924,.541),3038,1544)
    west('前排左柱心顶',(-.034,4.062,2.987),485,755)
    west('前排右柱心顶',(-.034,-3.924,2.987),3038,738)
    west('灯杆顶',(-1.75,1.575,4.319),1120,51)
    west('灯杆底',(-1.75,1.575,.017),1134,1850)
    west('灯罩上缘',(-1.236,1.009,3.658),1398,395)
    west('灯罩下缘',(-1.236,1.009,3.110),1398,606)
    west('屋脊左折角',RIDGE[1],560,535)
    west('屋脊左中折角',RIDGE[2],1394,665)
    west('屋脊右中折角',RIDGE[3],2184,665)
    west('屋脊右折角',RIDGE[4],3020,508)
    west('背景左楼右窗上口中梃',(13.30,8.175,10.055),847,209)
    west('背景左楼右窗上横梃',(13.30,8.175,8.255),847,421)
    west('背景左楼右窗下横梃',(13.30,8.175,7.604),847,496)
    west('外边带中线外缘',(-3.694,0,.021),1784,2185)
    west('外边带中线内缘',(-3.469,0,.021),1784,2128)
    centres = [(-.9,0,.434), (0,.9,.422), (.9,0,.44), (0,-.9,.411)]
    q03 = [(471,251), (588,292), (473,344), (355,292)]
    q06 = [(679,349), (265,349), (314,166), (598,161)]
    for label, (x,y,h), front, rear in zip('西北东南', centres, q03, q06):
        for view, coords in [('fudi_rims',front), ('fudi_stone',rear)]:
            point(view, label+'井圈顶心', (x,y,h+.136), *coords)
    for name in ('fudi_spring','fudi_rims','fudi_stone'):
        vals = np.array([r[-1] for r in data if r[0] == name])
        print(name, 'N', len(vals), 'median/max px', np.round([np.median(vals),vals.max()], 2))
    if save:
        write('reprojection.csv',
              ['镜头','控制点','局部东 m','局部北 m','局部高 m','实拍 u','实拍 v',
               '回投 u','回投 v','欧氏误差 px'], data)


def supplement(save):
    """Additional roof and ground observations. These do not alter the original 23."""
    rows = []
    def add(label, point, pixel, former=None):
        u,v = pixel
        img = project('fudi_spring', point)
        err = np.linalg.norm(img-[u,v])
        before = ''
        if former is not None:
            before = round(float(np.linalg.norm(project('fudi_spring',former)-[u,v])),1)
        rows.append([label,*np.round(point,4),u,v,*np.round(img,1),before,round(float(err),1)])
    for r, key, marks in ((3.692,'外沿',[(917,2185),(2527,2185)]),
                         (3.474,'内沿',[(1025,2128),(2420,2128)])):
        for i in (3,4):
            add('边带'+key+'左右'[i-3]+'折点',(*perimeter(r)[i],.021),
                marks[i-3],(*octagon(r)[i],.021))
    add('左山面屋脊端头',RIDGE[0],(55,304))
    add('右山面屋脊端头',RIDGE[-1],(3510,248))
    axis = [(-.42,4.92),(2.51,4.92),(6.025,2.285),(6.025,-2.285),(2.51,-4.92),(-.42,-4.92)]
    lip = offset(axis,-1.35)
    add('后段内檐左转角',(*lip[2],3.174),(1458,866))
    add('后段内檐右转角',(*lip[3],3.174),(2094,866))
    add('后檩下皮中心',(6.025,0,4.546-.238-.163),(1784,744),(6.025,0,4.546-.217-.142))
    add('侧灯短杆顶',(-1.761,1.658,1.017),(1096,1448))
    for row in rows:
        print(row[0],row[-2],'->',row[-1])
    if save:
        write('secondary-controls.csv',
              ['W补充点','局部东 m','局部北 m','局部高 m','实拍 u','实拍 v',
               '回投 u','回投 v','微调前误差 px（未调留空）','微调后误差 px'],rows)


def duplicate_test(archive, info):
    """Candidate hashes only. Verify every match against actual vertex triples."""
    count, total = 0,0
    for i, group in enumerate(info['groups']):
        if '圆雕' in group['name']:
            continue
        v, f = archive[f'v{i}'],archive[f'f{i}']
        bits = v.astype(np.float32).view(np.uint32).astype(np.uint64)
        hashes = (bits[:,0]*1972584913)^(bits[:,1]*84835571)^(bits[:,2]*77612529)
        ordered = np.sort(hashes[f],axis=1)
        keys = (ordered[:,0]*342541)^(ordered[:,1]*91890539)^(ordered[:,2]*21357223)
        order = np.argsort(keys)
        total += len(f)
        for j in np.flatnonzero(np.diff(keys[order])==0):
            a,b = v[f[order[j]]],v[f[order[j+1]]]
            if set(map(tuple,a))==set(map(tuple,b)):
                count += 1
    print(info['year'],'non-sculpture triangles',total,'exact duplicates within groups',count)


def intersects(eye, direction, low, high):
    inv = 1./np.where(abs(direction)>1.e-12, direction, 1.e-12)
    first, last = (low-eye)*inv, (high-eye)*inv
    near = np.minimum(first, last).max(axis=-1)
    far = np.maximum(first, last).min(axis=-1)
    return (far>.0148) & (near<=far+.0001)


def traces(eye, direction, tri):
    """Two-sided Möller-Trumbore intersection, metres beyond the 15 mm near clip."""
    a, b, c = tri.transpose([1,0,2])
    e, h = b-a, c-a
    cross = np.cross(direction, h)
    dot = np.sum(e*cross, axis=1)
    inv = 1./np.where(abs(dot)>1.e-11, dot, 1)
    sx = eye-a
    u = np.sum(sx*cross, axis=1)*inv
    q = np.cross(sx, e)
    v = np.sum(q*direction, axis=1)*inv
    t = np.sum(q*h, axis=1)*inv
    hit = (u>=-1.e-5)&(v>=-1.e-5)&(u+v<=1.00001)&(t>.015)&(abs(dot)>1.e-11)
    return np.where(hit, t, np.inf)


def keyframes(info):
    frames = dict(info['cameras'])
    frames.update({f'walk_{i:02d}':spec for i,spec in enumerate(info['paths']['fudi_walk'])})
    for name, (p,q,mm,*others) in frames.items():
        eye = np.array(p)
        d = np.subtract(q,p)
        length = np.linalg.norm(d)
        yield [name, eye, d/length, length, np.inf, '', '']


def sightlines(archive, info, save):
    rays = list(keyframes(info))
    for i, group in enumerate(info['groups']):
        v = archive[f'v{i}']
        a,b = v.min(0),v.max(0)
        probes = [r for r in rays if intersects(r[1], r[2], a, b)]
        if not probes:
            continue
        faces, m = archive[f'f{i}'], archive[f'm{i}']
        use = ~np.isin(m, [i for i,k in enumerate(group['kinds']) if k in ('glass','smoked')])
        tri = v[faces[use]]
        m = m[use]
        lo, hi = tri.min(1), tri.max(1)
        for r in probes:
            name, p, d, goal, best, hit, mat = r
            mask = intersects(p, d, lo, hi)
            if not mask.any():
                continue
            ts = traces(p, d, tri[mask])
            k = np.argmin(ts)
            if ts[k]<best:
                r[4:] = [float(ts[k]), group['name'], group['kinds'][int(m[mask][k])]]
    rows = []
    for name, p, d, goal, best, hit, mat in rays:
        rows.append([name, round(float(goal),4), round(best,4), hit, mat])
        print(*rows[-1])
    if save:
        write('rays-'+info['year']+'.csv',
              ['镜头','目标距离 m','中轴首次实体距离 m','构件组','材质'], rows)


def clearance(archive, info, save):
    """Additional plan check. Includes glazing. Tests triangle edges in a height band."""
    route = np.array([entry[0] for entry in info['paths']['fudi_walk']])
    print('route', info['year'], 'xy length', round(LineString(route).length,3), 'm')
    segments = [(p, q, LineString([p,q])) for p,q in zip(route, route[1:])]
    records = [[1.39, '1.39 或更大，超出检验带'] for _ in segments]
    for i, group in enumerate(info['groups']):
        v = archive[f'v{i}']
        if any(v[:,axis].min()>route[:,axis].max()+1.4 or
               v[:,axis].max()<route[:,axis].min()-1.4 for axis in range(2)):
            continue
        tri = v[archive[f'f{i}']]
        u, w = tri.min(axis=1), tri.max(axis=1)
        for k, (p,q,line) in enumerate(segments):
            mask = ((u[:,0]<max(p[0],q[0])+1.4)&(w[:,0]>min(p[0],q[0])-1.4)&
                    (u[:,1]<max(p[1],q[1])+1.4)&(w[:,1]>min(p[1],q[1])-1.4)&
                    (w[:,2]>.567)&(u[:,2]<2.428))
            for t in tri[mask]:
                edges = LineString([*t,t[0]])
                d = line.distance(edges)
                if d<records[k][0]:
                    records[k] = [d,group['name']]
    rows = []
    for k, ((p,q,line),(dist,obstacle)) in enumerate(zip(segments,records)):
        rows.append([k+1,*p.round(4),*q.round(4),round(dist,4),obstacle])
        print(k+1, round(dist,4), obstacle)
    if save:
        write('route-'+info['year']+'.csv',
              ['段序','x0','y0','z0','x1','y1','z1','最小平面边缘距离 m','最近构件组'], rows)


if __name__=='__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--save', action='store_true')
    cli.add_argument('archives', type=Path, nargs='*')
    args = cli.parse_args()
    controls(args.save)
    supplement(args.save)
    for filename in args.archives:
        with np.load(filename, allow_pickle=False) as archive:
            info = json.loads(str(archive['meta']))
            assert info['tile']=='fudi' and info['year'] in ('2017','2025')
            sightlines(archive, info, args.save)
            clearance(archive, info, args.save)
            duplicate_test(archive, info)

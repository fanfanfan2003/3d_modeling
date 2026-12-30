"""Intersections with a nominal ground plane. Internal fit diagnostics only."""
from math import sin, cos, radians
import numpy as np
import csv
from pathlib import Path

# Resize only for picking. EXIF not assumed. Match clock_west.
W, H = 1240,930
fx = W*29.167/36.
YAW,PITCH,ROLL = [radians(x) for x in (116.371,13.317,-.767)]
center = np.array([-22.419,3.537,1.828])
forward = np.array([sin(YAW)*cos(PITCH),cos(YAW)*cos(PITCH),sin(PITCH)])
right = np.array([cos(YAW),-sin(YAW),0])
up = np.cross(right,forward)
U = right*cos(ROLL)+up*sin(ROLL)
V = up*cos(ROLL)-right*sin(ROLL)


def ground(x,y,z=.03):
    r = forward+(x-W/2)*U/fx+(H/2-y)*V/fx
    if r[2]>=0:
        return [None,None,None]
    return center+(z-center[2])*r/r[2]


def screen(p):
    r = np.array(p)-center
    scale = fx/(forward@r)
    return W/2+scale*(U@r),H/2-scale*(V@r)


def vertical(x, base, top, z=.03):
    a,b,c = ground(x,base,z)
    dy = H/2-top
    v = np.array([a,b,0])-center
    return (dy*(forward@v)-fx*(V@v))/(fx*V[2]-dy*forward[2])


# px, bottom, top, ground, occlusion note. Bases of trees and cars include
# hidden contacts. Near-horizon inversions are very sensitive to base errors.
picks = [
    ('出租车后轮',211,911,848,-.06,'胎面'),
    ('出租车前轮',478,891,833,-.06,'胎面'),
    ('斑马线边缘',432,907,897,-.06,'可见端点'),
    ('树池主干',550,750,447,.03,'后有遮挡'),
    ('宣传站西南角',482,752,669,.03,'下段遮挡'),
    ('宣传站西北角',250,759,669,.03,'下段遮挡'),
    ('双旗灯杆甲',345,758,633,.03,'基座遮挡'),
    ('双旗灯杆乙',637,764,633,.03,'部分可见'),
    ('双旗灯杆丙',868,739,643,.03,'基座遮挡'),
    ('护栏广告左',470,772,738,.03,'落地'),
    ('护栏广告右',565,770,738,.03,'落地'),
    ('护栏端部',652,764,736,.03,'落地'),
    ('棕色隔离桩',625,777,747,.03,'落地'),
    ('双面灯箱',1022,741,602,.03,'基座遮挡'),
]


def main():
    path = Path(__file__).with_name('west-2017.csv')
    with path.open('w',newline='') as stream:
        out = csv.writer(stream)
        out.writerow(('名称','x_px','底部_y','上沿_y','假设基准_m','备注','E_m','N_m','顶点高程_m','底再下移3px偏差_m'))
        for marker,x,y,top,z,note in picks:
            pos = ground(x,y,z)
            err = np.linalg.norm(ground(x,y+3,z)-pos)
            data = (*pos[:2],vertical(x,y,top,z),err)
            out.writerow([marker,x,y,top,z,note,*[round(i,3) for i in data]])
    print(path.read_text())


if __name__=='__main__':
    main()

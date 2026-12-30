"""Backprojection in the clock_west frame. Pixel origin top left.
All ground measurements are relative to a model pavement and a fitted camera.
"""
import csv
from pathlib import Path
import sys
import numpy as np
from math import sin,cos,radians,atan2
BASE=Path(__file__).resolve().parent
ROOT=BASE.parents[2]
sys.path.insert(0,str(ROOT/'v3/src'))
from clock_detail import CAMERAS

EYE,TARGET,LENS,_,_,_,ROLL=CAMERAS['clock_west']
EYE=np.array(EYE)
Z=np.array([0.,0.,1.])
W,H=4032,3024
F=W*LENS/36
GROUND=-.063
D=np.subtract(TARGET,EYE)
D/=np.linalg.norm(D)
R=np.cross(D,Z)
R/=np.linalg.norm(R)
U=np.cross(R,D)
h=radians(ROLL)
B=np.stack([cos(h)*R+sin(h)*U,sin(h)*R-cos(h)*U,D])
PP=np.array([W/2,H/2])
def ray(uv):
    return np.r_[(np.asarray(uv)-PP)/F,1]@B
def at_height(uv,z=GROUND):
    v=ray(uv)
    return EYE+v*(z-EYE[2])/v[2]
def project(p):
    q=(np.asarray(p)-EYE)@B.T
    return PP+F*q[...,:2]/q[...,2:3]

def axle():
    rows=list(csv.DictReader((BASE.parent/'street/west-2017.csv').open()))
    a,b=[at_height(np.array([float(d['x_px']),float(d['底部_y'])])*W/1240) for d in rows[:2]]
    x=(b-a)/np.linalg.norm(a-b)
    y=np.cross(Z,x)
    center=(a+b)*.5+y*.813
    return center,atan2(x[1],x[0]),np.linalg.norm(a-b)
C,ANGLE,WB=axle()
M=np.array([[cos(ANGLE),sin(ANGLE),0],[-sin(ANGLE),cos(ANGLE),0],[0,0,1]])

def local(uv,y=-.841):
    v=ray(uv)@M.T
    p=(EYE-C)@M.T
    return p+v*(y-p[1])/v[1]
def world(p):
    return np.asarray(p)@M+C

def taxi_points():
    # Manual picks on an inspection crop of the CC BY-SA 4.0 photograph,
    # original pixels 290:1840, 2300:3000; displayed at 1250 pixels wide.
    picks=[
      ('后轮中心',327,455,-.813),('前轮中心',1022,407,-.813),
      ('后轮上沿',327,377,-.813),('前轮上沿',1022,330,-.813),
      ('后保险杠角',33,427,-.737),('后备箱顶角',85,261,-.722),
      ('尾灯右下',110,339,-.839),('油箱盖中心',275,314,-.843),
      ('后门下缘',442,443,-.832),('中柱脚',646,429,-.845),('前门右下',904,418,-.84),
      ('后门把',446,301,-.868),('前门把',697,296,-.868),
      ('车尾折线',130,341,-.846),('发动机舱折线',1165,312,-.8),
      ('后三角窗下角',320,255,-.792),('后三角窗上角',441,167,-.654),('后三角窗下缘',386,279,-.79),
      ('后窗下角',413,279,-.788),('后窗上角',461,169,-.653),
      ('中柱左上',638,162,-.661),('中柱左下',637,272,-.797),
      ('中柱右上',665,161,-.661),('中柱右下',666,274,-.797),
      ('前窗上角',765,171,-.66),('前窗下角',865,265,-.793),
      ('后窗玻璃底',208,239,-.683),('后窗玻璃顶',398,151,-.636),
      ('前风挡底',933,248,-.71),('前风挡顶',781,155,-.643),
      ('车顶后沿',438,137,-.544),('车顶前沿',737,142,-.55),
      ('顶灯盒左底',477,132,-.314),('顶灯盒左顶',509,44,-.237),
      ('顶灯盒右顶',705,48,-.237),('顶灯盒右底',735,133,-.314),
      ('前灯上边',1189,300,-.65),('前保险杠角',1219,363,-.628),
      ('叫车热线',542,332,-.848),('个体出租',790,328,-.851),
      ('右后视镜',875,251,-.992)]
    for name,u,v,t in picks:
        uv=np.rint(np.array([u,v])*1550/1250+[290,2300]).astype(int)
        yield name,uv,local(uv,t)
if __name__=='__main__':
    print('Centre',np.round(C,4),'rotation',np.round(ANGLE,6),'WB',np.round(WB,4),file=sys.stderr)
    out=csv.writer(sys.stdout,lineterminator='\n')
    out.writerow(['point','u4032','v3024','x_forward','y_left_assumed','z_above_road'])
    for name,uv,p in taxi_points():
        out.writerow([name,*uv,*p.round(3)])

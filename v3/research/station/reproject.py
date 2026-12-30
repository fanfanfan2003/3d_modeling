"""Check nominal entrance measurements against the exported scene cameras."""
import csv
from math import cos,sin
from pathlib import Path
import numpy as np
import sys
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'src'))
from station_detail import EXITS,FRONT,CAMERAS

def reproject(row):
    no=int(row['exit'])
    _,x,y,angle,z=EXITS[no-1]
    dx=float(row['x_meter'])
    dy=float(row['depth_from_first_riser'])+FRONT
    dz=float(row['height_from_forecourt'])
    X=np.array([x+dx*cos(angle)-dy*sin(angle),y+dx*sin(angle)+dy*cos(angle),z+dz])
    eye,target,lens,_,_,_,angle=CAMERAS['station' if no==2 else 'exit'+str(no)]
    forward=np.subtract(target,eye)
    forward/=np.linalg.norm(forward)
    right=np.cross(forward,[0,0,1])
    right/=np.linalg.norm(right)
    up=np.cross(right,forward)
    d=X-eye
    k=4096*lens/36/np.dot(forward,d)
    du,dv=k*np.dot(right,d),-k*np.dot(up,d)
    angle=np.deg2rad(angle)
    return np.array([2048+du*cos(angle)-dv*sin(angle),1536+du*sin(angle)+dv*cos(angle)])

if __name__=='__main__':
    print('Error in the 4096 x 3072 camera grid. Control points used to fit the scene.')
    with Path(__file__).with_name('controls.csv').open() as src:
        records=list(csv.DictReader(src))
    for n in ['1','2','3','all']:
        delta=[]
        for row in records:
            if n not in ['all',row['exit']]:continue
            uv=np.array([float(row[k]) for k in ('u4096','v3072')])
            delta.append(np.linalg.norm(uv-reproject(row)))
        print(n,'points',len(delta),'median, rms, max (px)',
              np.round([np.median(delta),np.sqrt(np.mean(np.square(delta))),max(delta)],2))

"""Sample the proposed station walkthrough, its foot clearance and centre sightline.
This checks the local tile in isolation with linear interpolation. Units are metres.
"""
from pathlib import Path
import sys,json,math
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'src'))
from station_detail import PATHS
from verify import prepare

def central(data):
    surfaces=[]
    for i,group in enumerate(json.loads(str(data['meta']))['groups']):
        tri=data['v'+str(i)][data['f'+str(i)]]
        mins,maxs=tri.min(axis=1),tri.max(axis=1)
        keep=(maxs[:,0]>5)&(mins[:,0]<21)&(maxs[:,1]>-45)&(mins[:,1]<-7)
        surfaces.append(tri[keep])
    tri=np.concatenate(surfaces).astype('f8')
    mins,maxs=tri.min(axis=1),tri.max(axis=1)
    def sight(eye,goal):
        vec=goal-eye
        vec/=np.linalg.norm(vec)
        end=eye+vec*4.
        keep=((mins<=np.maximum(eye,end))&(maxs>=np.minimum(eye,end))).all(axis=1)
        t=tri[keep]
        a=t[:,0];u=t[:,1]-a;v=t[:,2]-a
        dot=lambda a,b:np.sum(a*b,axis=-1)
        p=np.cross(vec,v)
        det=dot(u,p)
        inv=1./np.where(np.abs(det)>1.e-10,det,np.inf)
        disp=eye-a
        r=dot(disp,p)*inv
        q=np.cross(disp,u)
        s=dot(vec,q)*inv
        d=dot(v,q)*inv
        hit=d[(r>=0)&(s>=0)&(r+s<=1)&(d>1.e-6)]
        return float(np.min(hit,initial=4.))
    return sight

def main(path):
    data=np.load(path)
    height,_=prepare(data)
    sight=central(data)
    poses=PATHS['station_walk']
    summary=[]
    total=0.
    for index,(a,b) in enumerate(zip(poses,poses[1:])):
        pa,pb=np.array(a[0]),np.array(b[0])
        dist=np.linalg.norm(pb-pa)
        total+=dist
        samples=max(12,math.ceil(dist/.085))
        obs=[]
        for t in np.linspace(0,1,samples+1):
            eye=pa+(pb-pa)*t
            goal=np.array(a[1])*(1-t)+np.array(b[1])*t
            z,_=height(*eye[:2])
            below=np.max(z[z<eye[2]],initial=-99)
            above=np.min(z[z>eye[2]],initial=99)
            obs.append([eye[2]-below,above-eye[2],sight(eye,goal)])
        walking,room,forward=np.array(obs).T
        summary.append((index+1,dist,len(obs),min(walking),max(walking),min(room),min(forward)))
    print('leg, distance, samples, eye height min/max, overhead from eye, sight capped at 4m')
    for row in summary:print(*np.round(row,3))
    print('path length',round(total,3),'sample count',sum(x[2] for x in summary))
    assert all(x[3]>1.26 and x[4]<1.96 and x[5]>.40 and x[6]>1.35 for x in summary)
if __name__=='__main__':
    main(Path(sys.argv[1]) if len(sys.argv)>1 else Path('work/v3/station/2025.npz'))

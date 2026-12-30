"""Post-construction tests. Run from repository root after generating both park NPZ files."""
from pathlib import Path
import sys
import csv
import json
import math
import numpy as np
from PIL import Image, ImageOps

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
WORK=ROOT/'work/v3/park'
sys.path.insert(0,str(ROOT/'v3/src'))
from park_detail import PATHS,CAMERAS,world


def write(name,head,rows):
    with open(HERE/name,'w',encoding='utf-8-sig') as f:
        w=csv.writer(f)
        w.writerow(head.split())
        w.writerows(rows)


def project():
    # Coordinates on the built model, sampled on the visible face of each member.
    landmark={}
    for i,s in zip('WE',(-1,1)):
        for label,p in [
            ('wall_S'+i,(s*11.5,-3.15,0)),('wall_S'+i+'0',(s*2.295,-3.15,0)),
            ('eave_'+i,(s*11.52,-3.93,3.719)),('ridge_'+i,(s*11.54,0,6.564)),
            ('strip_foot_'+i,(s*2.425,-3.299,.14)),('strip_head_'+i,(s*2.425,-3.299,2.78)),
            ('foot_'+i,(s*2.425,-3.15,0)),('wing_foot_'+i,(s*6.97,-3.15,0)),
            ('sill_'+i,(s*6.97,-3.15,1.06)),('plaque_T'+i,(s*.32,-3.6244,3.73)),
            ('plaque_B'+i,(s*.32,-3.3556,2.89)),('beam_'+i,(s*2.295,-3.234,3.098)),
            ('beam_back_'+i,(s*2.295,3.066,3.098)),('back_'+i,(s*2.295,3.15,0)),
            ('joint_'+i,(s*2.295,0,0))]:
            landmark[label]=p
        for side,y in (('',-2.26),('2',-.74)):
            landmark['inner_L'+i+side]=(s*2.238,y,1.445)
            landmark['inner_U'+i+side]=(s*2.238,y,2.305)
    landmark['eave_NE']=(11.52,3.93,3.719)
    wanted={'P02':('park_front',1280,850),'P05':('park_walk',750,1000),
            'P06':('park_side',1280,960),'P26':('park_lantern',563,1000)}
    out=[]
    for row in csv.DictReader(open(HERE/'landmarks.csv',encoding='utf-8-sig')):
        photo,label=row['照片'],row['构件']
        u,v=[float(row['像素'+c]) for c in 'uv']
        key,w,h=wanted[photo]
        eye,target,lens,aspect=CAMERAS[key]
        f=lens*w/36
        sight=np.subtract(target,eye)
        sight/=np.linalg.norm(sight)
        right=np.cross(sight,[0,0,1])
        right/=np.linalg.norm(right)
        up=np.cross(right,sight)
        delta=np.subtract(world(landmark[label]),eye)
        depth=delta @ sight
        i=w/2+f*(delta @ right)/depth
        j=h/2-f*(delta @ up)/depth
        out.append([photo,key,label,int(u),int(v),round(i,2),round(j,2),round(np.hypot(i-u,j-v),2)])
    write('model_projection.csv','原片 相机 物标 目标u 目标v 模型u 模型v 回投偏距px',out)
    for k in wanted:
        data=np.asarray([r[-1] for r in out if r[0]==k])
        print(k,'px',len(data),np.round([np.median(data),np.sqrt(np.mean(data**2)),np.max(data)],2))


def sample(trajectory):
    # Evaluate linear and Catmull-Rom interpolants separately at 32 steps per span.
    a=np.array([p for p,q,f in trajectory])
    q=np.array([q for p,q,f in trajectory])
    m=len(a)-1
    for kind in ['linear','catmull']:
        for i in range(32*m+1):
            j=min(i//32,m-1)
            t=i/32-j
            def interpolate(p):
                if kind=='linear':
                    return p[j]+(p[j+1]-p[j])*t
                b,u,v,c=p[max(0,j-1)],p[j],p[j+1],p[min(m,j+2)]
                return u+.5*t*((v-b)+t*((2*b-5*u+4*v-c)+t*(3*u-3*v+c-b)))
            yield kind,i,interpolate(a),interpolate(q)


def collision(year):
    data=np.load(WORK/f'{year}.npz')
    meta=json.loads(str(data['meta']))
    mins,maxs,names=[],[],[]
    for i,group in enumerate(meta['groups']):
        v,f=data[f'v{i}'],data[f'f{i}']
        assert np.isfinite(v).all() and f.max()<len(v)
        tri=v[f]
        mi=tri.min(axis=1)
        ma=tri.max(axis=1)
        # Standing torso excludes shoe/step contact. Bound height from street datum.
        mask=(ma[:,2]>.88)&(mi[:,2]<2.76)
        if mask.any():
            mins.append(mi[mask])
            maxs.append(ma[mask])
            names.extend([group['name']]*int(mask.sum()))
    mins=np.concatenate(mins)
    maxs=np.concatenate(maxs)
    labels=np.array(names)
    out=[]
    for key,trajectory in PATHS.items():
        p=np.array([q[0] for q in trajectory])
        near=np.all(mins[:,:2]<p.max(axis=0)[:2]+2.7,axis=1)&np.all(maxs[:,:2]>p.min(axis=0)[:2]-2.7,axis=1)
        lo,hi=mins[near],maxs[near]
        lab=labels[near]
        travel=np.linalg.norm(np.diff(p,axis=0),axis=1).sum()
        for kind in ('linear','catmull'):
            d=[]
            ys=[]
            for k,i,eye,target in sample(trajectory):
                if k!=kind:
                    continue
                # Conservative per-triangle axis-aligned box distance in plan.
                use=(hi[:,2]>eye[2]-1.22)&(lo[:,2]<eye[2]+.23)
                delta=np.maximum(0,np.maximum(lo[:,:2]-eye[:2],eye[:2]-hi[:,:2]))
                dist=(delta**2).sum(axis=1)
                dist[~use]=100
                nearest=dist.argmin()
                d.append((math.sqrt(dist[nearest]),i,lab[nearest]))
                vx,vy,vz=target-eye
                ys.append(math.atan2(vx,vy))
            near,i,label=min(d)
            maxyaw=np.max(abs(np.diff(np.unwrap(ys))))*180/math.pi
            result=[year,key,kind,len(d),round(travel,3),round(1000*near),round(1000*near-250),
                    i,label,round(maxyaw,3)]
            print(*result)
            out.append(result)
    return out


if __name__=='__main__':
    project()
    write('routes.csv','期别 路线 插值 样本数 关键点折线长m 最小平面距离mm 半径250余量mm 最近样本 最近构件 最大相邻偏航度',
          collision('2017')+collision('2025'))

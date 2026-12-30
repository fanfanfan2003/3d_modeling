"""Measure the geometric silhouette at hand-picked visible scan lines.
Use a sculpture or fudi .npz built by v3/src/detail.py. No image is traced
into the project. The row/column boundary observations live in contours.csv.
"""
import csv,json,sys
from pathlib import Path
import numpy as np
BASE=Path(__file__).resolve().parent
ROOT=BASE.parents[2]
sys.path.insert(0,str(ROOT/'v3/src'))
from geometry import project, SPRING

def edge(points,faces,side,row):
    if side=='top':return points[:,1].min()
    if side=='bottom':return points[:,1].max()
    y=points[:,1]
    active=faces[(y[faces].min(1)<=row)&(y[faces].max(1)>row)]
    if not len(active):return np.nan
    p=points[active.ravel()]
    q=points[np.roll(active,1,1).ravel()]
    choose=(p[:,1]<=row)&(q[:,1]>row)
    a,b=p[choose],q[choose]
    x=a[:,0]+(b[:,0]-a[:,0])*(row-a[:,1])/(b[:,1]-a[:,1])
    return x.min() if side=='left' else x.max()

def check(source,world=True):
    data=np.load(source)
    info=json.loads(str(data['meta']))
    names={r['name'].replace(' · 圆雕','').split(' · ')[-1]:i for i,r in enumerate(info['groups'])}
    with (BASE/'contours.csv').open() as stream:
        rows=list(csv.DictReader(stream))
    cached={}
    projected=[]
    for d in rows:
        key=d['view'],d['group']
        if key not in cached:
            i=names[key[1]]
            v=data['v'+str(i)].astype(float)
            if world:v-=np.r_[SPRING[:2],0]
            cached[key]=project(key[0],v),data['f'+str(i)]
        u=edge(*cached[key],d['edge'],float(d['row_px'] or 0))
        projected.append(round(float(u),2))
    return rows,projected

def describe(rows,fit):
    for view in ['W','Q03','Q06']:
        diffs=[u-float(d['observed_px']) for d,u in zip(rows,fit) if d['view']==view]
        vals=np.abs(diffs)
        print(view,'valid',np.isfinite(vals).sum(),'of',len(vals),'median / rms / max (px)',
              np.round([np.nanmedian(vals),np.sqrt(np.nanmean(vals**2)),np.nanmax(vals)],2))

if __name__=='__main__':
    src=Path(sys.argv[1]) if len(sys.argv)>1 else ROOT/'work/v3/sculpture/2017.npz'
    rows,fit=check(src)
    describe(rows,fit)
    if len(sys.argv)>2:
        with Path(sys.argv[2]).open('w') as dest:
            out=csv.writer(dest,lineterminator='\n')
            out.writerow([*rows[0].keys(),'model_px','model_minus_photo_px'])
            for d,u in zip(rows,fit):out.writerow([*d.values(),u,round(u-float(d['observed_px']),2)])

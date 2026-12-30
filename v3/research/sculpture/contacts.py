"""Near-field numerical checks on an exported, world-coordinate .npz tile.
Distances check the mesh only; contacts can include intentional intersections.
The vertex-to-triangle calculation is a sampled upper bound on separation.
"""
from pathlib import Path
import sys,json
import numpy as np
from scipy.spatial import cKDTree
BASE=Path(__file__).resolve().parent
ROOT=BASE.parents[2]
sys.path.insert(0,str(ROOT/'v3/src'))
from sculpture_poses import POSES,YOKE,PICKUP
from fudi import SPRING

def norm2(a):
    return np.sum(a*a,axis=-1)

def dot(a,b):
    return np.sum(a*b,axis=-1)

def point_triangles(p,t):
    # Barycentric minimum if the projection is inside; otherwise use the sides.
    a,b,c=np.moveaxis(t,-2,0)
    u,v,w=b-a,c-a,p-a
    uu,uv,vv,uw,vw=dot(u,u),dot(u,v),dot(v,v),dot(u,w),dot(v,w)
    det=np.maximum(uu*vv-uv**2,1.e-24)
    i=(uw*vv-vw*uv)/det
    j=(vw*uu-uw*uv)/det
    ds=norm2(w-u*i[...,None]-v*j[...,None])
    ds[(i<0)|(j<0)|(i+j>1)]=np.inf
    for x,y in [(a,b),(b,c),(c,a)]:
        d=y-x
        f=np.clip(dot(p-x,d)/np.maximum(norm2(d),1.e-24),0.,1.)
        ds=np.minimum(ds,norm2(p-(x+f[...,None]*d)))
    return np.sqrt(ds)

def gap(v,t,target,radius):
    # Vertex probes are restricted to the intended joint. A candidate set of
    # nearest triangle centroids avoids testing unrelated surfaces.
    q=v[norm2(v-target)<radius**2]
    a=t[norm2(t.mean(1)-target)<(radius+.08)**2]
    if not len(q) or not len(a):return np.nan
    idx=cKDTree(a.mean(1)).query(q,k=min(12,len(a)))[1]
    return point_triangles(q[:,None,:],a[idx]).min()

def results(src):
    data=np.load(src)
    meta=json.loads(str(data['meta']))
    meshes={}
    for i,item in enumerate(meta['groups']):
        key=item['name'].replace(' · 圆雕','').split(' · ')[-1]
        if key not in {'挑夫','汲水者','浣衣者','童子','木桶与扁担','汲水桶和短绳',
                       '矮凳和搓衣板','浸湿的衣料','浣衣盆'}:continue
        pts=data['v'+str(i)].astype(float)-np.r_[SPRING[:2],0.]
        f=data['f'+str(i)]
        meshes[key]=pts,pts[f]
    for pose in POSES:
        v,_=meshes[pose.label]
        for side,ankle in zip(('左','右'),pose.ankles):
            near=v[norm2(v[:,:2]-ankle[:2])<.16**2]

            # Outer stone apron lies 2 mm lower than the inner pavers.
            outer=np.maximum(abs(near[:,:2]).max(1),abs(near[:,:2]).sum(1)/np.sqrt(2))
            datum=.026 if pose.label=='挑夫' else np.where(outer>1.59,.134,.136)
            yield pose.label+side+'足底',(near[:,2]-datum).min()
    for key,datum in [('木桶与扁担',.026),('汲水桶和短绳',.136),('浣衣盆',.136),('矮凳和搓衣板',.134)]:
        yield key+'底部',meshes[key][0][:,2].min()-datum
    for label,who,prop,pivot,r in [
        ('挑夫右手握桶','挑夫','木桶与扁担',PICKUP,.072),
        ('挑夫左手握担','挑夫','木桶与扁担',YOKE,.072),
        ('挑夫后背与扁担','挑夫','木桶与扁担',(-2.145,-1.684,1.125),.096),
        ('汲水者左手与绳','汲水者','汲水桶和短绳',POSES[1].hands[0].pivot,.05),
        ('汲水者右手与绳','汲水者','汲水桶和短绳',POSES[1].hands[1].pivot,.05),
        ('浣衣者左手与衣料','浣衣者','浸湿的衣料',POSES[2].hands[0].pivot,.071),
        ('浣衣者右手与衣料','浣衣者','浸湿的衣料',POSES[2].hands[1].pivot,.072),
        ('浣衣者坐面与凳','浣衣者','矮凳和搓衣板',(1.38,1.215,.468),.131),
        ('衣料与搓衣板','浸湿的衣料','矮凳和搓衣板',(.929,1.015,.385),.123)]:
        a,b=meshes[who],meshes[prop]
        yield label,min(gap(a[0],b[1],pivot,r),gap(b[0],a[1],pivot,r))

if __name__=='__main__':
    src=Path(sys.argv[1]) if len(sys.argv)>1 else ROOT/'work/v3/sculpture/2017.npz'
    print('test,distance_mm')
    for name,d in results(src):print(f'{name},{d*1000:.3f}')

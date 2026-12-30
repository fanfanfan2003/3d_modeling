"""Numerically sample walking surfaces in the exported station tile.
Run from repo root with Python and NumPy. See README.md. These are virtual paths.
"""
from pathlib import Path
import sys, json, math
import numpy as np

def prepare(data):
    seen = []
    labels = [v['name'] for v in json.loads(str(data['meta']))['groups']]
    gids = []
    for i in range(len(labels)):
        tri = data['v'+str(i)][data['f'+str(i)]].astype(float)
        keep = abs(np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0])[:,2]) > 1.e-9
        seen.append(tri[keep])
        gids.append(np.full(keep.sum(),i))
    T = np.concatenate(seen); G = np.concatenate(gids)
    low = T.min(axis=1); high = T.max(axis=1)
    buckets = {}
    def rays(x,y):
        key = math.floor(x), math.floor(y)
        if key not in buckets:
            a,b = key
            buckets[key] = np.flatnonzero((high[:,0]>=a)&(low[:,0]<=a+1)&(high[:,1]>=b)&(low[:,1]<=b+1))
        idx = buckets[key]
        origin = T[idx,0]
        u,v = T[idx,1]-origin,T[idx,2]-origin
        dx,dy = x-origin[:,0],y-origin[:,1]
        det = u[:,0]*v[:,1]-u[:,1]*v[:,0]
        r = (dx*v[:,1]-dy*v[:,0])/det
        s = (dy*u[:,0]-dx*u[:,1])/det
        ok = (r>=-1.e-6)&(s>=-1.e-6)&(r+s<=1.000001)
        heights = (origin[:,2]+r*u[:,2]+s*v[:,2])[ok]
        return heights,G[idx][ok]
    return rays,labels

def tracks():
    floor = -5.8
    sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'src'))
    from station_detail import EXITS
    for no,x,y,angle,datum in EXITS:
        def xy(u,v):
            c,s=math.cos(angle), math.sin(angle)
            return x+c*u-s*v,y+s*u+c*v
        k = -1 if no==2 else 1
        upper = datum+.45
        for dx in [-.295,0.,.295]:
            for i in range(3):
                yield 'portal',*xy(dx,-10.25+i*.306),datum+.15*(i+1)
            for w in np.linspace(-9.5,-3.25,20):
                yield 'landing',*xy(-k*2.026+dx,w),upper
            for i in range(3):
                for j in range(13):
                    pos = -3.118+i*5.595+(j+.5)*.315
                    yield 'stairs',*xy(-k*2.026+dx,pos),upper-(i*14+j+1)*(upper-floor)/42
                for t in [.12,.30,.57,.73,1.07,1.31]:
                    pos = -3.118+i*5.595+4.095+t
                    yield 'stairs',*xy(-k*2.026+dx,pos),upper-(i+1)*(upper-floor)/3
            for c in [.361,2.218]:
                for j in range(-6,39):
                    yp = -1.727+(j+.5)*.342
                    zp = upper-min(32,max(0,j+1))*(upper-floor)/32
                    yield 'escalators',*xy(k*c+dx,yp),zp
        for w in np.arange(12.31,16.3,.09):
            yield 'junction',*xy(-k*2.026,w),floor
    for a,b,y in [(-43,18,-11.635),(-7,21,89.135)]:
        for x in np.arange(a,b,.125):
            yield 'corridor',x,y,floor
    for y in np.arange(-11.635,89.135,.125):
        yield 'hall',-7.,y,floor

def main(filename):
    rays,groups = prepare(np.load(filename))
    samples={}; failures=[]
    for label,x,y,z in tracks():
        hits,gid=rays(x,y)
        gaps=hits-z
        near=min(np.abs(gaps),default=np.inf)
        above=gaps>.043
        clearance=min(gaps[above],default=99.)
        samples.setdefault(label,[]).append([near,clearance])
        if near>.036 or clearance<2.10:
            i=gid[above][np.argmin(gaps[above])] if np.any(above) else None
            failures.append((label,tuple(round(float(t),3) for t in (x,y,z,near,clearance)),
                             groups[i] if i is not None else 'missing'))
    print('sampled paths, samples, worst distance to mesh (m), minimum headroom (m)')
    for k,r in samples.items():
        a,b=np.array(r).T
        print(k,len(a),round(max(a),4),'open' if min(b)>98 else round(min(b),3))
    print('Total',sum(map(len,samples.values())),'issues',len(failures))
    for row in failures[:20]:print(row)
    if failures:raise SystemExit(1)
if __name__=='__main__':
    main(Path(sys.argv[1]) if len(sys.argv)>1 else Path('work/v3/station/2025.npz'))

"""Control the time-specific signs and check the final metre coordinates at float32 precision."""
import numpy as np
from mesh import Mesh
from epoch import OLD

class Scene(Mesh):
    def __init__(self):
        super().__init__()
        self.labels=set()

    def text(self,s,*args,**kwargs):
        if s:self.labels.add(s)
        super().text(s,*args,**kwargs)

    def check(self,full):
        dropped=0
        for pts,faces,colors in self.groups.values():
            if not faces:continue
            pos=np.asarray(pts,dtype='<f')
            tri=np.asarray(faces,dtype='<u4')
            p,q,r=pos[tri[:,0]],pos[tri[:,1]],pos[tri[:,2]]
            normal=np.cross(q-p,r-p)
            keep=np.einsum('ij,ij->i',normal,normal)>1e-16
            if not np.all(keep):
                dropped+=int((~keep).sum())
                faces[:]=[f for f,ok in zip(faces,keep) if ok]
        period_17={'易居房产','IWC','Cartier','无偿献血','屈臣氏'}
        period_25={'艺风书房','京东奥莱','苏宁易购  Pro','中山公园站','S1','瑞幸咖啡'}
        if full:
            wanted,other=(period_17,period_25) if OLD else (period_25,period_17)
            assert not wanted-self.labels,wanted-self.labels
            assert not other&self.labels,other&self.labels
        return dict(triangles=sum(len(f) for v,f,c in self.groups.values()),filtered_small=dropped,
                    labels=sorted(self.labels))

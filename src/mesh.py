"""Lightweight metric mesh writer. Local ENU coordinates become glTF Y-up on export."""
from math import sin,cos,tau,sqrt
from contextlib import contextmanager
from functools import lru_cache
import json,struct,os
import numpy as np
import mapbox_earcut as ear
from shapely.geometry import Polygon
from shapely import make_valid
from fontTools.ttLib import TTFont
from fontTools.pens.basePen import BasePen

def triangles(poly):
    if poly.is_empty: return
    if poly.geom_type!='Polygon':
        for part in getattr(poly,'geoms',[]): yield from triangles(part)
        return
    rings=[list(r.coords)[:-1] for r in [poly.exterior,*poly.interiors]]
    pts=sum(rings,[])
    inds=ear.triangulate_float64(np.array(pts),np.cumsum([len(r) for r in rings],dtype=np.uint32))
    for i,j,k in inds.reshape(-1,3):yield pts[i],pts[j],pts[k]

class Pen(BasePen):
    def _moveTo(self,p):self.pts=[p]
    def _lineTo(self,p):self.pts.append(p)
    def _curveToOne(self,b,c,d):
        a=self.pts[-1]
        for t in (.33,.67,1):
            u=1-t
            self.pts.append(tuple(u**3*i+3*u*u*t*j+3*u*t*t*k+t**3*l for i,j,k,l in zip(a,b,c,d)))
    def _closePath(self):
        if len(self.pts)>2:self.shape=self.shape.symmetric_difference(make_valid(Polygon(self.pts)).buffer(0))

@lru_cache(None)
def glyph(ch):
    global font
    if 'font' not in globals():
        font=TTFont(os.getenv('CJK_FONT','/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'),fontNumber=2)
    gs=font.getGlyphSet()
    p=Pen(gs);p.shape=Polygon()
    gs[font.getBestCmap().get(ord(ch),'.notdef')].draw(p)
    return list(triangles(p.shape.simplify(5)))

@lru_cache(None)
def ring(n):return [(cos(tau*i/n),sin(tau*i/n)) for i in range(n)]

class Mesh:
    def __init__(self):
        self.t=(0,0,0,1,0)
        self.groups={}
        self.group('地块')
    def group(self,name):
        self.v,self.f,self.c=self.groups.setdefault(name,([],[],[]))
    @contextmanager
    def at(self,x,y,z=0,a=0):
        save=self.t
        u,v,w,c,s=save
        self.t=(u+x*c-y*s,v+x*s+y*c,w+z,c*cos(a)-s*sin(a),s*cos(a)+c*sin(a))
        try:yield
        finally:self.t=save
    def geom(self,pts,faces,color):
        u,v,w,c,s=self.t
        base=len(self.v)
        self.v.extend((u+x*c-y*s,w+z,-v-x*s-y*c) for x,y,z in pts)
        self.c.extend([color]*len(pts))
        for f in faces:
            for j in range(1,len(f)-1): self.f.append((base+f[0],base+f[j],base+f[j+1]))
    def face(self,pts,c):
        pts=list(pts)
        self.geom(pts,[range(len(pts))],c)
    def box(self,x,y,z,w,d,h,c,a=0):
        ca,sa=cos(a)*w/2,sin(a)*w/2
        cb,sb=cos(a)*d/2,sin(a)*d/2
        self.geom([(x+i*ca-j*sb,y+i*sa+j*cb,z+k*h/2) for k in (-1,1) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))],
            [(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],c)
    def tube(self,pts,n,c):
        self.geom(pts,[list(reversed(range(n))),range(n,n*2)]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)],c)
    def cyl(self,x,y,z,r,h,c,n=12,rt=None):
        self.tube([(x+i*rad,y+j*rad,z+off) for rad,off in [(r,-h/2),(r if rt is None else rt,h/2)] for i,j in ring(n)],n,c)
    def beam(self,p1,p2,r,c,n=8):
        x,y,z=[b-a for a,b in zip(p1,p2)]
        l=sqrt(x*x+y*y+z*z)
        if l<1e-6:return
        m=sqrt(x*x+y*y)
        u,v=(-y/m,x/m) if m>1e-8 else (1,0)
        self.tube([(a+r*(i*u-j*v*z/l),b+r*(i*v+j*u*z/l),d+r*j*(v*x-u*y)/l) for a,b,d in (p1,p2) for i,j in ring(n)],n,c)
    def ball(self,x,y,z,rx,ry,rz,c,n=8):
        rows=[(-.68,.71),(0,1),(.69,.73)]
        pts=[(x+rx*i*f,y+ry*j*f,z+rz*h) for h,f in rows for i,j in ring(n)]+[(x,y,z-rz),(x,y,z+rz)]
        faces=[]
        for i in range(n):
            j=(i+1)%n
            faces.extend([(3*n,j,i),(i,j,j+n,i+n),(i+n,j+n,j+2*n,i+2*n),(i+2*n,j+2*n,3*n+1)])
        self.geom(pts,faces,c)
    def text(self,s,x,y,z,w,h,c):
        if not s:return
        dx=w/len(s)
        for i,ch in enumerate(s):
            for tri in glyph(ch):
                self.face([(x+(i+u/1000)*dx-w/2,y,z+(v/1000-.38)*h) for u,v in tri],c)
    def paving(self,poly,z,c):
        for tri in triangles(poly):self.face([(x,y,z) for x,y in tri],c)
    def save(self,path):
        nodes=[]; meshes=[]; views=[]; access=[]; buf=bytearray()
        def data(a,t,k,**kw):
            while len(buf)%4:buf.append(0)
            views.append(dict(buffer=0,byteOffset=len(buf),byteLength=a.nbytes,target=34963 if k=='SCALAR' else 34962))
            buf.extend(a.tobytes())
            access.append(dict(bufferView=len(views)-1,componentType=t,count=len(a),type=k,**kw))
            return len(access)-1
        def linear(c):
            rgb=np.array(list(bytes.fromhex(c.strip('#'))))/255
            return np.rint(np.where(rgb<=.04045,rgb/12.92,((rgb+.055)/1.055)**2.4)*65535)
        nt=0
        for name,(v,f,c) in self.groups.items():
            if not f:continue
            a=np.array(v,'<f'); assert np.isfinite(a).all()
            pal={k:linear(k) for k in set(c)}
            col=np.array([pal[k] for k in c],'<u2')
            i=np.array(f,'<u4')
            assert i.max()<len(v)
            pos=data(a,5126,'VEC3',min=a.min(0).tolist(),max=a.max(0).tolist())
            # Four components keep the vertex stride a multiple of four.
            color=data(np.pad(col,((0,0),(0,1)),constant_values=65535),5123,'VEC4',normalized=True)
            idx=data(i.ravel(),5125,'SCALAR')
            nodes.append(dict(name=name,mesh=len(meshes)))
            meshes.append(dict(name=name,primitives=[dict(attributes=dict(POSITION=pos,COLOR_0=color),indices=idx,material=0)]))
            nt+=len(f)
        doc=dict(asset=dict(version='2.0',generator='Jiangyin block study',copyright='Map data © OpenStreetMap contributors, ODbL'),scene=0,scenes=[dict(nodes=list(range(len(nodes))))],nodes=nodes,meshes=meshes,buffers=[dict(byteLength=len(buf))],bufferViews=views,accessors=access,materials=[dict(name='街区色样',doubleSided=True,pbrMetallicRoughness=dict(metallicFactor=0,roughnessFactor=.8))])
        raw=json.dumps(doc,ensure_ascii=False,separators=(',',':')).encode()
        raw+=b' '*(-len(raw)%4)
        with open(path,'wb') as out:
            out.write(struct.pack('<4sIIII',b'glTF',2,len(buf)+len(raw)+28,len(raw),0x4e4f534a)+raw+struct.pack('<I4s',len(buf),b'BIN\x00')+buf)
        print(path,len(nodes),'groups',nt,'triangles')

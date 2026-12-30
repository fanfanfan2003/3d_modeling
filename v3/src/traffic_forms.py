"""Metric vehicle authoring primitives. Local +X is forward, +Y left, +Z up.
Vehicle bodies are shared-edge surfaces. Separate patches preserve panel creases.
"""
from math import pi,tau,sin,cos,atan2,hypot
import numpy as np
from people.pieces import unit, grid, tubes, smooth, oval

X=np.array([1.,0.,0.])
Y=np.array([0.,1.,0.])
Z=np.array([0.,0.,1.])
DARK='plastic:#171719'
SHADE='plastic:#202225'
TRIM='rubber:#292625'
RUBBER='rubber:#242426'
CHROME='mirror:#e1e0dd'
AL='metal:#b5b6b6'
DISC='steel:#78787a'
SHADOW='metal:#272729'
CLEAR='glass:#c2cdc9'
SMOKE='smoked:#3a4247'
SILVER='auto:#938d80'
TAXI='auto:#d2933d'
RED='auto:#9e2324'
BLUE='metal:#194381'
WHITE='auto:#e5e3d9'
DUST='rubber:#726858'

def lerp(a,b,t):
    return (1-t)*np.asarray(a)+t*np.asarray(b)

def sheet(g,rows,c,loop=False,reverse=False):
    p=np.asarray(rows)
    n,m,_=p.shape
    faces=grid(n,m,loop)
    if reverse:faces=faces[:,::-1]
    g.geom(p.reshape(-1,3).tolist(),faces.tolist(),c)
    return p

def line(g,pts,r,c,n=7,count=0,loop=False):
    p=smooth(pts,count,loop) if count else np.asarray(pts)
    v,f=tubes(p,r,n,loop)
    g.geom(v.tolist(),f.tolist(),c)
    return p

def bead(g,center,r,c,n=14,axes=None):
    v,f=oval([0,0,0],r,n,max(6,n//2))
    if axes is not None:v=v@np.asarray(axes).T
    g.geom((v+center).tolist(),f.tolist(),c)

def loop2(size,r,n=4):
    # Rounded rectangle, counter-clockwise seen from +Z.
    u,v=np.asarray(size)*.5
    r=min(u*.99,v*.99,r)
    corners=np.array([[u-r,v-r],[-u+r,v-r],[-u+r,-v+r],[u-r,-v+r]])
    ang=np.arange(4)[:,None]*pi*.5+np.linspace(0,pi*.5,n)
    q=corners[:,None,:]+r*np.stack([np.cos(ang),np.sin(ang)],axis=2)
    return q.reshape(-1,2)

def rounded(g,pos,size,r,c,n=4,axes=None):
    """Small-radius chamfer with separate flat end faces."""
    u,v,w=np.asarray(size)*.5
    r=max(.00001,min(r,u*.906,v*.906,w*.906))
    rings=[]
    for h,k in [(-w,.69),(-w+.316*r,.16),(-w+r,0),(w-r,0),(w-.316*r,.16),(w,.69)]:
        q=loop2(((u-k*r)*2,(v-k*r)*2),(1-k)*r,n)
        p=np.column_stack([q,h*np.ones(len(q))])
        if axes is not None:p=p@np.array(axes).T
        rings.append(p+pos)
    rows=sheet(g,rings,c,True)
    caps(g,rows,c)

def caps(g,p,c):
    g.face(p[0][::-1].tolist(),c)
    g.face(p[-1].tolist(),c)

def ring(g,center,x,y,r,radius,c,n=24,sides=6):
    t=np.arange(n)*tau/n
    p=center+r*(np.cos(t[:,None])*x+np.sin(t[:,None])*y)
    return line(g,p,radius,c,sides,loop=True)

def outline(g,points,width,c,normal,cp=None):
    a=np.asarray(points)
    b=a.mean(0) if cp is None else np.asarray(cp)
    d=a-b
    scale=1-width/np.maximum(np.linalg.norm(d,axis=1),.001)
    inner=b+scale[:,None]*d
    sheet(g,[a,inner+normal],c,True)
    return inner

def lathe(g,origin,ax,u,profile,c,n=36,cap=False):
    ax=unit(ax)
    u=unit(u)
    v=np.cross(ax,u)
    t=np.arange(n)*tau/n
    q=np.cos(t[:,None])*u+np.sin(t[:,None])*v
    a=sheet(g,[origin+h*ax+r*q for h,r in profile],c,True)
    if cap:caps(g,a,c)
    return a

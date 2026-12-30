"""Local geometry for the Chengjiang Fudi study. Distances are in metres."""
from functools import lru_cache
from math import sin, cos, pi, tau, hypot, atan2
from mesh import glyph


def span(g,p,q,z,w,h,c):
    x,y=q[0]-p[0],q[1]-p[1]
    g.box((p[0]+q[0])/2,(p[1]+q[1])/2,z,hypot(x,y),w,h,c,atan2(y,x))


def strip(g,rows,c,closed=True,caps=False):
    """Joined cross-sections. Each horizontal loop is counterclockwise."""
    n=len(rows[0])
    faces=[]
    if caps: faces.append(tuple(reversed(range(n))))
    for k in range(len(rows)-1):
        for j in range(n if closed else n-1):
            a=k*n+j
            b=k*n+(j+1)%n
            faces.append((a,b,b+n,a+n))
    if caps: faces.append(tuple(range((len(rows)-1)*n,len(rows)*n)))
    g.geom([p for row in rows for p in row],faces,c)


def prism(g,path,z1,z2,c):
    strip(g,[[(x,y,z) for x,y in path] for z in (z1,z2)],c,caps=True)


def rect(x,y,w,d,r=0):
    p=[]
    r=min(r,w*.48,d*.48)
    for sx,sy in [(-1,-1),(1,-1),(1,1),(-1,1)]:
        if not r:
            p.append((x+sx*w/2,y+sy*d/2))
        else:
            vals=[(x+sx*(w/2-r),y+sy*d/2),(x+sx*w/2,y+sy*(d/2-r))]
            p.extend(vals[::-1] if sx==sy else vals)
    return p


def bevel(g,x,y,z,w,d,h,r,c):
    r=min(w*.19,d*.19,h*.36,r)
    rows=[]
    for off,zz in ((r,-h/2),(0,-h/2+r),(0,h/2-r),(r,h/2)):
        rows.append([(xx,yy,z+zz) for xx,yy in rect(x,y,w-2*off,d-2*off,r*.7)])
    strip(g,rows,c,caps=True)


def lathe(g,x,y,z,profile,c,n=20,caps=True):
    strip(g,[[(x+r*cos(i*tau/n),y+r*sin(i*tau/n),z+h) for i in range(n)]
             for h,r in profile],c,caps=caps)


def oval(g,x,y,z,rx,ry,rz,c,n=12,m=7):
    # Avoid collapsed poles when a rounded part is enlarged in a close-up.
    rows=[]
    for i in range(m+1):
        a=pi*(i/m-.5)*.958
        rows.append([(x+rx*cos(j*tau/n)*cos(a),y+ry*sin(j*tau/n)*cos(a),
                      z+rz*sin(a)) for j in range(n)])
    strip(g,rows,c,caps=True)


def polyline(g,pts,r,c,n=8):
    for a,b in zip(pts,pts[1:]):g.beam(a,b,r,c,n)


@lru_cache(None)
def outlines(ch):
    # Extract glyph boundaries only, leaving interior triangulation edges invisible.
    edges={}
    for tri in glyph(ch):
        for a,b in zip(tri,(*tri[1:],tri[0])):
            key=tuple(sorted((a,b)))
            if key in edges: del edges[key]
            else: edges[key]=(a,b)
    return list(edges.values())


def lettering(g,s,x,y,z,w,h,c,depth=.028,edge=None):
    """Extruded signs, facing local -Y. The given y is the mounting plane."""
    if not s:return
    g.text(s,x,y-depth,z,w,h,c)
    g.text(s,x,y,z,w,h,edge or c)
    step=w/len(s)
    for i,ch in enumerate(s):
        for a,b in outlines(ch):
            def pt(p,v):
                return (x+(i+p[0]*.001)*step-w/2,v,z+(p[1]*.001-.38)*h)
            g.face([pt(a,y),pt(b,y),pt(b,y-depth),pt(a,y-depth)],edge or c)

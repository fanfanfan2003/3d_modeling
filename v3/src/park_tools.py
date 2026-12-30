"""Shared profile and joinery tools for the park. Local coordinates in metres."""
from functools import lru_cache
from math import sin, cos, sqrt, pi, tau, atan2, hypot, dist
from pathlib import Path
from random import Random

from fontTools.ttLib import TTFont
from shapely.geometry import Polygon
from mesh import Pen, triangles, ring

W='wood:#4b2b23'
D='wood:#301e1c'
Z='wood_z:#492922'
Y='wood_y:#442821'
T='tile:#3e3d42'
C='plaster:#f1ede8'
G='granite:#bdb6a7'
GLASS='glass:#def6f4'
GOLD='bronze:#efbd67'
INK='metal:#2a302e'
B='bronze:#ab8043'
PINE='wood:#b48354'
PAPER='paper:#ece4d0'


def loft(g, rings, c, cap=True):
    """A closed section following successive rings, positive winding looking down."""
    n = len(rings[0])
    vertices = [pt for row in rings for pt in row]
    faces = []
    for k in range(0, len(vertices)-n, n):
        for i in range(n):
            a, b = i+k, (i+1) % n+k
            faces.append((a, b, b+n, a+n))
    if cap:
        faces.extend([range(n-1,-1,-1), range(len(vertices)-n,len(vertices))])
    g.geom(vertices, faces, c)


def lathe(g, x, y, rz, c, n=24):
    loft(g, [[(x+r*i,y+r*j,z) for i,j in ring(n)] for r,z in rz], c)


def bevel(g,x,y,z,w,d,h,c,b=.006):
    # Four bevelled sides and a chamfer around the top and bottom.
    b=min(h*.44,d*.235,w*.235,b)
    a,d=w/2,d/2
    rows=[]
    for u,v in ((b,-h/2),(0,-h/2+b),(0,h/2-b),(b,h/2)):
        dx,dy=a-u,d-u
        q=b-u*.56
        pts=[(-dx+q,-dy),(dx-q,-dy),(dx,-dy+q),(dx,dy-q),
             (dx-q,dy),(-dx+q,dy),(-dx,dy-q),(-dx,-dy+q)]
        rows.append([(x+i,y+j,z+v) for i,j in pts])
    loft(g,rows,c)


def trim(g,x,y,z,w,h,t,d,c):
    for s in (-1,1):
        g.box(x+s*(w-t)*.5,y,z,t,d,h,c)
        g.box(x,y,z+s*(h-t)*.5,w-2*t,d,t,c)


def prism(g,pts,mid,depth,c,axis=1):
    """Extrude any simple XZ or YZ silhouette, including concave bracket ends."""
    poly=Polygon(pts)
    if not poly.exterior.is_ccw:
        pts=pts[::-1]
        poly=Polygon(pts)
    def convert(p,s):
        a,z=p
        return (a,mid-s*depth/2,z) if axis==1 else (mid+s*depth/2,a,z)
    for tri in triangles(poly):
        g.face([convert(p,1) for p in tri],c)
        g.face([convert(p,-1) for p in tri[::-1]],c)
    n=len(pts)
    g.geom([convert(p,s) for s in (-1,1) for p in pts],
           [(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)],c)


def strip(g,pts,r,c,n=6):
    for a,b in zip(pts,pts[1:]):
        g.beam(a,b,r,c,n)


def swirl(g,x,y,z,r,c,dia=.004,mirror=1,phase=0):
    pts=[]
    for i in range(17):
        t=i*tau*1.18/16+phase
        rr=r*(1-.9*i/16)
        pts.append((x+mirror*rr*cos(t),y,z+rr*sin(t)))
    strip(g,pts,dia,c,5)


@lru_cache(None)
def _font(bold):
    style='Bold' if bold else 'Regular'
    f=Path('/usr/share/fonts/opentype/noto')/f'NotoSerifCJK-{style}.ttc'
    if not f.exists():
        f=f.with_name('NotoSansCJK-Bold.ttc')
    return TTFont(f,fontNumber=2)


@lru_cache(None)
def _letter(ch,bold):
    font=_font(bold)
    glyphs=font.getGlyphSet()
    p=Pen(glyphs)
    p.shape=Polygon()
    glyphs[font.getBestCmap().get(ord(ch),'.notdef')].draw(p)
    body=p.shape.simplify(4)
    sides=[]
    def walls(poly):
        if poly.geom_type!='Polygon':
            for part in poly.geoms:
                walls(part)
            return
        for i,edge in enumerate([poly.exterior,*poly.interiors]):
            pts=list(edge.coords)
            if edge.is_ccw!=(i==0):
                pts.reverse()
            sides.extend(zip(pts,pts[1:]))
    walls(body)
    return list(triangles(body)),sides


def lettering(g,txt,x,y,z,w,h,c,thick=0,lean=0,bold=True,shear=0,surface=None):
    """Raised serif inscriptions. Tilt and cylindrical backing also apply to glyph walls."""
    step=w/len(txt)
    for i,ch in enumerate(txt):
        if ch.isspace():
            continue
        fs,edges=_letter(ch,bold)
        def transform(p,q):
            u,v=p
            dz=(v/1000-.38)*h
            dx=(u/1000+i)*step-w*.5+dz*shear
            return (x+dx,y-q-dz*lean+(surface(dx) if surface else 0),z+dz)
        for tri in fs:
            g.face([transform(p,thick) for p in tri],c)
        if thick:
            g.geom([transform(p,t) for a,b in edges for p,t in ((a,0),(b,0),(b,thick),(a,thick))],
                   [(i,i+1,i+2,i+3) for i in range(0,len(edges)*4,4)],c)


def lampbase(g,x,y,bottom):
    """Flush cover, concentrically recessed diffuser, bolt ears."""
    g.cyl(x,y,bottom+.002,.121,.005,'steel:#585959',32)
    g.cyl(x,y,bottom+.005,.109,.003,'steel:#aaa9a0',32)
    g.cyl(x,y,bottom+.007,.094,.002,'rubber:#262524',32)
    g.cyl(x,y,bottom+.008,.089,.002,'ceramic:#c3d2c8',32)
    for a,b in ring(6):
        g.cyl(x+a*.101,y+b*.101,bottom+.007,.004,.002,INK,6)

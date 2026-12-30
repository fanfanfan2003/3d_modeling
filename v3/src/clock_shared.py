"""Construction profiles for cameras ranging from street level to the parapet."""
from math import pi, tau, sin, cos, atan2, hypot, sqrt, dist, ceil, radians
from random import Random
from contextlib import contextmanager
from shapely.geometry import Polygon
from park_tools import loft, bevel, lathe, trim, strip, prism, lettering

LIME='stone:#b3a998'
LITE='stone:#c6bdaf'
CAP='stone:#988d7e'
GROUT='stone:#625d57'
DARK='granite:#443c38'
GREY='granite:#9a968e'
BASE='granite:#312c2b'
INK='metal:#222429'
BLACK='plastic:#1c2022'
GASKET='plastic:#283334'
STEEL='steel:#b7bbbc'
SILL='metal:#8e9292'
BLACKAL='metal:#3b4045'
AL='metal:#ced2d4'
WHITE='metal:#f3f0e7'
WOOD='wood:#855436'
GOLD='bronze:#dfac56'
GILT='bronze:#fed175'
BRASS='bronze:#b88a4c'
DGLASS='metal:#213342'
GLASS='glass:#a9d2da'
TINT='smoked:#55727a'
LIGHT='light:#fff6df'
LED='screen:#ffedb4'
ECRU='plaster:#e7e2d8'

def span(g,p,q,y,w,d,c):
    """A square-edged fascia between two points in the vertical XZ plane."""
    x,z=p;u,v=q
    k=w/(2*dist(p,q))
    a,b=(z-v)*k,(u-x)*k
    g.geom([(xx,yy,zz) for yy in (y+d/2,y-d/2)
            for xx,zz in [(x-a,z-b),(u-a,v-b),(u+a,v+b),(x+a,z+b)]],
           [(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],c)

def ring_xz(g,x,y,z,r1,r2,d,color,n=48,start=0,end=tau):
    """Annular extrusion, optionally just an arc."""
    pts=[]
    for j in range(n+1):
        t=start+j*(end-start)/n
        for r,dy in ((r1,-d/2),(r2,-d/2),(r2,d/2),(r1,d/2)):
            pts.append((x+r*cos(t),y+dy,z+r*sin(t)))
    sides=[(k+j,k+(j+1)%4,k+(j+1)%4+4,k+j+4) for k in range(0,4*n,4) for j in range(4)]
    if end-start<tau-.001:
        sides.extend([(3,2,1,0),tuple(range(4*n,4*n+4))])
    g.geom(pts,sides,color)

def disc(g,x,y,z,r,d,c,n=36):
    g.beam((x,y+d*.5,z),(x,y-d*.5,z),r,c,n)

def edge(g,p,q,z,height,depth,c,offset=0,overlap=0):
    x,y=p;u,v=q
    l=hypot(u-x,v-y)
    if l<.000001:
        return
    g.box((x+u)*.5+(v-y)*offset/l,(y+v)*.5-(u-x)*offset/l,
          z,l+overlap,depth,height,c,atan2(v-y,u-x))

@contextmanager
def frame(g,p,q,z=0):
    x,y=p;u,v=q
    with g.at((x+u)*.5,(y+v)*.5,z,atan2(v-y,u-x)):
        yield hypot(u-x,v-y)

def slab(g,pts,z,h,c):
    """Plan outline with top level z."""
    pol=Polygon(pts)
    if not pol.is_valid:
        raise ValueError('Non-simple slab outline')
    if not pol.exterior.is_ccw:
        pol=pol.reverse()
    g.paving(pol,z,c)
    from mesh import triangles
    for tri in triangles(pol):
        g.face([(x,y,z-h) for x,y in reversed(tri)],c)
    ring=list(pol.exterior.coords)
    for (x,y),(u,v) in zip(ring,ring[1:]):
        g.face([(x,y,z-h),(u,v,z-h),(u,v,z),(x,y,z)],c)

def panels(g,x,y,z,w,h,columns,rows,colors,cavity=GROUT,t=.054,gap=.024):
    """Jointed wall, front face at y, back at y+2t."""
    dx=w/columns;dz=h/rows
    g.box(x,y+1.5*t,z,w,t,h,cavity)
    for i in range(columns):
        for j in range(rows):
            c=colors[(i*13+j*23+i*j*3)%len(colors)]
            g.box(x+(i-(columns-1)/2)*dx,y+t/2,z+(j-(rows-1)/2)*dz,
                  dx-gap,t,dz-gap,c)

def curtain(g,x,y,z,w,h,n,m,tones,section=BLACKAL,opaque=True):
    """A spandrel, reflected daylight and independent mullions."""
    if opaque:
        g.box(x,y+.106,z,w,.078,h,INK)
    for i in range(n):
        xx=x+w*((i+.5)/n-.5)
        for j in range(m):
            zz=z+h*((j+.5)/m-.5)
            c=tones[(i*17+j*3+i*j*7)%len(tones)]
            g.box(xx,y+.044,zz,w/n-.028,.027,h/m-.03,c)
    for i in range(n+1):
        g.box(x+w*(i/n-.5),y,z,.062 if i in (0,n) else .044,.107,h,section)
    for j in range(m+1):
        g.box(x,y+.003,z+h*(j/m-.5),w,.09,.058 if j in (0,m) else .04,section)

def flood(g,x,y,z,k=1):
    """Outdoor architectural floodlight on a U bracket, aimed upwards."""
    g.box(x,y,z+.022*k,.37*k,.28*k,.044*k,BLACKAL)
    for s in (-1,1):
        g.box(x+s*.165*k,y,z+.112*k,.021*k,.156*k,.174*k,BLACKAL)
    g.box(x,y,z+.154*k,.311*k,.22*k,.13*k,INK)
    g.box(x,y,z+.225*k,.262*k,.17*k,.017*k,'metal:#959b8a')

def hvac(g,x,y,z,n=2):
    for j in range(n):
        xx=x+(j-(n-1)/2)*2.28
        g.box(xx,y,z+1.05,2.04,3.7,1.97,AL)
        for s in (-1,1):
            g.box(xx,y+1.86*s,z+1.12,1.8,.087,1.58,INK)
            for k in range(17):
                g.box(xx,y+1.92*s,z+.42+.089*k,1.79,.105,.059,SILL)
            g.cyl(xx,y+.875*s,z+2.11,.764,.18,STEEL,24)
            g.cyl(xx,y+.875*s,z+2.21,.704,.025,INK,24)
            for k in range(5):
                g.box(xx,y+.875*s,z+2.24,1.38,.08,.036,SILL,k*pi/5)


def lettering_layers(g,ch,x,y,z,w,h,layers,serif=True,shear=.0):
    """Cut built-up channel letters. Each backing follows a genuine offset around
    the glyph, including the inner holes, so the outline stays visible edge-on.
    Layers run from back to front as (outset,depth,colour).
    """
    from mesh import Pen,triangles
    from park_tools import _font
    from fontTools.ttLib import TTFont
    from pathlib import Path
    from functools import lru_cache
    font=_font(True)
    if not serif:
        if not hasattr(lettering_layers,'sans'):
            font_path=Path('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc')
            lettering_layers.sans=TTFont(font_path,fontNumber=2)
        font=lettering_layers.sans
    glyphs=font.getGlyphSet()
    pen=Pen(glyphs)
    pen.shape=Polygon()
    glyphs[font.getBestCmap().get(ord(ch),'.notdef')].draw(pen)
    from shapely.affinity import affine_transform
    a,b,c,d=pen.shape.bounds
    dx=(a+c)/2;dy=(b+d)/2
    contour=affine_transform(pen.shape,[w/(c-a),shear*h/(d-b),0,h/(d-b),
                            x-w*dx/(c-a)-shear*h*dy/(d-b),z-h*dy/(d-b)])
    def extrude(poly,y0,y1,col):
        if poly.is_empty:return
        if poly.geom_type!='Polygon':
            for shape in poly.geoms:extrude(shape,y0,y1,col)
            return
        for tri in triangles(poly):
            g.face([(px,y1,pz) for px,pz in tri],col)
        for i,ring in enumerate([poly.exterior,*poly.interiors]):
            coords=list(ring.coords)
            if ring.is_ccw!=(i==0):coords.reverse()
            pts=[(xx,yy,zz) for xx,zz in coords[:-1] for yy in (y0,y1)]
            n=len(pts)
            g.geom(pts,[(j,(j+2)%n,(j+3)%n,j+1) for j in range(0,n,2)],col)
    for t,d,col in layers:
        p=contour.buffer(t,join_style=3).simplify(.0045)
        extrude(p,y,y-d,col)
        y-=d

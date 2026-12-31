"""Details on the protection marker and paving. Typeset text uses
Noto Serif CJK SC, under SIL OFL 1.1, not scans of inscriptions."""
from random import Random
from math import cos, sin, tau, pi
import os
from pathlib import Path
from functools import lru_cache
from fontTools.ttLib import TTFont
from shapely import affinity
from shapely.geometry import Polygon, Point, box
from shapely.ops import unary_union
from shapely.prepared import prep
from mesh import Pen, triangles
from fudi_forms import strip

GREEN='paint:#153e21'
FONT=Path(os.environ.get('CJK_FONT_DIR','/usr/share/fonts/opentype/noto'))
ROWS=(
    ('江苏省文物保护单位',1.429,1.055,.089,'Regular'),
    ('广济古泉',1.209,.729,.105,'Bold'),
    ('时代   宋代',1.048,.341,.058,'Regular'),
    ('江苏省人民政府二〇一一年十二月公布',.931,1.122,.059,'Regular'),
    # W at native 3568 px. The second 二 is legible before 年.
    ('江阴市人民政府二〇一二年 三 月 立',.827,1.112,.059,'Regular'),
)


@lru_cache(None)
def typeface(weight):
    path=FONT/('NotoSerifCJK-'+weight+'.ttc')
    if not path.exists():path=FONT/'NotoSerifCJK-Bold.ttc'
    if not path.exists():path=Path(os.environ.get('CJK_FONT',str(FONT/'NotoSansCJK-Bold.ttc')))
    ft=TTFont(str(path),fontNumber=2)
    return ft.getGlyphSet(),ft.getBestCmap()


@lru_cache(None)
def glyph(ch,weight):
    gs,lookup=typeface(weight)
    pen=Pen(gs)
    pen.shape=Polygon()
    gs[lookup[ord(ch)]].draw(pen)
    return pen.shape.simplify(3.4,preserve_topology=True)


def title():
    """Broad four-character title, approximated from visible brush strokes in W.
    Each point specifies the centre and nib pressure on a local 100 x 100 grid.
    The remaining lines are typeset. No bitmap or sampled texture is embedded.
    """
    strokes=[
        # 广
        [[(49,-5,2),(54,1,5),(58,8,6),(58,13,3)],
         [(26,18,3),(31,23,6),(29,55,6),(25,76,6),(19,86,6),(12,91,6),(5,87,2)],
         [(27,23,4),(53,22,4),(79,22,5),(91,19,7),(96,16,1)]],
        # 济
        [[(5,9,2),(12,13,5),(18,20,5)],[(3,32,1),(11,38,5),(14,45,4)],
         [(7,69,2),(12,75,5),(20,66,5),(28,51,1)],
         [(55,4,2),(61,12,5),(61,18,4)],[(28,20,3),(48,19,4),(73,20,4),(88,16,6)],
         [(42,22,3),(51,34,4),(64,44,4),(80,51,6),(91,53,6),(98,50,1)],
         [(74,23,4),(63,36,5),(50,44,4),(39,48,3),(24,51,1)],
         [(46,54,3),(48,64,6),(46,78,6),(41,89,4),(32,95,1)],
         [(71,56,3),(74,65,6),(74,90,5),(72,97,1)]],
        # 古
        [[(49,4,2),(52,11,6),(51,34,5),(49,51,5)],
         [(5,29,2),(14,32,5),(58,29,4),(81,30,5),(93,26,6),(98,22,1)],
         [(20,53,3),(24,59,6),(26,89,6),(25,94,3)],
         [(24,57,3),(45,54,4),(72,54,5),(77,59,5),(74,89,6),(73,95,2)],
         [(27,87,4),(49,85,4),(73,86,5)]],
        # 泉
        [[(50,2,3),(48,9,5),(41,16,2)],
         [(23,15,3),(26,22,5),(26,46,5),(24,50,1)],
         [(26,18,3),(48,16,4),(69,16,4),(74,18,5),(72,44,5),(70,48,2)],
         [(27,31,3),(45,30,3),(71,30,3)],[(26,44,3),(48,43,4),(71,44,3)],
         [(46,47,2),(50,55,5),(50,89,5),(47,93,5),(37,88,1)],
         [(11,60,3),(20,61,4),(34,59,4),(35,62,4),(25,76,5),(15,82,4),(3,84,1)],
         [(80,51,3),(74,59,5),(62,66,2)],
         [(53,55,2),(63,72,4),(76,82,6),(89,85,6),(97,81,1)]]]
    shapes=[]
    for xoff,character in zip((-.277,-.11,.072,.254),strokes):
        for path in character:
            last=None
            for x,y,r in path:
                px=(x-50)*.00143+xoff
                pz=1.209+(50-y)*.000923
                nib=Point(px,pz).buffer(.00128*r,quad_segs=4)
                if last is not None:
                    shapes.append(nib.union(last).convex_hull)
                last=nib
    return unary_union(shapes).simplify(.00038)


def inscription():
    pieces=[]
    for text,z,w,h,face in ROWS:
        if text=='广济古泉':
            pieces.append(title())
            continue
        a=w/(len(text)-.633*text.count(' '))
        x=-w/2
        for ch in text:
            if ch!=' ':
                path=affinity.scale(glyph(ch,face),xfact=a*.833/1000,yfact=h/1000,origin=(0,0))
                pieces.append(affinity.translate(path,xoff=x+.0835*a,yoff=z-.376*h))
            x+=a if ch!=' ' else a*.367
    return unary_union(pieces).buffer(.00078,quad_segs=1,join_style=2)


def panel(g,path,y,c):
    for tri in triangles(path):
        g.face([(u,y,v) for u,v in tri],c)


def chips(g,face,width,height,centre,d,n,rng):
    """Scattered mineral inclusions. Avoid physical lettering cut-outs."""
    inks=['stone:#b5a89b','stone:#b9aba0','stone:#625856','stone:#483d36',
          'stone:#827069','stone:#8e7369','stone:#dbcdc3']
    safe=prep(face) if face is not None else None
    for _ in range(n):
        x=rng.uniform(-width/2,width/2)
        y=centre+rng.uniform(-height/2,height/2)
        a=rng.random()*tau
        w=.0004+(.0057 if d==.24 else .0036)*rng.random()**1.47
        v=w*rng.uniform(.45,1.16)
        if safe and not safe.contains(box(x-w*1.3,y-w*1.3,x+w*1.3,y+w*1.3)):continue
        poly=[]
        for j in range(4):
            theta=a+j*pi/2
            r=rng.uniform(.7,1.05)
            poly.append((x+w*r*cos(theta),-d-.00014,y+v*r*sin(theta)))
        g.face(poly,rng.choice(inks))


def carved_panel(g,stone):
    # Width 1351, exposed height 894, arris 3.8 mm; both assumptions from W.
    def rect(hw,ht,cut):
        z0=1.151-ht
        z1=1.151+ht
        return [(-hw+cut,z0),(hw-cut,z0),(hw,z0+cut),(hw,z1-cut),
                (hw-cut,z1),(-hw+cut,z1),(-hw,z1-cut),(-hw,z0+cut)]
    outside=rect(.6755,.447,.005)
    exposed=rect(.6717,.4432,.003)
    rows=[[(x,y,z) for x,z in border] for y,border in
          ((.143,exposed),(.1392,outside),(-.1392,outside),(-.143,exposed))]
    strip(g,rows,stone)
    g.face(list(reversed(rows[0])),stone)
    glyphs=inscription()
    slab=Polygon(exposed).difference(glyphs)
    panel(g,slab,-.143,stone)
    panel(g,glyphs,-.1413,GREEN)
    for letter in glyphs.geoms:
        for outline in [letter.exterior,*letter.interiors]:
            pts=list(outline.coords)[:-1]
            strip(g,[[(x,y,z) for x,z in pts] for y in (-.143,-.1413)],
                  'paint:#203c2a')
    rng=Random(201303)
    chips(g,slab,1.337,.881,1.151,.143,10500,rng)
    chips(g,None,1.408,.392,.359,.24,5240,rng)
    chips(g,None,1.57,.052,.666,.327,712,rng)
    chips(g,None,1.59,.064,.072,.471,640,rng)


def stain(g,x,y,z,rx,ry,colors,rng,count=10):
    """Low broken patches following a mortar joint. Not a texture projection."""
    for j in range(count):
        xx=x+rng.uniform(-rx,rx)
        yy=y+rng.uniform(-ry,ry)
        a=rx*rng.uniform(.13,.41)
        b=ry*rng.uniform(.2,.44)
        poly=[]
        for k in range(7):
            t=tau*k/7
            r=rng.uniform(.73,1.11)
            poly.append((xx+r*a*cos(t),yy+r*b*sin(t),z+.00006*(j%4)))
        g.face(poly,rng.choice(colors))


def weather(g):
    rng=Random(188)
    moss=('soil:#454630','leaf:#676236','leaf:#5e612d','soil:#5b543a')
    soil=('soil:#686059','stone:#858079','soil:#60574a','stone:#81796d')
    salt=('stone:#99958e','stone:#aaa69d','stone:#b1a99f')
    for x,y,u,v in [(-3.193,.394,.028,.068),(-3.126,-.143,.037,.213),
                    (-3.124,-.441,.054,.093),(-2.24,.934,.165,.064),
                    (-2.048,1.697,.107,.063),(-2.03,-1.562,.103,.144),
                    (-2.516,1.058,.084,.104),(-1.124,2.261,.092,.166)]:
        stain(g,x,y,.02622,u*1.5,v,soil,rng,23)
        stain(g,x,y,.02664,u,v,moss,rng,18)
    # Broken mortar at the paving joints. The larger stains are clustered
    # beside the plinth and bronze bucket as seen in W, not globally tiled.
    for j in range(37):
        y=rng.uniform(-1.134,1.229)
        x=-3.466+(1+(j%2))*.234
        stain(g,x,y,.02636,.011,.077,soil,rng,7)
    for x,y in [(-2.735,-1.134),(-2.624,1.326),(-1.859,1.746),
                (-2.315,-1.387),(-3.24,.417),(-1.797,1.548)]:
        stain(g,x,y,.02645,.076,.12,soil,rng,16)
        stain(g,x,y,.02668,.026,.068,moss,rng,13)
    for j in range(106):
        a=rng.random()*tau
        r=rng.uniform(2.317,3.381)
        stain(g,r*cos(a),r*sin(a),.02631,.04,.054,soil if j%2 else salt,rng,4)
    for j in range(128):
        x=rng.uniform(-4.626,-3.729)
        y=rng.uniform(-2.84,2.84)
        stain(g,x,y,.01929,.014,.022,soil if j%4 else salt,rng,2)

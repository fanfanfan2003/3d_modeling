"""E17 pavement south of the shop walk. Hidden edges are inferred.
Only called in west-2017. The tower curb, walking area and city base keep
their own triangulations. End the fill at the V2 parcel facade.
"""
from math import sin,cos,pi,tau,ceil,floor
from random import Random

from shapely.geometry import box,Polygon,Point
from shapely.affinity import rotate,translate
from shapely import get_parts
from fudi_forms import bevel,lathe,polyline
from clock_shared import ring_xz,disc,span
from west_detail import RED,WHITE,IRON,CHALK,GOLD,RIM,LEVEL,lantern

PLATE='metal:#826f55'
PANEL='paint:#892a30'
CORNERS=(9.697,-31.243)
SIZE=2.646
SIGN=(2.571,-29.786)
TRAFFIC=(2.964,-31.768)
WALK='stone:#7c736c'


def apron():
    import district
    sector=Polygon([(4.,-18.134),(48.,-32.96),(42.395,-61.892),
                     (6.012,-49.189),(-1.663,-47.18),(1.85,-27.4)])
    def frame(shape):
        return translate(rotate(shape,pi-.335,origin=(0,0),use_radians=True),25,-56)
    block=frame(box(-18.68,-.091,18.68,43))
    # Avoid the V2 foundations and ground already covered by the street library.
    ramp=sector.difference(block).difference(district.ped.buffer(.008))
    ramp=ramp.difference(district.asphalt.buffer(.206)).buffer(0)
    return ramp.intersection(district.frame)


def field(g):
    base=apron()
    g.group('W3 · 西南侧铺装 · 接缝与路缘推演')
    g.paving(base,.0256,WALK)
    for p in get_parts(base):
        for ring in [p.exterior,*p.interiors]:
            seq=list(ring.coords)
            for a,b in zip(seq,seq[1:]):
                g.face([(*a,-.09),(*b,-.09),(*b,.0256),(*a,.0256)],'granite:#938678')
    rng=Random(50927)
    colour=['granite:#b6ad9f','granite:#b7afa3','granite:#bcb1a6','granite:#b1a69c']
    # Set out the pavement perpendicular to the measured approach, turning
    # at the southernmost bay. Heel-to-kerb joints have real depth.
    local=rotate(base,.335,origin=(0,0),use_radians=True)
    x0,y0,x1,y1=local.bounds
    for j in range(floor(y0/.592),ceil(y1/.592)):
        for i in range(floor(x0/1.184)-1,ceil(x1/1.184)+1):
            x=(i+.5*(j%2))*1.184
            y=j*.592
            tile=box(x+.002,y+.002,x+1.182,y+.590)
            face=local.intersection(tile)
            if face.area<.0002:
                continue
            color=rng.choice(colour) if j%11 else 'granite:#857c73'
            for q in get_parts(rotate(face,-.335,origin=(0,0),use_radians=True)):
                if q.area<.0002:continue
                g.paving(q,.0297,color)
                xy=list(q.exterior.coords)
                for p,t in zip(xy,xy[1:]):
                    g.face([(*p,.0256),(*t,.0256),(*t,.0297),(*p,.0297)],color)
    print('2017 south apron',round(base.area,3),'m2')


def board(g):
    x,y=CORNERS
    m=SIZE/2
    g.group('W3 · 西南侧双面灯箱')
    with g.at(x+m,y-m,LEVEL):
        bevel(g,0,0,.151,SIZE+.124,SIZE+.124,.302,.032,'granite:#635950')
        bevel(g,0,0,2.815,SIZE,SIZE,5.139,.053,PLATE)
        bevel(g,0,0,5.398,SIZE+.077,SIZE+.077,.159,.029,IRON)
        bevel(g,0,0,5.629,SIZE+.266,SIZE+.266,.338,.041,PLATE)
        bevel(g,0,0,5.815,SIZE+.32,SIZE+.32,.064,.024,RIM)
        for i in range(4):
            with g.at(0,0,a=i*pi/2):
                for z in (.452,.623,4.693,5.026):
                    g.box(0,-m-.019,z,2.51,.054,.039,'metal:#988462')
                g.box(0,-m-.023,2.734,2.265,.031,3.923,PANEL if i>=2 else IRON)
                for j in (-1,1):
                    bevel(g,j*1.176,-m-.028,2.689,.081,.061,4.182,.012,PLATE)
                if i in (2,3):
                    for j in range(5):
                        disc(g,(j-2)*.303,-m-.025,5.173,.058,.052,'metal:#c8bc9c',14)
                    g.text('江苏省市容管理示范街',0,-m-.14,5.646,2.54,.217,'paint:#eadbbe')
                    if i==3:
                        for z in (.896,4.535):g.box(0,-m-.039,z,2.246,.008,.044,'paint:#d5947c')
                        for k,c in enumerate('诚信示范街'):
                            g.text(c,0,-m-.043,4.035-.66*k,.55,.534,'paint:#f0ddc9')
                        g.box(0,-m-.02,.577,.888,.01,.218,'paint:#42658b')
                    else:
                        for k,c in enumerate('叫全国的文明'):
                            g.text(c,.31,-m-.043,4.108-.448*k,.369,.391,'paint:#eed6ba')
                        for k,c in enumerate('从江阴做起'):
                            g.text(c,-.317,-m-.043,3.308-.457*k,.372,.383,'paint:#eed6ba')
        # Small fitting visible above the left corner on E17. The top and
        # back of the sign were hidden so the mounting is neutral.
        g.cyl(-1.261,1.239,6.162,.043,.72,RIM,12)
        g.box(-1.261,1.239,6.541,.132,.247,.104,CHALK)
        g.beam((-1.261,1.31,6.541),(-1.261,1.383,6.541),.036,IRON,12)


def sign(g):
    g.group('W3 · 西口南 · 步行街标牌')
    with g.at(*SIGN,LEVEL,-2.461):
        g.cyl(0,0,1.863,.047,3.726,RIM,12)
        g.cyl(0,0,.113,.089,.226,IRON,10)
        for z in (2.522,3.341):
            g.box(0,-.061,z,.609,.064,.066,IRON)
        bevel(g,0,-.135,2.966,.834,.063,1.313,.041,RIM)
        g.box(0,-.17,2.966,.804,.015,1.273,WHITE)
        ring_xz(g,0,-.186,3.194,.275,.32,.011,RED,48)
        for x in (-.146,.146):
            ring_xz(g,x,-.19,3.156,.07,.085,.008,IRON,24)
        for a,b in [((-.146,3.156),(-.026,3.156)),((-.146,3.156),(-.073,3.253)),
                    ((-.026,3.156),(-.103,3.292)),((-.088,3.251),(.073,3.238)),
                    ((-.026,3.156),(.073,3.238)),((.146,3.156),(.038,3.328)),
                    ((.018,3.328),(.066,3.328)),((-.134,3.285),(-.063,3.285))]:
            span(g,a,b,-.202,.016,.011,IRON)
        span(g,(-.209,3.407),(.209,2.973),-.218,.056,.011,RED)
        disc(g,-.245,-.188,2.692,.123,.016,'paint:#214487')
        for a,b in [((-.245,2.614),(-.245,2.771)),((-.245,2.771),(-.291,2.721)),
                    ((-.245,2.771),(-.199,2.721))]:
            span(g,a,b,-.201,.033,.012,WHITE)
        g.text('步行街',.138,-.189,2.692,.441,.147,IRON)
        g.text('禁止非机动车通行',0,-.189,2.46,.749,.107,IRON)


def semaphore(g):
    g.group('W3 · 西口南 · 竖三色信号灯')
    with g.at(*TRAFFIC,LEVEL,-2.376):
        lathe(g,0,0,0,[(0,.181),(.061,.179),(.091,.13),(.491,.122),
                       (.516,.081),(5.831,.061)],'metal:#46504f',18)
        for z in (4.371,5.417):
            g.box(0,-.112,z,.159,.191,.08,IRON)
        bevel(g,0,-.273,4.901,.594,.189,1.624,.043,'metal:#1d2326')
        bevel(g,0,-.377,4.901,.577,.026,1.625,.009,'metal:#bac2bd')
        g.box(0,-.396,4.901,.523,.03,1.57,IRON)
        for j,c in enumerate(('screen:#00895f','plastic:#362b17','plastic:#341920')):
            z=4.391+j*.51
            disc(g,0,-.421,z,.174,.061,'plastic:#0d1011',32)
            disc(g,0,-.458,z,.155,.025,c,40)
            ring_xz(g,0,-.552,z,.184,.202,.264,IRON,24,0,pi)
            if not j:
                for a in range(-5,6):
                    for b in range(-5,6):
                        if a*a+b*b<30:
                            disc(g,a*.026,-.472,z+b*.026,.007,.005,'screen:#8bdd99',6)


def hedge(g):
    from west_detail import foliage
    g.group('W3 · 西口南 · 矮绿篱')
    rng=Random(20171216)
    for x,y,n in [(9.956,-27.811,10),(6.74,-32.664,12)]:
        with g.at(x,y,LEVEL,-1.336):
            w=n*.427
            bevel(g,0,0,.096,w,.71,.192,.018,'granite:#6a675a')
            g.box(0,0,.199,w-.086,.624,.078,'soil:#514536')
            for i in range(n):
                u=.427*(i+.5-n/2)
                g.cyl(u,0,.346,.037,.291,'bark:#67573f',6)
                foliage(g,u,0,.533,.424,.387,.258,rng,168)


def build(g):
    field(g)
    with g.at(16.16,-28.347,LEVEL,-.96):
        g.group('W3 · 西口南 · 第三盏双旗锥灯')
        lantern(g,4.46-LEVEL)
    board(g)
    sign(g)
    semaphore(g)
    hedge(g)

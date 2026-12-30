"""Metric stone paving. A continuous miter at each kink in the OSM centreline."""
from bisect import bisect
from math import sin,cos,pi,tau,hypot
from random import Random
from shapely import Point, Polygon, box
from mesh import ring
from mall_layout import START, END, LEVEL, POINTS, LENGTHS, xy, SHELTERS
from park_tools import bevel, lathe

TINT = {
    'field': ('#b79c8f','#b8a093','#afa093','#bba096','#b49e93','#b7a094','#b6a199','#b29b8f'),
    'tail': ('#b3a395','#a8998c','#afa295','#b9a79c','#ad9c8d'),
    'dark': ('#655e54','#675953','#625d52','#6a5c56','#605953'),
    'green': ('#414d42','#434c46','#57615b','#3d4844','#414a42'),
    'pink': ('#955243','#a76155','#aa6255','#9a534b'),
    'pale': ('#b7b1a6','#b8b3a8','#bbb6ad','#b9aea1','#b7aca5'),
}
FACES = [(4,5,6,7)]+[(i,(i+1)%4,(i+1)%4+4,i+4) for i in range(4)]


def tile(g, x0, x1, y0, y1, color, height, pad, chipped, holes):
    r = pad+(.0011 if chipped else 0)
    bevel = .0037 if chipped else .0022
    # One bedding surface supports all stones. Real reveals, pitched edges, no
    # hidden top sheet joining adjacent stones at the height of the pavement.
    points = []
    for gap,z in [(r,height-.0041),(r+bevel,height)]:
        for u,v in ((x0+gap,y0+gap),(x1-gap,y0+gap),(x1-gap,y1-gap),(x0+gap,y1-gap)):
            points.append((*xy(u,v)[:2],z))
    if holes is not None and x0<36 and y0< -9.:
        poly = Polygon([v[:2] for v in points[:4]])
        if poly.intersects(holes):
            g.paving(poly.difference(holes),height,color)
            return
    g.geom(points,FACES,color)


def rows():
    half = [0,.278]
    for limit in (4.64,5.074,5.304,5.436,9.32,9.57,14.949,15.358,17.5):
        r = half[-1]
        n = max(1,round((limit-r)/.599))
        half.extend(r+(j+1)*(limit-r)/n for j in range(n))
    limits = [-t for t in half[:0:-1]]+half
    for i,(a,b) in enumerate(zip(limits,limits[1:])):
        mid = abs((a+b)*.5)
        zone = 'field'
        if 4.64<mid<5.074 or 5.304<mid<5.436 or 9.32<mid<9.57 or 14.949<mid<15.358:
            zone = 'green' if mid<5.436 else 'dark'
        elif mid>9.55:
            zone = 'tail'
        elif 5.38<mid<9.32:
            zone = 'pale'
        yield i,a,b,zone


def pavement(g, year):
    r = Random(37891)
    from terrain_detail import openings
    holes = openings(year).buffer(.002) if year=='2025' else None
    breakpoints = [START]+LENGTHS[1:-1]+[END]
    count = 0
    for start,end in zip(breakpoints,breakpoints[1:]):
        g.group('M3 · 步行街 · 基层与收边')
        bed = Polygon([xy(x,t)[:2] for x,t in ((start,-17.5),(end,-17.5),(end,17.5),(start,17.5))])
        g.paving(bed if holes is None else bed.difference(holes),.0241,'concrete:#756c60')
        for y in (-17.5,17.5):
            p,q = xy(start,y)[:2],xy(end,y)[:2]
            from shapely import LineString
            line = LineString([p,q])
            if holes is not None:
                line = line.difference(holes)
            for segment in getattr(line,'geoms',[line]):
                a,b = list(segment.coords)
                g.face([(*a,-.014),(*b,-.014),(*b,.0241),(*a,.0241)],'stone:#7b7268')
        for j,a,b,zone in rows():
            mid = (a+b)*.5
            pitch = .891 if zone in ('dark','green') else .606
            if abs(mid)>15:
                pitch = .466
            n = max(1,round((end-start)/pitch))
            step = (end-start)/n
            delta = .5 if (j%2 and zone=='tail') else 0.
            g.group('M3 · 步行街 · '+('镶边与导向' if zone in ('dark','green') else
                    '沿店侧道' if abs(mid)>9 else '树阵净区' if abs(mid)>5 else '主路石板'))
            for i in range(n+int(bool(delta))):
                x0 = max(start,start+(i-delta)*step)
                x1 = min(end,start+(i+1-delta)*step)
                center = (x0+x1)*.5
                label = zone
                if zone=='field':
                    if year=='2025' and abs(mid)<4.66:
                        if any(abs(center-d)<7.21 for d in SHELTERS):
                            label = 'green' if abs(mid)>4.1 else 'pink'
                        elif any(7.21<=abs(center-d)<7.83 for d in SHELTERS):
                            label = 'green'
                    if label==zone and abs(center%18.144-5.424)<.26:
                        label = 'dark'
                mat = 'marble' if label in ('dark','green') else 'bush_hammered' if label in ('pink','field') else 'granite'
                color = mat+':'+r.choice(TINT[label])
                tile(g,x0,x1,a,b,color,LEVEL+r.uniform(-.00086,.00054),r.uniform(.002,.0033),
                     r.random()<.045,holes)
                count += 1
    for d in (START,END):
        a,b=xy(d,-17.50),xy(d,17.50)
        g.face([(*a[:2],-.015),(*b[:2],-.015),(*b[:2],.024),(*a[:2],.024)],'stone:#82786c')
    print(count,'individually graded shopfront/street stones')
    # Walk sheet meets portals and the two junctions. Rims underlap at most 5 mm.
    curb(g)
    inlay(g)
    drains(g)


def curb(g):
    g.group('M3 · 学院广场 · 西口收口')
    north = [xy(START+.005,17.5)[:2],(13.224,14.005),(6.544,12.941)]
    south = [(4.03,-12.17),(3.52,-16.75),xy(START+.005,-17.5)[:2]]
    shape = Polygon(north+south)
    partial = shape.buffer(-.004)
    g.paving(shape,.019,'stone:#807361')
    for j in range(-30,24):
        y = .606*j
        for k in range(4,27):
            x = .606*k
            cell = box(x+.003,y+.003,x+.603,y+.603).intersection(partial)
            if cell.area>.002:
                g.paving(cell,.0296,'granite:'+TINT['tail'][(j*117+k*141)%5])
    for k in range(56):
        y=12.887-k*.508
        x=6.534+(y-12.941)*.10
        g.box(x,y,.001,.162,.505,.072,'granite:#8e8679',-.0996)


def arc(g,x,y,r1,r2,a,b,width,z,color,steps):
    vertices = []
    for k in range(steps+1):
        t = a+(b-a)*k/steps
        for delta in (-width/2,width/2):
            vertices.append((x+(r1+delta)*cos(t),y+(r2+delta)*sin(t),z))
    g.geom(vertices,[(2*i,2*i+1,2*i+3,2*i+2) for i in range(steps)],color)


def inlay(g):
    g.group('M3 · 绿边镶拼 · 叶形石与流线')
    # Keep the inlay shallow and out of the principal walking level.
    for d in (42.75,94,138.25,193,256,361,395):
        a,b,theta=xy(d)
        with g.at(a,b,LEVEL+.0012,theta):
            for sign in (-1,1):
                with g.at(0,0,0,0 if sign>0 else pi):
                    arc(g,.71,.62,3.25,2.96,.153,2.693,.132,0,'marble:#64584c',61)
                    arc(g,.727,.613,3.45,3.17,.421,2.717,.052,.0001,'granite:#817267',48)
                    for j in range(3):
                        with g.at(-.8+.86*j,1.215+.49*j,0,.321+.14*j):
                            left,tips,right=[],[],[]
                            for i in range(19):
                                q=.002+.996*i/18.
                                x,y=(q-.5)*1.33,.147*sin(pi*q)
                                r=.218*sin(q*pi)**.84
                                left.append((x,y+r,.0004))
                                tips.append((x,y,.0007))
                                right.append((x,y-r,.0004))
                            g.geom(left+tips,[(k+1,k,k+19,k+20) for k in range(18)],'marble:#414d43')
                            g.geom(tips+right,[(k+1,k,k+19,k+20) for k in range(18)],'granite:#686454')


def drains(g):
    g.group('M3 · 雨水口 · 铸铁肋条与检修盖')
    for j in range(19):
        d = 21+j*22.05
        for side in (-1,1):
            x,y,a = xy(d,9.435*side)
            with g.at(x,y,LEVEL+.0013,a):
                g.box(0,0,.0004,.767,.206,.0013,'metal:#201d1d')
                for s in (-1,1):
                    g.box(0,s*.103,.003,.801,.019,.006,'metal:#484139')
                    g.box(s*.383,0,.003,.041,.209,.006,'metal:#50483e')
                    g.cyl(s*.381,.003,.006,.0062,.003,'steel:#97948a',6)
                for k in range(-14,15):
                    g.box(k*.0249,0,.0029,.0119,.20,.005,'metal:#514840',.044)
                g.box(0,0,.0031,.752,.012,.0054,'metal:#443c37')
        if j%2==1:
            x,y,a = xy(d+2.84,3.888 if j%3 else -3.82)
            with g.at(x,y,LEVEL+.0015,a+.07*j):
                g.cyl(0,0,.001,.361,.0027,'metal:#44372c',52)
                g.cyl(0,0,.003,.332,.0021,'metal:#544438',52)
                for i in (-1,1):
                    g.box(0,.249*i,.0042,.098,.028,.0014,'metal:#201d1a')
                arc(g,0,0,.224,.224,0,tau,.009,.00481,'metal:#826555',48)
                for i in range(40):
                    with g.at(0,0,0,tau*i/40):
                        g.box(.277,0,.004,.065,.008,.002,'metal:#806d57',.341)

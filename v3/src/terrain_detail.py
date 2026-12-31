"""Ground cut by the three actual opening polygons, dated roads and park pathwork."""
from math import atan2, sin, cos, pi, tau, hypot
from random import Random
from shapely import Point, Polygon, box, union_all
from shapely.affinity import translate, rotate
import district
import garden
import station_detail as s1

REPLACE = ('01 · 城市地表','02 · 道路','中山公园 · 园界与万寿山','中山公园 · 水面与园路')
GROUND = -.09
ASPHALT = -.063


def openings(year):
    return union_all([garden.arr(x,y,w,d,a) for x,y,w,d,a in
                     (s1.HOLES if year=='2025' else [])])


def verge(g, geom, z0,z1,color):
    for pol in district.split(geom):
        for line in (pol.exterior, *pol.interiors):
            ring = list(line.coords)
            for a,b in zip(ring,ring[1:]):
                if hypot(a[0]-b[0],a[1]-b[1])<.0004:
                    continue
                g.face([(*a,z0),(*b,z0),(*b,z1),(*a,z1)], color)


def garden_grade(g, year, holes):
    # Keep the documented park outlines and V2 internal path arrangement, while
    # removing coplanar face overlaps at the ponds and cutouts for the third exit.
    park = garden.site().difference(holes)
    park = park.difference(district.ped.buffer(.018))
    wet = union_all(garden.waters()).intersection(park)
    paved = garden.paving().intersection(park).difference(wet)
    g.group('D3 · 园界与万寿山')
    grass = 'soil:#757843' if year=='2017' else 'soil:#64763c'
    g.paving(park.difference(wet).difference(paved.buffer(-.08)),.039,grass)
    garden.terrain(g)
    g.group('D3 · 水面与园路')
    # No overlapping opaque water surfaces. Build a shallower border and a deep core.
    inner = wet.buffer(-1.7)
    g.paving(wet.difference(inner),.062,'water:#486d66')
    g.paving(inner,.062,'water:#3c625b')
    route = paved.simplify(.004)
    margin = route.buffer(-.35)
    g.paving(route.difference(margin),.08,'stone:#938e83')
    g.paving(margin,.08,'concrete:#b4ada1')
    verge(g,route,.029,.08,'stone:#776e63')
    verge(g,park,GROUND,.039,'soil:#705742')


def delineate(g, year):
    # Traffic signals span the vehicle lanes. Do not extend into pedestrian cutouts.
    red = 'screen:#b73919'
    paint = 'paint:#d2d1c9'
    for x,y,a,w in [(-21,17,.05,13),(-16,-21,pi-.16,11),(423,-108,0,9)]:
        with g.at(x,y,-.056,a):
            g.cyl(0,0,3.53,.174,7.1,'metal:#7a7c78',26,.108)
            g.cyl(0,0,.162,.26,.325,'steel:#84847b',22)
            g.beam((0,0,6.83),(w,0,6.83),.112,'metal:#88857e',16)
            g.beam((0,0,5.93),(2.43,0,6.83),.061,'metal:#84817a',12)
            for t in [.48,.92]:
                g.box(w*t,-.17,6.16,.451,.237,1.292,'plastic:#232627')
                for i in range(3):
                    h = 5.762+.39*i
                    g.beam((w*t,-.295,h),(w*t,-.32,h),.162,
                           red if i==2 else 'plastic:#103737',20)
                    for k in range(15):
                        def v(n,off):
                            ang = (n/15.-.5)*pi*1.16
                            return w*t+.174*sin(ang),-.3-off*(.19+.075*cos(ang)),h+.174*cos(ang)
                        g.face([v(k,0),v(k+1,0),v(k+1,1),v(k,1)],'metal:#2c3131')
    for k in range(19,263,3):
        # Central separator between the digitised north and south lanes.
        x = -.038*k-5
        with g.at(x,k,ASPHALT,.04):
            g.cyl(0,0,.519,.054,1.038,paint,10)
            g.cyl(0,0,.059,.142,.118,'concrete:#ada898',10)
            g.cyl(0,0,1.05,.063,.03,'metal:#b6b0a3')
            for z in (.194,.924):
                g.box(0,1.5,z,.065,3.,.061,paint)
            for j in range(12):
                g.box(0,.118+j*.25,.555,.033,.032,.688,paint)


def lanes(g, year):
    paint = 'paint:#dad9cd'
    for prop,line in district.roads:
        w = district.width(prop)
        if w<8 or prop['highway']=='pedestrian':
            continue
        for j in range(2,int(line.length)-1,5):
            q = line.interpolate(j)
            if not district.frame.buffer(-3).contains(q):
                continue
            if any(q.distance(other)<district.width(t)/2+2.1 for t,other in district.roads if prop!=t):
                continue
            nxt = line.interpolate(j+1)
            a = atan2(nxt.y-q.y,nxt.x-q.x)
            with g.at(q.x,q.y,ASPHALT+.0015,a):
                g.box(0,0,0,2.895,.141,.003,paint if prop.get('oneway') else 'paint:#c7953c')
                for side in (-1,1):
                    g.box(0,side*(w/2-.43),0,4.997,.138,.003,paint)
    for x,y,a,w in [(-4,19,0,20),(-10,-16,-.12,20),(-13.15,.94,1.425,16),
                     (434,-150,1.18,16),(421,-126,-.42,12),(402,-155,.81,14),(-18,300,-.06,18)]:
        with g.at(x,y,ASPHALT+.0006,a):
            for j in range(-w//2+1,w//2):
                g.box(j,0,0,.55,5.4,.0012,paint)
    delineate(g,year)


def build(g,year):
    holes = openings(year)
    frame, road = district.frame,district.asphalt
    # Close the three-way flare seen in the west junction. The southbound
    # taxi and near lanes are intersected with E17 ray measurements.
    road = road.union(Polygon([(-22.7,8.35),(-18.99,12.32),(-7.12,12.18),
                               (4.445,10.415),(3.286,-12.238),(-18.815,-14.62),
                               (-22.924,-4.499)]))
    g.group('D3 · 城市地表 · 地下通道开洞')
    g.paving(frame.difference(holes),GROUND,'concrete:#bcb3a0')
    # Keep the closed base slab below the lowest public level, never across a stair.
    g.box(*frame.centroid.coords[0],-7.85,671,603,.42,'concrete:#746957')
    verge(g,frame,-7.67,GROUND,'soil:#97846c')
    g.group('D3 · 道路 32 段 · 沥青与路缘')
    envelope = road.buffer(2.18).intersection(frame)
    g.paving(envelope.difference(holes),-.077,'concrete:#bcb8ae')
    g.paving(road.difference(holes),ASPHALT,'asphalt:#575653')
    # At the west flare the coarse pedestrian envelope overlaps both
    # active lanes. Trim only that crossing, keeping the dated apron above.
    cut = road.intersection(box(-26,-26,10,20))
    walk = district.ped.difference(cut).difference(holes)
    g.paving(walk,-.014,'granite:#887b6a')
    lip = walk.boundary.intersection(cut.boundary)
    for seg in getattr(lip,'geoms',[lip]):
        if seg.geom_type != 'LineString':
            continue
        for a,b in zip(seg.coords,seg.coords[1:]):
            if hypot(a[0]-b[0],a[1]-b[1])>.0004:
                g.face([(*a,ASPHALT),(*b,ASPHALT),(*b,-.014),(*a,-.014)],
                       'stone:#877968')
    verge(g,road.difference(holes),-.077,ASPHALT,'stone:#887f74')
    g.group('D3 · 道路标线及信号灯')
    lanes(g,year)
    garden_grade(g,year,holes)
    print('Open area m2',round(holes.area,4))
    assert abs(holes.area-(254.736 if year=='2025' else 0))<.0001

"""Traffic observed in the west view and supplementary positions on through roads.
Fitting and point uncertainty: v3/research/traffic. Road centrelines © OSM
contributors, ODbL 1.0, see v2/research. Positions outside E17 are illustrative.
"""
from math import atan2, hypot, pi, sin, cos
from random import Random
from shapely import Point, Polygon, box, LineString
from shapely.affinity import rotate, translate
from shapely.ops import unary_union
from traffic_detail import Vehicle,MAIN
from traffic_forms import WHITE,TAXI

IVORY='auto:#dfddd6'
PEARL='auto:#efeee9'
CHARCOAL='auto:#44474b'
BLACK='auto:#171b20'
BLUE='auto:#22293b'
WINE='auto:#671e28'
GREEN='auto:#3f6a70'
BEIGE='auto:#928372'
LIGHT='auto:#b8b8af'
SILVER='auto:#a6aaab'
GRAY='auto:#696d71'
TEAL='auto:#759b99'
RED='auto:#b32b2e'

# Ordered by visual prominence, not depth. Coordinates give the middle of the
# two axles. Local x points forward, thus negative headings head south.
E17={
 'main':MAIN,
 'grey':Vehicle('02 · 深灰轿车','saloon',CHARCOAL,(-9.135,-7.343),-1.906,2.577,1.799,1.302,1,1),
 'blue':Vehicle('03 · 右缘蓝黑轿车','saloon',BLUE,(-14.275,-10.568),-1.773,2.749,1.795,1.354,1,2),
 'silver':Vehicle('04 · 银色轿车','saloon',LIGHT,(-6.692,-13.115),1.837,2.642,1.766,1.326,1,0),
 'white':Vehicle('05 · 白色轿车','saloon',PEARL,(-3.415,-9.37),1.59,2.785,1.817,1.396,1,1),
 'yellow':Vehicle('06 · 远侧黄银出租车','cab',TAXI,(-.812,-13.55),1.62,2.583,1.693,1.345,1,0),
 'left_wagon':Vehicle('07 · 左侧白色越野车','suv',IVORY,(-4.214,2.469),1.736,2.78,1.813,1.546,1,2),
 'near_wagon':Vehicle('08 · 前景白色旅行车','estate',WHITE,(-17.42,-.589),-1.81,2.58,1.862,1.324,1,3),
 'near_nose':Vehicle('09 · 左缘白色轿车','saloon',PEARL,(-14.093,5.665),-1.778,2.697,1.859,1.381,1,2)
}

# The September 2025 station pictures show the adjoining footpaths, not this
# entire junction. Do not retain a particular taxi livery or the 2017 queue.
S25={
 'east1':Vehicle('01 · 北行白色越野车','suv',PEARL,(-1.834,-16.708),1.402,2.738,1.869,1.63,1,1),
 'east2':Vehicle('02 · 北行浅青轿车','saloon',TEAL,(-5.372,-22.692),1.361,2.747,1.809,1.438,1,4),
 'east3':Vehicle('03 · 北行白色轿车','saloon',IVORY,(1.262,7.745),1.519,2.695,1.816,1.398,1,1),
 'west1':Vehicle('04 · 南行银色轿车','saloon',SILVER,(-10.133,13.458),-1.542,2.543,1.723,1.35,1,2),
 'west2':Vehicle('05 · 南行蓝色轿车','saloon',BLUE,(-12.525,-3.619),-1.728,2.704,1.787,1.413,1,1),
 'west3':Vehicle('06 · 南行黑色越野车','suv',BLACK,(-14.421,-11.873),-1.754,2.795,1.937,1.736,1,1),
 'west4':Vehicle('07 · 南行白色旅行车','estate',WHITE,(-14.283,6.983),-1.616,2.68,1.856,1.546,1,3)
}

def footprint(spec,mirrors=True):
    """A conservative union of body and extended mirrors, for layout checks."""
    sx,sy,_,_=spec.dimensions()
    body=box(-2.35*sx,-spec.breadth/2,2.255*sx,spec.breadth/2)
    if mirrors:
        body=body.union(box(.406*sx,-1.045*sy,.794*sx,1.045*sy))
    return translate(rotate(body,spec.bearing,origin=(0,0),use_radians=True),*spec.center)

def avoid(year):
    # Signal posts, camera, separator, steps and the approach to the pavilion.
    points=[(-21,17),(-16,-21),(423,-108),(-22.419,3.537),(.975,-8.084)]
    shapes=[Point(*p).buffer(.57) for p in points]
    shapes.extend([LineString([(-5.722,19),(-15.072,265)]).buffer(.245),
                   LineString([(5.4,-15.),(5.4,11)]).buffer(.4)])
    if year=='2025':
        shapes.extend([box(-47,-50,-34,-18),box(9,-49,23,-18),box(11,92,27,128)])
    return unary_union(shapes)

def west(year):
    return E17 if str(year)=='2017' else S25

def outbound(year,entrance):
    import district as d
    year=str(year)
    rng=Random(1057+int(year))
    paints=[BLACK,CHARCOAL,BLACK,BLACK,GRAY,WHITE,IVORY,PEARL,WHITE,
            LIGHT,BLUE,BEIGE,LIGHT,WINE,SILVER,RED]
    if year=='2025':paints.extend([WHITE,TEAL,GREEN,PEARL])
    obstacles=[avoid(year),box(-24,-25,5.45,20),d.ped.buffer(.075)]
    obstacles.extend(footprint(spec) for spec in entrance)
    for prop,line in d.roads:
        if prop['highway'] not in ('primary','secondary','tertiary'):continue
        # In the western divided carriageways bias away from the median.
        one=prop.get('oneway')=='yes'
        gap={'primary':17,'secondary':21,'tertiary':29}[prop['highway']]
        i=rng.uniform(11,23)
        while i<line.length-5.:
            at=i
            i+=rng.uniform(.72,1.4)*gap
            q=line.interpolate(at)
            if not d.frame.contains(q):continue
            if any(q.distance(other)<d.width(t)/2+4.2 for t,other in d.roads if prop!=t):continue
            p=line.interpolate(at+1.)
            a=atan2(p.y-q.y,p.x-q.x)
            if not one and rng.random()>.5:a+=pi
            lane=d.width(prop)*.211+rng.uniform(-.194,.19)
            if one and rng.random()>.62:lane=-lane
            x,y=q.x+lane*sin(a),q.y-lane*cos(a)
            kind=rng.choice(['saloon','saloon','saloon','estate','suv'])
            h={'saloon':1.439,'estate':1.531,'suv':1.665}[kind]
            design=rng.randrange(4)
            spec=Vehicle('',''+kind,rng.choice(paints),(x,y),a,rng.uniform(2.49,2.8),
                         rng.uniform(1.73,1.882),h+rng.uniform(-.057,.074),0,design)
            shape=footprint(spec)
            if not d.asphalt.contains(shape):continue
            if any(v.distance(shape)<.486 for v in obstacles):continue
            obstacles.append(shape)
            yield spec

def fleet(year):
    near=list(west(year).values())
    return near+list(outbound(year,near))

"""Street network, summer vegetation proxy and Overture building envelopes."""
from math import *
from random import Random
import json
from pyproj import Transformer
from PIL import Image
from shapely.geometry import LineString,Point,Polygon
from shapely.ops import unary_union
from shapely.geometry.polygon import orient
from survey import *
import trees,life

walk=next(l.reverse() for p,l in roads if p['osm_id']=='744523157')
def station(s,offset=0):
    p,q=walk.interpolate(s),walk.interpolate(s+.03)
    a=atan2(q.y-p.y,q.x-p.x)
    return p.x-offset*sin(a),p.y+offset*cos(a),a

def width(p):
    return {'744523157':35,'841180688':8,'1078707038':6,'70954928':13,'121164581':14}.get(p['osm_id'],
        {'tertiary':10,'primary':10,'secondary':8.5,'residential':6.5,'service':4}.get(p['highway'],6))
def split(sh):
    if sh.is_empty:return
    if sh.geom_type=='Polygon':yield sh
    else:
        for i in getattr(sh,'geoms',[]):yield from split(i)
def fill(g,sh,z,h,c,top=None):
    g.paving(sh,z+h,top or c)
    for pol in split(sh):
        for ring in (orient(pol).exterior,*pol.interiors):
            for x,y in zip(ring.coords,list(ring.coords)[1:]):
                g.face([(*x,z),(*y,z),(*y,z+h),(*x,z+h)],c)
asphalt=unary_union([l.buffer(width(p)/2) for p,l in roads if p['highway']!='pedestrian'])&frame
ped=walk.buffer(17.5,cap_style=2)
cover=unary_union([asphalt,ped,park,fudi]+[l.buffer(3) for p,l in roads if p['highway']=='pedestrian'])
def ground(g,stage):
    g.group('01 · 城市地表')
    x,y=frame.centroid.coords[0]
    g.box(x,y,-3.12,671,603,6,'#9d988b')
    g.paving(frame,-.09,'#c0b9aa')
    g.group('02 · 道路 32 段')
    g.paving(asphalt.buffer(2.1)&frame,-.077,'#cbc8be')
    g.paving(asphalt,-.063,'#515456')
    g.paving(ped,-.014,'#c6bba7')
    if not stage:return
    for p,l in roads:
        if width(p)<8 or p['highway']=='pedestrian':continue
        for j in range(2,int(l.length)-1,5):
            q=l.interpolate(j)
            if not frame.buffer(-2).contains(q) or any(q.distance(other)<width(t)/2+1 for t,other in roads if p!=t): continue
            u=l.interpolate(j+1)
            a=atan2(u.y-q.y,u.x-q.x)
            with g.at(q.x,q.y,-.056,a):
                g.box(0,0,0,2.85,.14,.009,'#f1eee3' if p.get('oneway') else '#eec465')
                for side in (-1,1):g.box(0,side*(width(p)/2-.4),0,5.08,.14,.01,'#e8e6df')
    for x,y,a,w in [(-4,19,0,20),(-10,-16,-.12,20),(-24,7,1.27,17),(434,-150,1.18,16),(421,-126,-.42,12),(402,-155,.81,14),(-18,300,-.06,18)]:
        with g.at(x,y,-.044,a):
            for j in range(-w//2+1,w//2):g.box(j,0,0,.55,5.4,.01,'#eae6db')
    if stage>=2:
        for k in range(20,260,3):
            with g.at(-5-.038*k,k,0,.04):
                g.cyl(0,0,.51,.052,1.1,'#e9ebe6',6)
                for z in (.17,.94):g.box(0,1.5,z,.065,3,.07,'#edeeeb')
                for j in range(12):g.box(0,.21+j*.23,.56,.036,.036,.77,'#cdd0c9')
        for x,y,a,w in [(-22,21,0,13),(-16,-22,pi,11),(423,-108,0,9)]:
            with g.at(x,y,0,a):
                g.cyl(0,0,3.53,.167,7.1,'#595a56')
                g.box(w/2,0,6.83,w,.22,.25,'#57574f')
                for t in [.51,.92]:
                    g.box(w*t,0,6.16,.56,.49,1.57,'#232623')
                    for i,c in enumerate(('#486652','#8b6136','#db3322')):
                        g.beam((w*t,-.23,5.7+.46*i),(w*t,-.31,5.7+.46*i),.177,c)
    if stage>=3:
        import boulevard
        for p,l in roads:
            if p['highway'] not in ('primary','secondary','tertiary'):continue
            for k in range(9,int(l.length)-4,24):
                q=l.interpolate(k)
                if not frame.buffer(-4).contains(q) or any(q.distance(t)<width(pp)/2+4 for pp,t in roads if p!=pp):continue
                s=l.interpolate(k+1);a=atan2(s.y-q.y,s.x-q.x)
                with g.at(q.x+2*sin(a),q.y-2*cos(a),-.06,a):
                    boulevard.car(g,k+int(p['osm_id']))

def urban(g,stage,exclude):
    used=[];r=Random(890)
    cut=cover.buffer(.45).union(exclude)
    for p,original in footprints:
        ident=p['overture_id']
        core=original.intersection(frame.buffer(-.4)).difference(cut)
        for sh in split(core):
            if sh.area<44 or sh.area/original.area<.32:continue
            sh=orient(sh.simplify(.16))
            x,y=sh.centroid.coords[0]
            n=(r.choice([2,3,4]) if sh.area<160 else r.choice([4,5,6])) if sh.area<800 else r.choice([5,6,7])
            n=int(p.get('num_floors') or n)
            height=float(p.get('height') or n*3.12)
            used.append([ident,int(sh.area),n,'source' if p.get('height') or p.get('num_floors') else 'estimated'])
            g.group('03 · 周边建筑轮廓 '+str(int((x+105)//140))+'-'+str(int((y+248)//160)))
            wall=r.choice(['#d0c4b1','#dbd7cf','#ecd9bf','#c4baa9','#b2a798','#decbb4'])
            roof=r.choice(['#8e8981','#99796d','#888883','#8b7974','#65747b','#6d6863'])
            fill(g,sh,-.07,height,wall,roof)
            if stage==0:continue
            inner=sh.buffer(-.46)
            if n>4 and not inner.is_empty:
                fill(g,sh.difference(inner),height-.07,.69,wall)
                if inner.contains(box(x-2,y-2,x+2,y+2)):g.box(x,y,height+1.17,4,4,2.46,wall)
            pts=list(sh.exterior.coords)
            for u,v in zip(pts,pts[1:]):
                dx,dy=v[0]-u[0],v[1]-u[1];d=hypot(dx,dy)
                if d<3.1:continue
                with g.at(*u,0,atan2(dy,dx)):
                    g.box(d/2,0,height-.23,d,.44,.28,'#ece8de')
                    N=max(1,int(d/3.45))
                    for j in range(N):
                        wx=d/N*(j+.5)
                        for k in range(n):
                            z=(k+.53)*height/n
                            c=r.choice(['#71828a','#4a5961','#566271','#829196','#4e606a'])
                            g.box(wx,-.063,z,2,.14,1.68,c)
                            if stage>=2 and d>7:
                                g.box(wx,-.145,z,.081,.06,1.67,wall)
                                g.box(wx,-.145,z-.85,2.26,.42,.096,wall)
                                if j%4==1 and k:
                                    g.box(wx,-.49,z-.85,3,1.22,.21,wall)
                                    g.box(wx,-1.04,z-.36,3,.1,.86,'#abb1ac')
    return used

def summer(g,stage,taken):
    """Use the summer image's visible green dominance as a broad canopy mask."""
    if stage<2:return 0
    g.group('04 · 夏季植被 · 街坊')
    img=Image.open(M/'observations/20260726_TCI.tif')
    gps=Transformer.from_crs(32651,4326,always_xy=True)
    mask=cover.buffer(1.2).union(taken).union(unary_union([p for _,p in footprints]).buffer(1.5))
    r=Random(265);count=0
    for j in range(img.height):
        for i in range(img.width):
            red,green,blue=img.getpixel((i,j))
            if green<red+5 or green<blue+2:continue
            lon,lat=gps.transform(240875+10*i,3534295-10*j)
            x=(lon-OX)*KX;y=(lat-OY)*KY
            if not frame.buffer(-3).contains(Point(x,y)) or mask.contains(Point(x,y)):continue
            with g.at(x,y):trees.tree(g,9000+count,r.uniform(6,12))
            count+=1
    return count

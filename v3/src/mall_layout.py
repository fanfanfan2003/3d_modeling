"""Survey stationing for public space. Positive t is towards Fudi."""
from math import sin,cos,atan2,hypot,tan,pi
from bisect import bisect
from district import walk
import json
from pathlib import Path

POINTS = list(walk.coords)
LENGTHS = [0.]
ANG = []
for a,b in zip(POINTS,POINTS[1:]):
    dx,dy = b[0]-a[0],b[1]-a[1]
    LENGTHS.append(LENGTHS[-1]+hypot(dx,dy))
    ANG.append(atan2(dy,dx))
JOINT = [0.]+[tan((b-a)/2) for a,b in zip(ANG,ANG[1:])]+[0.]
LEVEL = .030
START = 9.35
END = LENGTHS[-1]-3.201
CAMPHOR = (19.74,-13.88)
SHELTERS = (169.,226.,289.)
SEATS = (81.,112.6,183.,204.3,246.,269.,319.,337.,384.)


def xy(s,t=0):
    j = max(0,min(bisect(LENGTHS,s)-1,len(ANG)-1))
    a = ANG[j]
    alpha = (s-LENGTHS[j])/(LENGTHS[j+1]-LENGTHS[j])
    x = s-LENGTHS[j]+t*((1.-alpha)*JOINT[j]-alpha*JOINT[j+1])
    return (POINTS[j][0]+x*cos(a)-t*sin(a),
            POINTS[j][1]+x*sin(a)+t*cos(a),a)


def camera_at(p,q,lens,ratio=1.6,*dof):
    def v(loc):
        return (*xy(*loc[:2])[:2],loc[2]+LEVEL)
    return (v(p),v(q),lens,ratio,*dof)


def trees(year):
    plantlist = json.loads(Path('v2/model/jiangyin-'+year+'-plants.json').read_text())
    for x,y,z,h,kind,angle,key in plantlist:
        # Removed V2 proxies inside the new gate, spring, and transit entrance.
        if key in ('south park 0','south park 1','south park 13','south park 14','south park 30',
                   'south park 29','south park 27') or (x,y)==(203,-19):
            continue
        if key=='220' and kind=='pine' and x<12 and y<0:
            continue
        if key=='square camphor':
            x,y = CAMPHOR
            z,h = .069,14.51
        elif key in ('44','68','387','16080','16081','16082') and abs(z-.03)<.012:
            move = {'16081':(44.31,-3.166),'16082':(30.91,-1.53)}
            x,y = move.get(key,(x,y))
            z = LEVEL
        elif abs(z-.036)<.0005 and kind=='street':
            z = LEVEL
        yield [x,y,z,h,kind,angle,key]


def wells(year):
    for x,y,z,h,k,a,name in trees(year):
        if z==LEVEL and k=='street':
            radius = (2.455 if name=='387' else 1.784 if name.startswith('1608') else 1.612)
            yield x,y,a,radius,name,h


def fixtures(year):
    for x,y,a,r,key,h in wells(year):
        d = walk.project(__import__('shapely').Point(x,y))
        if d<75:
            if year=='2025' and key in ('44','68'):
                yield x-4.02*cos(a),y-4.02*sin(a),a,'flared'
            continue
        if int(key)%2:
            continue
        off = r+2.492
        style = 'wing' if year=='2025' and 120<d<319 else 'flared'
        yield x-off*cos(a),y-off*sin(a),a,style

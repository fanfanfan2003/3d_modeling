"""Moving and parked vehicles in the two seasonal reconstructions.
The December 2017 cab is constrained in clock_west. Other placements, especially
September 2025, describe plausible traffic only. See ../research/traffic.
"""
from dataclasses import dataclass
from functools import lru_cache
from math import cos,sin,pi
import numpy as np
from clock_detail import CAMERAS as CLOCK
from mesh import Mesh
from traffic_forms import TAXI, WHITE

ROAD=-.063
PAINT='auto:#01010a'
@dataclass(frozen=True)
class Vehicle:
    label:str
    kind:str
    paint:str
    center:tuple
    bearing:float
    wheelbase:float=2.5889
    breadth:float=1.698
    height:float=1.383
    detail:int=1
    design:int=0
    def pt(self,x,y,z):
        a=self.bearing
        return self.center[0]+x*cos(a)-y*sin(a),self.center[1]+x*sin(a)+y*cos(a),z+ROAD
    def camera(self,eye,at,lens,ratio=1.5):
        return self.pt(*eye),self.pt(*at),lens,ratio
    def dimensions(self):
        # Keep the tyres circular. Only the sheet metal above the wheel arches
        # is stretched in height when fitting a second car body.
        wagon=self.kind in ('estate','suv')
        sx=self.wheelbase/2.5889
        sy=self.breadth/(1.726 if wagon else 1.698)
        nominal=1.613 if wagon else (1.383 if self.kind=='cab' else 1.436)
        base=.75 if wagon else .672
        sz=(self.height-base*sx)/(nominal-base)
        return sx,sy,sz,base

MAIN=Vehicle('01 · 西口黄色出租车','cab',TAXI,(-10.7255,1.1257),-1.687187,detail=2)
CAMERAS={
    'traffic_west':CLOCK['clock_west'],
    'traffic_taxi':MAIN.camera((.134,-6.73,1.328),(-.062,0.,.816),39),
    'traffic_threequarter':MAIN.camera((4.733,-4.32,1.52),(.112,0.,.773),36),
    'traffic_cabdoor':MAIN.camera((-.558,-2.726,.889),(-.184,-.843,.711),41),
    'traffic_tire':MAIN.camera((1.61,-1.872,.482),(1.3,-.756,.3),39),
    'traffic_steelrim':MAIN.camera((-1.72,-2.077,.417),(-1.29,-.756,.302),41),
    'traffic_sign':MAIN.camera((.018,-2.944,1.83),(-.327,0.,1.437),53),
    'traffic_driver':MAIN.camera((-.132,.316,1.129),(.471,.203,.792),17),
    'traffic_seats':MAIN.camera((-.791,.017,1.127),(.281,0.,.894),18),
}

@lru_cache(maxsize=18)
def prototype(kind,level,design,near_estate=False):
    from traffic_body import Coach
    from traffic_cabin import Cabin
    from traffic_wheels import wheels
    from traffic_taxi import livery
    c=Coach(kind,PAINT,level,design)
    m=Mesh()
    if near_estate:
        from traffic_estate import RearQuarter
        glasshouse=RearQuarter(c)
    else:
        glasshouse=Cabin(c)
    c.shell(m)
    glasshouse.build(m)
    wheels(m,c.cab,c.wagon,level,design)
    if c.cab:livery(m,c)
    v=np.array(m.v)[:,[0,2,1]]*[1.,-1.,1.]
    # Cache local geometry once per vehicle family.
    return v,m.f,m.c

def vehicle(g,spec):
    p,faces,colors=prototype(spec.kind,spec.detail,spec.design,
                              spec.label=='08 · 前景白色旅行车')
    sx,sy,sz,r=spec.dimensions()
    v=p*np.array([sx,sy,sx])
    v[:,2]+=np.maximum(0.,p[:,2]-r)*(sz-sx)
    with g.at(*spec.center,ROAD,spec.bearing):
        g.geom(v.tolist(),faces,spec.paint)
        g.c[-len(colors):]=[spec.paint if c==PAINT else c for c in colors]

def build(g,year):
    # The integrated scene supplies all street paving, including the western
    # intersection apron. These groups can be disabled independently.
    from traffic_flow import fleet
    year=str(year)
    distant=False
    for spec in fleet(year):
        if spec.label:
            g.group('T3 · '+year+' · '+spec.label+' · 光顺')
        elif not distant:
            g.group('T3 · '+year+' · 外围车流示意 · 光顺')
            distant=True
        vehicle(g,spec)

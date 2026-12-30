"""Public entrance package. See ../research/park before using the inferred east room."""
from math import cos, sin
from park_gate import gate
from park_interior import rooms
from park_plaza import paving, portal, relief
from park_green import vegetation

REPLACE=['中山公园 · 南口 · 石坊与仪门']
A=-.148
PLINTH=.421
DATUM=.082
GAP=16.8  # Stone span to Yimen centre. Independent of the district's ENU transform.


def world(p,center=GAP):
    x,y,z=p
    y+=center
    return (57.2+x*cos(A)-y*sin(A),-2.1+x*sin(A)+y*cos(A),DATUM+PLINTH+z)


def angle(p,q,lens,ratio=1.5):
    return world(p),world(q),lens,ratio


CAMERAS={
    'park_front':angle((.13,-19.545,1.405),(.072,0,3.66),23.44,1280/850),
    'park_side':angle((21.807,-12.162,1.526),(3.9,-.26,3.511),32.47,4/3),
    'park_walk':angle((-.125,-10.101,1.843),(-.002,0,2.64),42.32,.75),
    'park_lantern':angle((-.810,-8.866,1.774),(.286,0,1.894),65.368,.563),
    'park_entrance':angle((.248,-9.371,1.612),(0,-.989,2.24),31),
    'park_plaque':angle((.933,-6.328,1.772),(.06,-3.447,3.317),70),
    'park_frame':angle((-2.20,-.028,1.55),(2.314,0,4.674),22.95),
    'park_detail':angle((-2.452,4.94,1.679),(-2.425,3.15,3.428),34),
    'park_window':angle((9.901,-10.601,1.67),(5.972,-3.13,1.927),30),
    'park_interior':angle((5.893,-1.494,1.856),(8.876,.041,1.589),19.2),
    'park_read':angle((10.612,-1.986,1.771),(6.091,.641,1.571),22),
    'park_room':angle((3.073,1.958,1.814),(7.818,-.907,1.543),20),
    'park_roof':angle((2.589,-6.098,5.252),(.704,-3.024,4.135),48),
    'park_lion':angle((7.39,-GAP-6.79,1.161),(4.543,-GAP-2.75,.925),34),
    'park_marker':angle((12.03,-6.45,1.59),(10.846,-4.082,.823),46),
    'park_pass':angle((.22,-2.92,1.614),(.15,2.98,1.685),23),
    'park_chair':angle((7.664,-2.37,1.653),(9.013,.162,1.319),22),
    'park_arch':angle((8.19,-GAP-10.01,1.25),(0,-GAP+5.1,3.035),23.91,1280/850),
}


def build(g,year):
    with g.at(57.2,-2.1,DATUM,A):
        paving(g,GAP,PLINTH)
        portal(g,PLINTH)
        relief(g)
        vegetation(g,GAP,PLINTH,year)
        with g.at(0,GAP,PLINTH):
            gate(g,year)
            rooms(g,year)


# Walk in from the south. Both routes have a constant camera direction at the
# critical thresholds. The wing route bends gently around the open door leaf.
PATHS={
    'park_walk':[
        (world(p),world(q),f) for p,q,f in (
            ((.113,-14.597,1.615),(2.461,-3.137,2.473),24.5),
            ((2.508,-10.751,1.615),(4.755,-3.066,2.309),24.0),
            ((4.941,-6.932,1.615),(5.981,-2.765,1.926),22.8),
            ((6.013,-4.406,1.615),(6.116,-1.139,1.672),21.2),
            ((6.171,-3.106,1.882),(5.939,-.731,1.819),20.0),
            ((5.872,-1.954,1.887),(6.38,.85,1.683),19.5),
            ((5.764,-.732,1.887),(7.76,1.563,1.607),19.5),
            ((5.817,.25,1.887),(8.807,1.268,1.463),20.5),
        )],
    'park_passage':[
        (world(p),world(q),24.0) for p,q in (
            ((-.24,-15.276,1.615),(.0,-3.213,2.285)),
            ((-.13,-12.165,1.615),(.0,-2.408,2.385)),
            ((.034,-9.343,1.615),(.116,-1.033,2.281)),
            ((.132,-6.411,1.615),(.219,.312,2.11)),
            ((.239,-3.245,1.615),(.269,2.683,1.779)),
            ((.264,-.049,1.615),(.213,5.784,1.673)),
            ((.195,3.161,1.615),(.124,9.212,1.641)),
        )]
}

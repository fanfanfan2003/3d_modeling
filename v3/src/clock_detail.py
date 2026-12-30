"""The two commercial corners opposite one another at Hongqiao Road.
All transforms are in metres, in the same ENU frame as station_detail.py.
"""
from math import radians, cos, sin, tan, atan2

REPLACE=['20 · 华联商厦','20 · 人民商场']
TOWER=(65.23,-89.75,radians(166.435))
BOW=(71.731,-65.779,radians(262.675))

_t=radians(28.5)
MALL=(-41.4+25.4*sin(_t),65-19.18*cos(_t),atan2(19.18*sin(_t),25.4*cos(_t)))

def local(frame, x,y,z):
    u,v,a=frame
    return (u+x*cos(a)-y*sin(a),v+x*sin(a)+y*cos(a),z)

def view(p,q,lens,frame=BOW):
    return local(frame,*p),local(frame,*q),lens

def survey():
    x,y,z=-22.419,3.537,1.828
    a=radians(116.371)
    return ((x,y,z),(x+100*sin(a),y+100*cos(a),z+100*tan(radians(13.317))),
            29.167,4/3,None,5.6,-.767)

CAMERAS={
    'clock_west':survey(),
    'clock_bow':view((-10.8,-50.8,1.74),(4.8,.8,22.7),20),
    'clock_face':view((11.1,-25.8,52.6),(0,-5.95,53.94),43,TOWER),
    'clock_gable':view((-7.1,-22.1,32.9),(-.5,-.12,32.7),32),
    'clock_corner':view((24.3,-22.6,4.3),(11.7,-2.11,15),28),
    'clock_sign':view((-1.16,-19.8,11.76),(0,-.46,17.96),24),
}
CAMERAS.update({
    'clock_doors':view((-2.8,-11.67,1.69),(-.672,.19,3.277),25),
    'clock_counter':view((-.709,1.485,1.933),(-3.305,8.194,1.893),19),
    'clock_hall':view((.214,10.902,2.016),(-.719,2.542,1.843),20),
    'clock_showcase':view((-4.066,3.307,1.599),(-4.138,4.012,1.371),46),
    'clock_window':view((2.243,-3.418,1.593),(4.954,2.453,1.714),24),
})
PATHS={'clock_walk':[
    view((-3.79,-16.114,1.644),(-.672,-.209,5.871),24),
    view((-1.621,-6.233,1.644),(-.678,.771,3.051),24),
    view((-.823,-1.757,1.644),(-.593,4.793,2.123),23),
    view((-.719,-.851,1.955),(-.542,5.999,1.918),23),
    view((-.641,1.701,1.978),(-.83,8.766,1.892),22),
    view((-.767,4.611,1.978),(-1.061,10.654,1.84),22),
    view((-.821,7.321,1.978),(-1.099,13.391,1.784),23),
    view((-.765,10.003,1.978),(-1.111,15.346,1.907),23),
]}

CAMERAS.update({
    'people_corner':view((18.071,-61.31,1.82),(-.33,3.883,21.32),27,MALL),
    'people_entry':view((3.134,-17.432,1.636),(.514,.122,6.218),24,MALL),
    'people_sign':view((5.041,-25.519,6.703),(.61,.013,10.017),28,MALL),
    'people_lift':view((-12.371,-19.912,32.577),(.912,.094,32.631),24,MALL),
    'people_shop':view((-.501,1.019,1.874),(2.191,9.813,1.956),20,MALL),
    'people_rack':view((-1.124,3.006,1.817),(-3.427,4.471,1.356),33,MALL),
})
PATHS['people_walk']=[
    view((.792,-5.134,1.671),(.178,1.913,3.022),25,MALL),
    view((.287,-1.711,1.671),(.197,4.83,2.325),24,MALL),
    view((.188,-.941,1.84),(.225,5.798,2.136),24,MALL),
    view((.114,1.582,1.848),(.821,7.981,1.862),23,MALL),
    view((.052,4.672,1.848),(.471,10.471,1.746),23,MALL),
    view((-.113,7.846,1.848),(.421,13.792,1.812),23,MALL),
    view((-.057,10.411,1.848),(.181,15.172,1.915),24,MALL),
]

# The namespaced stations allow an isolated background to be checked without
# replacing any of the station team's cameras in the shared assembly.
from station_detail import CAMERAS as _station_cameras
for i,k in enumerate(('exit1','station','exit3'),1):
    CAMERAS['clock_ref'+str(i)]=_station_cameras[k]

def build(g,year):
    from clock_tower import tower
    with g.at(*TOWER[:2],0,TOWER[2]):
        tower(g,year)

    from clock_bow import hualian
    with g.at(*BOW[:2],0,BOW[2]):
        hualian(g,year)
        from clock_shop import shops, common, horology
        shops(g,year)
        g.group('C3 · 华联 · 一层零售空间 · 假设')
        with g.at(0,0,.348):
            common(g,year=='2017')
            if year=='2017':
                g.group('C3 · 华联 · 2017 钟表柜台 · 假设')
                horology(g)
            else:
                from clock_shop import digital
                g.group('C3 · 华联 · 2025 家电展台 · 假设')
                digital(g)
    from clock_people import people
    people(g,year)

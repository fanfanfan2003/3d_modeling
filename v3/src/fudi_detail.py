"""V3 Chengjiang Fudi. See ../research/fudi/README.md for evidence and limitations."""
from math import sin,cos
from fudi import COURTS,EDGE,SPRING
import fudi_spring
import fudi_retail
import fudi_site

REPLACE=('F00 ·','F04 ·','F03 ·','F01 · 福地十二栋 · 模型编号 4',
         'F02 · 外沿商铺 · 模型编号 13','F02 · 外沿商铺 · 模型编号 14')


def view(r,cam,aim,lens,aspect=1.5):
    x,y,w,d,a,*_=r
    def world(p):
        u,v,z=p
        v-=d/2
        return (x+u*cos(a)-v*sin(a),y+u*sin(a)+v*cos(a),z)
    return world(cam),world(aim),lens,aspect


def springs(cam,aim,lens):
    def pt(p):return (SPRING[0]+p[0],SPRING[1]+p[1],p[2])
    return pt(cam),pt(aim),lens,3568/2368


CAMERAS={
    'fudi_spring':springs((-7.45,0,1.60),(0,0,1.60),24),
    'fudi_rims':springs((4.0422,-.0725,2.3972),(.4927,.0594,.5578),23.1456),
    'fudi_stone':springs((-1.6151,1.6985,2.0113),(.5022,-.6373,-.4506),27.2809),
    'fudi_court':view(COURTS[3],(-23.2,-7.25,1.69),(-10.37,2.24,4.25),20),
    'fudi_store':view(COURTS[3],(-15.5,3.747,1.66),(-12.4,9.563,1.46),22),
    'fudi_outlet':view(EDGE[0],(-7.69,-9.46,1.68),(-4.2,.02,5.37),16.25),
    'fudi_east':view(EDGE[0],(-24.3,-13.91,1.681),(2.5,-.6,5.275),22.8),
    'fudi_window':view(EDGE[0],(-12.226,-6.29,1.659),(6.69,-.39,2.89),27),
    'fudi_display':view(EDGE[0],(-14.654,-4.896,1.69),(-8.163,.957,1.703),28),
    'fudi_fashion':view(EDGE[0],(-8.17,1.39,1.97),(-3.66,9.88,1.78),24),
    'fudi_jeweller':view(EDGE[1],(9,-9.65,1.58),(1,.04,3.65),26),
    'fudi_jewel_case':view(EDGE[1],(-4.149,2.611,1.742),(-6.113,3.776,1.064),42),
    'fudi_knit':view(EDGE[0],(-6.164,6.685,2.076),(-4.973,7.63,1.506),39),
    'fudi_ring':view(EDGE[1],(-5.185,3.082,1.635),(-6.10,3.284,1.054),59),
    'fudi_pull':view(EDGE[0],(-6.566,-1.73,1.895),(-7.461,-.536,1.644),35),
    'fudi_spring_marker':springs((-4.62,.09,1.23),(-2.733,.09,1.115),39),
}


# Smooth fly-through keyframes, same doorway and aisle in both eras.
PATHS={'fudi_walk':[view(EDGE[0],p,q,24)[:3] for p,q in (
    ((-10.78,-8.66,1.675),(-6.14,.896,4.188)),
    ((-9.49,-5.548,1.677),(-7.509,.653,2.955)),
    ((-8.432,-2.413,1.719),(-8.033,2.588,2.169)),
    ((-8.187,-1.333,2.041),(-8.136,3.415,1.928)),
    ((-8.175,.879,2.087),(-8.054,4.532,1.893)),
    ((-8.173,3.675,2.087),(-7.798,7.013,1.718)),
    ((-8.103,5.368,2.087),(-6.574,7.373,1.373)),
    ((-7.993,6.754,2.087),(-5.235,7.417,1.372)),
)]}


def build(g,year):
    old=str(year)=='2017'
    fudi_site.preserve(g,old)
    with g.at(*SPRING):
        fudi_spring.make(g,old)
    for r,type_ in ((COURTS[3],'court'),(EDGE[0],'outlet'),(EDGE[1],'gold')):
        x,y,w,d,a,*_=r
        with g.at(x,y,0,a):
            with g.at(0,-d/2):
                fudi_retail.shop(g,w,d,type_,old)

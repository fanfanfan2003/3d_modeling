"""Lower and middle boughs in the 2017 E17 view.

No relocation of a trunk, change to the shared roadside meshes or new tree
sites. Forks originate on the centreline of the actual trunks in canopy-2017.
Back and inner surfaces are hypotheses. World metres, z up.
"""
from math import sin,cos,tau,sqrt
from random import Random
import numpy as np
from canopy_detail import PHI,vec,tube,fork,treetop,BARK

WINTER = ('#333728','#393d27','#3e442a','#4b502f','#575a37','#666842','#77774d','#858155')
LEAF = ('#303c2a','#374229','#3e492b','#464f30','#545f39','#686f42','#757946','#848256')
# ID, two ring centres from the loaded instance, extent, shift, primary count.
SITES = (
    ('樟王', (19.703,-13.902,3.382), (19.615,-13.980,5.487),
     (6.21,6.64,13.39),(-.66,-1.26),19),
    ('16082',(30.952,-1.470,2.832),(30.999,-1.463,3.671),
     (3.69,4.29,9.13),(.18,-1.639),12),
    ('16081',(44.379,-3.160,3.118),(44.405,-3.190,4.044),
     (4.08,4.59,10.13),(-.12,-1.08),10),
    ('44',(43.961,-10.940,3.127),(43.972,-10.899,4.055),
     (4.29,4.21,9.91),(-.49,.42),11),
    ('16080',(46.973,-29.930,3.405),(47.043,-29.856,5.549),
     (5.106,5.423,13.14),(-.62,-.71),12),
)


def crown(g,key,lo,hi,span,offset,number):
    rng=Random('E17-'+key)
    king=key=='樟王'
    large=span[2]>11
    name='W3 · 西口冬冠 · '+key
    g.group(name+' · 枝干 · 光顺')
    sprays=[]
    x,y,top=span
    foot=np.array(lo)
    collar=np.array(hi)
    phase=rng.uniform(0,tau)
    z0=4.97 if large else 3.934
    for j in range(number):
        frac=(j+.45)/number
        angle=phase+j*PHI+rng.uniform(-.201,.201)
        base=foot+(collar-foot)*min(1.,frac*1.21)
        radial=(.956 if king else .934)*sqrt(1.-(.97*frac)**2)
        radial*=rng.uniform(.823,1.087)
        end=np.array([hi[0]+offset[0]+x*radial*cos(angle),
                      hi[1]+offset[1]+y*radial*sin(angle),
                      z0+(top-z0)*frac*.86+rng.uniform(-.46,.26)])
        # Lift the inner elbow to avoid an implausible fan of straight poles.
        width=(.117 if king else .078)*rng.uniform(.77,1.22)
        elbow=base*.52+end*.48+vec(angle+.5,.18,rng.uniform(-.23,.69))
        bark=rng.choice(BARK)
        fork(g,rng,base,elbow,width,.65*width,bark,8,.194)
        fork(g,rng,elbow,end,.71*width,.27*width,bark,7,.207)
        for k in range(7 if king else 5):
            origin=end if k>2 else elbow+(end-elbow)*(.227*k)
            a=angle+PHI*k+rng.uniform(-.41,.41)
            leg=rng.uniform(.734,1.419)*(1.23 if large else .87)
            tip=origin+vec(a,leg,rng.uniform(-.528,1.427))
            tip[2]=max(z0-.231,min(top-.663,tip[2]))
            b,c=fork(g,rng,origin,tip,width*.323,.015,bark,6,.121)
            for m in range(7 if king else 6):
                anchor=(b,c,c,tip,tip,tip,tip)[m]
                azimuth=a+PHI*(m+.74)
                lift=rng.uniform(-.677,.698)
                spread=rng.uniform(.365,.967) if large else rng.uniform(.336,.746)
                point=anchor+vec(azimuth,spread,lift)
                point[2]=max(z0-.764,min(top-.443,point[2]))
                middle=(anchor+point)*.5+vec(a,.073,.091)
                tube(g,[anchor,middle,point],[.012,.009,.004],4,bark)
                for k2 in range(6 if king else 5):
                    a2=azimuth+PHI*k2+.262
                    st=point if k2>1 else middle
                    q=st+vec(a2,rng.uniform(.173,.444),rng.uniform(-.278,.342))
                    level=round(2.7+(q[2]-z0)/(top-z0)*2.64+rng.uniform(-1.61,1.072))
                    g.beam(tuple(st),tuple(q),.0039,bark,4)
                    sprays.append((st,q,a2,level))
                    # A trailing spray below the primary foliage, with short
                    # internodes and smaller outward branchlets in the lee.
                    if k2 in (2,3,5):
                        drag=vec(a2+.53,rng.uniform(.214,.402),rng.uniform(-.393,.039))
                        foot2=q+drag
                        foot2[2]=max(3.674 if king else 2.951,foot2[2])
                        g.beam(tuple(q),tuple(foot2),.0038,bark,4)
                        sprays.append((q,foot2,a2-.77,level+1))
    treetop(g,name,rng,LEAF if key in ('樟王','44','16080') else WINTER,
            sprays,coarse=True)


def build(g):
    for site in SITES:
        crown(g,*site)

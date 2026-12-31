"""Branching reference trees and leaflet meshes. Origins at the soil line.

Blender shares each mesh across placements. The main street uses full curved
leaves, hairs on foreground objects are not simulated with billboard sprites.
"""
from math import cos,sin,pi,tau,sqrt,hypot
from random import Random
from mesh import ring
from mall_layout import trees
import numpy as np

GREEN = ('#3e592b','#47622f','#526c2f','#5a7634','#698338','#799341','#8fa44f','#9eaf60')
JADE = ('#34563c','#3c5b34','#436435','#517338','#628536','#738b46','#83a14f','#94aa60')
OCHRE = ('#52442d','#665338','#836428','#957138','#a78632','#bd9037','#cd9d43','#d4b25a')
PINE = ('#18362a','#1d3f2b','#274531','#275039','#385937','#4a6339','#607444','#6d8557')
BARK = ['bark:#544337','bark:#604f3e','bark:#63503d','bark:#565042','bark:#615645']
PHI = pi*(3.-sqrt(5.))


def vec(a,l,z=0):
    return np.array((l*cos(a),l*sin(a),z))


def tube(g,path,radii,n,color):
    p = np.asarray(path)
    tangent = np.gradient(p,axis=0)
    tangent /= np.maximum(np.linalg.norm(tangent,axis=1)[:,None],1.e-8)
    last = np.eye(3)[np.argmin(np.abs(tangent[0]))]
    coords = []
    faces = []
    for i,(direction,origin,radius) in enumerate(zip(tangent,p,radii)):
        last = last-np.dot(last,direction)*direction
        last /= max(1.e-8,np.linalg.norm(last))
        side = np.cross(direction,last)
        for k,(x,y) in enumerate(ring(n)):
            coords.append(origin+(last*x+side*y)*(radius*(1.+.054*sin(k*7.75))))
            if i:
                a,b = (i-1)*n+k,(i-1)*n+((k+1)%n)
                faces.append((a,b,b+n,a+n))
    faces.extend([range(n-1,-1,-1),range(len(coords)-n,len(coords))])
    g.geom(coords,faces,color)


def fork(g,rnd,p,q,r0,r1,col,n=6,depth=.14):
    curv = vec(rnd.random()*tau,depth,rnd.uniform(-.07,.036))
    a = .694*p+.306*q+curv
    b = .343*p+.657*q+curv*.71
    tube(g,[p,a,b,q],[r0,r0*.89,r0*.62,r1],n,col)
    return a,b


def treetop(g,key,rnd,palette,leaves,coarse=False,needle=False,deciduous=False):
    # One folded leaf comprises a central keel and four angled edges.
    g.group(key+' · 叶片')
    # Keep branch placement independent of foliage thinning. Vary leaf
    # retention by shoot, leaving small sky gaps inside the street crowns.
    thinning = Random('renmin-'+key)
    for origin,destination,phase,brightness in leaves:
        retain = thinning.uniform(.53,1.) if key.startswith('行道') else 1.
        q = destination-origin
        total = 13 if coarse else 22
        if needle:
            total = 17
        if deciduous:
            total = 2 if rnd.random()<.09 else 0
        for i in range(total):
            turn = phase+PHI*i+rnd.uniform(-.32,.32)
            span = .115 if not coarse else .184
            if needle:
                span = .14
            lng = rnd.uniform(.67,1.28)*span
            breadth = rnd.uniform(.265,.354)*lng if not needle else .127*lng
            t = (.06+rnd.random()*.93)
            p = origin+t*q
            dz = rnd.uniform(-.75,.66)
            if needle:
                dz = rnd.uniform(-.06,1.26)
            end = vec(turn,lng,lng*dz)
            twist = rnd.uniform(-.77,.77)
            side = vec(turn+pi*.5,breadth,breadth*twist)
            up = np.array((0.,0.,lng*rnd.uniform(.038,.21)))
            rgb = palette[max(0,min(7,brightness+rnd.choice([-2,-1,0,0,0,1,1,2])))]
            top=p+end-.6*up
            if coarse or needle:
                vertices=[p,p+.472*end+side+up,top,p+.48*end-side+up,p+.516*end]
                faces=[(0,4,1),(1,4,2),(0,3,4),(4,3,2)]
            else:
                vertices=[p,p+.30*end+side*.81+up,p+.649*end+side+up*.87,
                          top,p+.702*end-side*.858+up*.66,p+.332*end-side+up,
                          p+.312*end,p+.663*end-up*.18]
                faces=[(0,6,1),(6,7,2,1),(7,3,2),(0,5,6),(6,5,4,7),(7,4,3)]
            if thinning.random() < retain:
                g.geom(vertices,faces,'leaf:'+rgb)


def tree(g,key,seed,palette,width,coarse=False,paint=False,deciduous=False,needle=False,washed=True):
    rnd = Random(seed)
    g.group(key+' · 枝干 · 光顺')
    col = rnd.choice(BARK)
    trunk = .34 if key=='樟王' else (.211 if needle else .174)
    base = np.zeros(3)
    drift = vec(rnd.random()*tau,.083)
    foot = [base+drift*z*.36+vec(1.23,.038*sin(z),z) for z in (-.06,.16,.61,1.12,1.344,1.464,2.122,2.67,3.47)]
    radii = np.array([1.645,1.354,1.094,1.018,1.006,1.,.94,.916,.77])*trunk
    n = 11 if coarse else 22
    if paint:
        tube(g,foot[:5],radii[:5],n,'bark:#d2cfbe' if washed else col)
        tube(g,foot[4:],radii[4:],n,col)
        for j in range(n):
            a=tau*j/n
            p = foot[4]+vec(a,radii[4]*.997)
            h = rnd.uniform(.022,.124)
            g.face([p-vec(a+pi/2,.042),p+vec(a+pi/2,.042),p+vec(a,.001,h)],'bark:#cbc8b8' if washed else 'bark:#564537')
    else:
        tube(g,foot,radii,n,col)
    if not coarse:
        for i in range(9):
            a=PHI*i
            p = base+vec(a,trunk*.47,.54)
            tip = base+vec(a,rnd.uniform(2.54,4.166)*trunk,-.024)
            tube(g,[p,base+vec(a,trunk*1.121,.164),tip],[trunk*.51,trunk*.515,.033],8,
                 'bark:#bfbdb1' if paint and washed else col)
        # Shallow knots and healed pruning scars, growing from the trunk.
        for k in range(8):
            a=rnd.uniform(0,tau)
            z=rnd.uniform(1.57,2.979)
            c=foot[6]+[0,0,z-foot[6][2]]
            d=vec(a,trunk*1.232,.062)
            g.beam(c+d*.593,c+d,.039,'bark:#48392e',12)
            g.beam(c+d*.985,c+d*1.05,.028,'bark:#886e50',14)
    leaves = []
    h0=foot[-1]
    if needle:
        tube(g,[h0,h0+vec(1,.031,2.51),h0+vec(0,.121,5.272)],
             [.143,.101,.009],n,col)
    # Tiered primary scaffolds, forked outward then up. Air between crowns
    # comes from the real distribution of secondary limbs and their twigs.
    major = 9 if not needle else 26
    for i in range(major):
        a=PHI*i+rnd.uniform(-.247,.247)
        t = (i+.384)/major
        if needle:
            p=h0+vec(0,.14*t,t*5.191)
            end=p+vec(a,(1.-t*.79)*2.28*width,rnd.uniform(-.427,.173))
        else:
            p=(foot[6]*(1-t)+foot[8]*t) if i<major-1 else foot[8]
            end=h0+vec(a,width*(1.869-t*t*1.301),.239+t*3.855)
        branch=fork(g,rnd,p,end,.063 if needle else .103,.014 if needle else .053,
                    col,6 if coarse else 9,.19)
        branches=4 if needle else (4 if coarse else 6)
        for j in range(branches):
            b=a+(-1 if j%2 else 1)*rnd.uniform(.071,1.586)
            src = branch[1] if j<2 else end
            w = (1.-t*.64) if needle else 1.
            to = src+vec(b,width*w*rnd.uniform(.491,1.085),rnd.uniform(.15,.66) if needle else rnd.uniform(.248,1.414))
            if not needle:
                to[2] = min(to[2],8.314)
            fork(g,rnd,src,to,.017 if needle else .041,.008 if needle else .016,col,5 if coarse else 7,.113)
            for m in range(4 if needle else (5 if coarse else 7)):
                a0 = b+PHI*m
                p = (to+src)*.5 if m<2 else to
                tip = p+vec(a0,rnd.uniform(.238,.72)*w,rnd.uniform(-.313,.657))
                if needle:
                    tip[2] = min(tip[2],9.118)
                mid=p*.41+tip*.59+vec(a0+.95,.052,.022)
                tube(g,[p,mid,tip],[.011,.009,.0033],4 if coarse else 5,col)
                for k in range(3 if (coarse or needle) else 5):
                    angle=a0+k*PHI+.391
                    twig = tip if k>1 else mid
                    dest = twig+vec(angle,rnd.uniform(.151,.343),rnd.uniform(-.273,.322))
                    # Bark continues into each spray. Do not generate detached leafy cards.
                    g.beam(tuple(twig),tuple(dest),.0038,'bark:#4e482e',4)
                    tone = round(2.4+1.9*(dest[2]-4.)/4.+rnd.uniform(-1.61,.897))
                    leaves.append((twig,dest,angle,tone))
    treetop(g,key,rnd,palette,leaves,coarse,needle,deciduous)


def build(g,year):
    winter = year=='2017'
    tree(g,'樟王',433,JADE,1.243,paint=True,washed=not winter)
    tree(g,'行道甲',700,GREEN,1.02,paint=True)
    tree(g,'行道乙',507,JADE,.963,paint=True)
    tree(g,'公园甲',11,GREEN,1.09,coarse=True)
    tree(g,'公园乙',223,OCHRE if winter else JADE,.952,coarse=True)
    tree(g,'落叶',29,OCHRE if winter else GREEN,1.069,coarse=True,deciduous=winter)
    tree(g,'松柏',416,PINE,.899,coarse=True,needle=True)


def placements(year):
    return list(trees(year))

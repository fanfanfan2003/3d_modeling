"""Metalwork and staining on the cornice. Based on the E17 west photograph."""
from math import cos,sin,tau,pi
from random import Random
from clock_shared import ring_xz,disc,prism,span,BRASS,STEEL,INK,GROUT


def colour(base, amount):
    p=tuple(bytes.fromhex(base))
    return 'stone:#'+bytes(max(0,min(255,round(v*amount))) for v in p).hex()


def weather(g,side,year):
    """Continuous tint in the ashlar surface. No raised or floating stain decals."""
    # Visible black line under the projecting lip, and an irregular group of
    # runoff marks. Include the joints at the corners, fading away from the west.
    rnd=Random(884+side)
    half=7.188
    lo,hi=44.809,46.489
    streaks=[]
    for f in (-.971,-.813,-.611,-.476,-.124,.065,.148,.246,.33,.493,.695,.923):
        x=half*f
        if side!=1:x+=rnd.uniform(-.28,.28)
        h=rnd.uniform(.22,.72)
        if side==1 and f in (-.476,.148):h=1.57 if f<0 else 1.03
        w=rnd.uniform(.081,.236)
        streaks.append((x,w,h,rnd.uniform(.235,.386)))
        for j in range(3):
            streaks.append((x+rnd.uniform(-w*1.23,w*1.23),w*rnd.uniform(.12,.49),
                            h*rnd.uniform(.64,1.36),rnd.uniform(.21,.33)))
    # Landmark stain alignment is fitted only to the visible E17 elevation.
    gain=(.91 if side in (0,1) else .61)*(1. if year=='2017' else .79)
    n,m=245,14
    vertices,tones,faces=[],[],[]
    for j in range(m+1):
        for i in range(n+1):
            x=half*(2*i/n-1)
            down=(hi-lo)*((j/m)**1.43)
            if 0<j<m:down*=rnd.uniform(.957,1.043)
            z=hi-down
            mark=.137*max(0,1-down/.268)
            for t,w,h,alpha in streaks:
                if down>h or abs(t-x)>w*1.55:continue
                f=max(0,1-abs(t-x+.011*sin(j))/w)
                mark=max(mark,alpha*(1-down/h)**.56*f**.61)
            vertices.append((x,-half,z))
            tones.append(colour('9a9180',1-gain*mark*rnd.uniform(.811,1.128)))
            if i and j:
                k=j*(n+1)+i
                faces.append((k-1,k,k-n-1,k-n-2))
    g.geom(vertices,faces,'stone:#9a9180')
    g.c[-len(tones):]=tones
    for x in (-5.23,-3.55,-1.81,0,1.81,3.55,5.23):
        g.box(x,-half-.001,(hi+lo)/2,.013,.003,hi-lo,'stone:#857d6f')
    for z in (44.843,46.426):
        g.box(0,-half-.006,z,14.37,.019,.033,'stone:#827968')


def casement(g,side):
    """Stepped rim, fixing studs, layered hub. No invented lettering."""
    for r1,r2,y,d,material in [
        (2.289,2.317,-.144,.039,'bronze:#968e7c'),
        (2.318,2.338,-.123,.046,'stone:#bbb19c'),
        (1.601,1.623,-.163,.011,'stone:#a09b8e')]:
        ring_xz(g,0,y,0,r1,r2,d,material,112)
    for j in range(16):
        t=tau*j/16+pi/16
        u,v=2.303*cos(t),2.303*sin(t)
        disc(g,u,-.167,v,.009,.009,'steel:#87786d',8)
    for j in range(8):
        t=tau*j/8+pi/8
        disc(g,.155*cos(t),-.38,.155*sin(t),.014,.021,'steel:#937763',8)
    ring_xz(g,0,-.369,0,.117,.138,.018,'bronze:#7b5940',32)


def ornate_hands(g,side,year):
    """Spear and open counterweight. The visible west face in E17 has a dark
    longer pointer on the left, a shorter, reddish hand towards the right.
    Unseen or later poses are illustrative. They do not date the scene."""
    if side==1 and year=='2017':
        angles=(1.021,-1.092)
    elif side%2==0:
        angles=(.37,-1.38)
    else:
        angles=(1.165,-1.023)
    for i,(angle,length,width,y,c) in enumerate([
            (angles[0],1.53,.127,-.242,'metal:#733e37'),
            (angles[1],2.065,.078,-.307,INK)]):
        def pt(u,r):
            return (r*sin(angle)+u*cos(angle),r*cos(angle)-u*sin(angle))
        edge=[(.21,-.55),(.49,-.486),(.31,-.247),(.47,-.161),(.371,.148),
              (.37,.404),(.80,.507),(.73,.581),(.29,.698),(.332,length-.307),
              (.57,length-.242),(0,length)]
        poly=[pt(width*w,t) for w,t in edge]+[pt(-width*w,t) for w,t in edge[-2::-1]]
        prism(g,poly,y,.037,c)
        # The narrow rail wraps a hollow eye behind the hub.
        u,v=pt(0,-.61)
        ring_xz(g,u,y,v,.064,.104,.037,c,28)
        u,v=pt(0,.539)
        disc(g,u,y-.021,v,.039 if i==0 else .027,.014,BRASS,12)
        span(g,pt(0,.685),pt(0,length-.268),y-.02,.013,.007,'metal:#92705b')


def flood_mounts(g,x,y,z,k):
    for s in (-1,1):
        g.beam((x+s*.159*k,y,z+.136*k),(x+s*.191*k,y,z+.136*k),.029*k,STEEL,12)
        for t in (-1,1):
            g.cyl(x+s*.134*k,y+t*.10*k,z+.046*k,.014*k,.013*k,STEEL,8)
    g.box(x,y,z+.235*k,.23*k,.155*k,.006*k,'mirror:#9c9e94')
    for j in range(5):
        g.box(x+(.043*j-.086)*k,y-.116*k,z+.155*k,.016*k,.027*k,.116*k,GROUT)

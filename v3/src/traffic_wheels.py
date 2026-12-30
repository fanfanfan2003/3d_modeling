"""Road wheels for the Hongqiao study. The cab's rear wheel is stamped
steel with ventilation holes; the front has an exposed multi-spoke rim.
"""
from math import sin,cos,pi,tau
import numpy as np
from traffic_forms import (X,Y,Z,CHROME,AL,DISC,RUBBER,DARK,SHADOW,TRIM,lathe,ring,
                           sheet,line,bead,caps)

SIDE='rubber:#2e2b28'
GROOVE='rubber:#101010'
RUST='metal:#654632'
OLD='metal:#62594e'
BRIGHT='metal:#98958d'
AXLE=1.29445

def stamped(g,o,u,v,a,r):
    # One square-to-round patch per perforation. The rectangular patch edges
    # coincide in polar coordinates. Raised flanges catch the side light.
    n=18
    band=r*.681
    q=np.linspace(-1,1,5,endpoint=False)
    f=np.ones_like(q)
    rect=np.vstack([np.column_stack(p) for p in [(f,q),(-q,f),(-f,-q),(q,-f)]])
    phi=np.arctan2(rect[:,1],rect[:,0])
    for i in range(n):
        ang=tau*i/n
        d=cos(ang)*u+sin(ang)*v
        t=-sin(ang)*u+cos(ang)*v
        def surround(rad,depth):
            return o+band*d+rad*(np.cos(phi[:,None])*d+np.sin(phi[:,None])*t)+depth*a
        t0=(ang+rect[:,1]*pi/n)[:,None]
        rr=(band+.0255*rect[:,0])[:,None]
        outer=o+rr*(np.cos(t0)*u+np.sin(t0)*v)+.073*a
        lip=surround(.015,.076)
        edge=surround(.0128,.073)
        sheet(g,[outer,lip,edge],OLD,True)
        sheet(g,[edge,surround(.0125,.061)],SHADOW,True)
    lathe(g,o,a,u,[(.073,band-.0255),(.078,.089),(.081,.079),(.081,.049),
                   (.074,.047),(.071,.041)],OLD,48)
    lathe(g,o,a,u,[(.073,band+.0255),(.083,r*.887),(.077,r*.94)],OLD,52)

def spoke(g,o,d,t,a,r,cast,near):
    # A forged face that widens near the rim and sweeps away from the hub.
    profile=[(.037,.016,.077),(.052,.022,.082),(.097,.017,.079),
             (.155,.013,.077),(.185,.024,.084)]
    row=[]
    for k,(rho,width,depth) in enumerate(profile):
        rho*=r/.185
        if cast:width*=.567
        p=o+rho*d+(.011*(rho/r)**1.36)*t+depth*a
        edge=.003
        row.append([p+j*width*t+h*a for j,h in
                    [(-.8,-.032),(.8,-.032),(1,-.015),(1,-edge),
                     (.73,.001),(-.73,.001),(-1,-edge),(-1,-.015)]])
    if near:
        body=sheet(g,row,'metal:#807969',True)
        line(g,body[:,5],.0015,AL,5)
    else:
        sheet(g,[row[0],row[2],row[-1]],AL,True)

def wheel(g,front,side,cab=False,wagon=False,level=1,design=0):
    near=level>=2
    rear=cab and not front
    q=1 if front else -1
    radius=.321 if wagon else .279
    rad=.211 if wagon else .182
    o=np.array([AXLE*q,side*(.722 if not wagon else .736),radius])
    u=X
    v=-side*Z
    a=Y*side
    n=80 if near else (42 if level else 18)
    t=np.arange(n)*tau/n
    axes=np.cos(t[:,None])*u+np.sin(t[:,None])*v
    # Flatten by a few mm at the road contact patch.
    def point(r,h):
        p=o+r*axes+h*a
        p[:,2]=np.maximum(0.,p[:,2])
        return p
    profile=[(-.084,rad-.009),(-.095,rad+.026),(-.096,radius-.028),(-.084,radius-.002),
             (-.071,radius+.007)]
    if near:
        for x in (-.043,0.,.043):
            profile.extend([(x-.006,radius+.009),(x-.003,radius+.002),
                            (x+.003,radius+.002),(x+.006,radius+.009)])
    profile.extend([(.071,radius+.007),(.082,radius+.002),(.093,radius-.016),
                    (.098,radius-.038),(.097,rad+.034),(.094,rad+.016),
                    (.09,rad+.008),(.088,rad-.006)])
    if not level:profile=[profile[i] for i in (0,2,4,-8,-6,-4,-1)]
    sheet(g,[point(r,x) for x,r in profile],SIDE if rear else RUBBER,True)
    if near:
        for x in (-.043,0.,.043):
            sheet(g,[point(radius+.0024,x+d) for d in (-.002,.002)],GROOVE,True)
        # Directional sipes on each tread shoulder.
        for j in range(58):
            for k in (-1,1):
                samples=[]
                for off in (-.004,.004):
                    pts=[]
                    for b,dx,dr in [(.051,0,.009),(.069,.027,.008),(.083,.053,.002),(.092,.077,-.011)]:
                        ang=j*tau/58+off+k*dx
                        p=o+(radius+dr)*(cos(ang)*u+sin(ang)*v)+a*k*b
                        p[2]=max(.0004,p[2])
                        pts.append(p)
                    samples.append(pts)
                sheet(g,samples,GROOVE)
        for y,r in ((.096,rad+.023),(.098,radius-.037),(.094,radius-.022)):
            ring(g,o+y*a,u,v,r,.0011,SHADOW,n=60,sides=4)
        # Sparse moulded sidewall relief, kept very shallow.
        for j in range(41):
            b=.51+j*.125
            if j%11>=7:continue
            for k in range(2):
                t0=b+k*.023
                d=cos(t0)*u+sin(t0)*v
                g.beam(o+(rad+.048)*d+.097*a,o+(rad+.061+.004*(j%2))*d+.097*a,
                       .0014,TRIM,4)
    metal=OLD if rear else BRIGHT
    profile=[(-.08,rad-.005),(.079,rad-.005),(.083,rad+.008),(.091,rad+.007),
             (.094,rad+.004),(.092,rad-.004),(.083,rad-.009),(.052,rad-.012)]
    lathe(g,o,a,u,profile if level else profile[1::2],metal,n)
    lathe(g,o,a,u,[(-.072,rad-.002),(.028,rad-.002)],SHADOW,n,True)
    if level:
        lathe(g,o,a,u,[(.028,rad*.78),(.039,rad*.77)],DISC,36,True)
        lathe(g,o,a,u,[(.039,rad*.39),(.068,rad*.372)],SHADOW,26,True)
        if near:
            for rr in [rad*.52,rad*.625,rad*.731]:
                ring(g,o+.039*a,u,v,rr,.0013,DISC,n=42,sides=5)
    if rear and near:
        stamped(g,o,u,v,a,rad)
    else:
        num=8 if cab else (5,7,6,9)[design%4]
        for j in range(num):
            b=tau*j/num+.22
            d=cos(b)*u+sin(b)*v
            t=-sin(b)*u+cos(b)*v
            if level:
                if not cab and design%3==1:
                    for k in (-1,1):
                        spoke(g,o,d+.097*k*t,t,a,rad,True,near)
                else:spoke(g,o,d,t,a,rad,False,near)
            else:
                g.face([o+rho*d+w*t+.064*a for rho,w in
                      [(.025,-.022),(rad,-.016),(rad,.016),(.025,.022)]],AL)
    p=[(.067,.052),(.082,.052),(.085,.048),(.085,.031),(.092,.028),(.093,.022)]
    lathe(g,o,a,u,p if level else p[::2],RUST if rear else AL,22 if level else 10,True)
    if level:
        for j in range(5):
            h=tau*j/5+.27
            c=o+(cos(h)*u+sin(h)*v)*.039
            lathe(g,c,a,u,[(.08,.0105),(.086,.011)],DARK,10,True)
            lathe(g,c,a,u,[(.086,.007),(.092,.007)],OLD if rear else CHROME,6,True)
        ring(g,o+.093*a,u,v,.022,.0017,OLD if rear else CHROME,20,6)
        # Valve stem on the recessed rim.
        d=.6*u+.8*v
        g.beam(o+d*rad*.895+.073*a,o+d*rad*.877+.092*a,.004,RUBBER,7)

def wheels(g,cab,wagon,level,design):
    for front in (False,True):
        for side in (-1,1):
            wheel(g,front,side,cab,wagon,level,design)
    for s in (-1,1):
        g.beam((s*AXLE,-.735,.268),(s*AXLE,.735,.268),.046,SHADOW,10)

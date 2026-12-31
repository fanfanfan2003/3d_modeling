"""Guangji Spring pole lamp. Dimensions inferred from the near-frontal W view."""
from math import sin, cos, tau
from fudi_forms import lathe

SHELL='metal:#a38655'
EDGE='bronze:#927547'
LINER='ceramic:#dedbd0'
GASKET='rubber:#342f2c'


def housing(g):
    """Faceted turned sheet with ten actual apertures and a separate diffuser.

    Origin is the centre of the lower edge. The narrow cuts run 91 mm high.
    Keep the shade open below so the rim can be seen looking up from W.
    """
    r,inner=.156,.151
    n=10
    angle=tau/n
    a=.141
    lower,upper=.171,.262
    def point(u,z,radius):
        return radius*sin(u),-radius*cos(u),z
    def skin(u,v,b,t):
        g.face([point(u,b,r),point(v,b,r),point(v,t,r),point(u,t,r)],SHELL)
        g.face([point(u,b,inner),point(u,t,inner),point(v,t,inner),point(v,b,inner)],EDGE)
    def bridge(u,v,z,top):
        p=[point(u,z,r),point(v,z,r),point(v,z,inner),point(u,z,inner)]
        g.face(p if top else p[::-1],EDGE)
    for j in range(n):
        c=j*angle+.079
        bounds=[c-angle*.5,c-.226,c-a,c-.07,c,c+.07,c+a,c+.226,c+.5*angle]
        for i,(u,v) in enumerate(zip(bounds,bounds[1:])):
            skin(u,v,.007,lower)
            skin(u,v,upper,.537)
            if i in (0,1,6,7):
                skin(u,v,lower,upper)
            else:
                bridge(u,v,lower,True)
                bridge(u,v,upper,False)
            bridge(u,v,.007,False)
            bridge(u,v,.537,True)
        for sign in (-1,1):
            u=c+sign*a
            pts=[point(u,lower,r),point(u,upper,r),
                 point(u,upper,inner),point(u,lower,inner)]
            g.face(pts if sign==-1 else pts[::-1],EDGE)
        # Recessed folded trims, distinct from the interior diffuser.
        with g.at(0,0,a=c):
            for side in (-1,1):
                g.box(side*.023,-.1545,.2165,.0026,.004,.096,EDGE)
            for h in (lower-.001,upper+.001):
                g.box(0,-.1556,h,.048,.004,.002,EDGE)
    for h in (.007,.537):
        lathe(g,0,0,h,[(-.007,.147),(-.007,.154),(-.004,.157),(.004,.157),
                       (.007,.152),(.007,.148),(-.007,.147)],EDGE,72,False)
    g.cyl(0,0,.542,.149,.012,SHELL,72)
    g.cyl(0,0,.559,.041,.028,EDGE,24)
    g.cyl(0,0,.238,.14,.419,LINER,56)
    g.cyl(0,0,.024,.141,.011,GASKET,64)
    g.cyl(0,0,.017,.126,.006,'mirror:#aba08f',56)
    # A recessed, unlit emitter and its retaining circle.
    lathe(g,0,0,.008,[(0,.047),(.002,.065),(.009,.071),(.012,.052)],EDGE,40,False)
    g.cyl(0,0,.011,.047,.009,'ceramic:#b9b6a4',32)
    for i in range(6):
        u=i*tau/6
        g.cyl(.134*cos(u),.134*sin(u),.015,.004,.009,'steel:#a7a496',8)
    for i in range(4):
        with g.at(0,0,a=tau*i/4):
            g.box(0,-.155,.513,.012,.004,.044,EDGE)
            g.beam((0,-.155,.501),(0,-.16,.501),.0043,EDGE,8)

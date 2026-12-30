"""Street lights. Inverted flares and brushed steel wing fixtures, in metres."""
from math import cos,sin,pi,tau
from mall_layout import LEVEL,fixtures
from park_tools import lathe,loft,bevel

GREEN = 'metal:#203b38'
MINT = 'metal:#355146'
COVER = 'metal:#92918a'
CERAMIC = 'paint:#e2e1d5'
OAK = 'bronze:#9c804f'
BLACK = 'metal:#212621'


def base(g,head,y):
    lathe(g,0,0,[(.231,-.004),(.233,.043),(.226,.054),(.184,.081),(.168,.163),(.152,.19),
                  (.143,.473),(.141,.485),(.138,.517),(.116,.577),(.113,.654),
                  (.103,1.58),(.081,y-.419),(.106,y-.384),(.108,y-.314),(.092,y-.223),(.094,y-.09)],
          head,20)
    for z,r in ((.047,.229),(.19,.158),(.515,.152),(y-.39,.114)):
        lathe(g,0,0,[(r-.011,z-.018),(r,z-.011),(r,z+.011),(r-.011,z+.019)],OAK,18)
    g.box(0,-.145,.333,.132,.018,.239,'metal:#29483f')
    for i in range(6):
        a=i*tau/6
        g.cyl(.198*cos(a),.198*sin(a),.064,.018,.033,COVER,6)
    for i in (-1,1):
        g.cyl(.047*i,-.153,.405,.004,.004,COVER,8)


def flare(g,low=False):
    z=4.163 if low else 5.831
    base(g,BLACK if low else GREEN,z)
    lathe(g,0,0,[(.106,z-.31),(.152,z-.251),(.172,z-.136),(.277,z+.055),(.451,z+.348),
                    (.512,z+.429),(.522,z+.494)],'ceramic:#c7bd9c',28)
    for i in range(8):
        a=tau*i/8
        g.beam((.133*cos(a),.133*sin(a),z-.259),(.531*cos(a),.531*sin(a),z+.468),.015,BLACK,8)
    lathe(g,0,0,[(.518,z+.412),(.575,z+.452),(.587,z+.507),(.583,z+.539),(.34,z+.571),(.086,z+.594)],BLACK,32)
    g.cyl(0,0,z+.61,.056,.051,OAK,16,.025)


def wing(g):
    base(g,GREEN,6.797)
    # Pole-mounted dot grids. Individual glass lenses and dark fixing channels.
    for s in (-1,1):
        for side in (-1,1):
            y=side*.101
            g.box(s*.061,y,3.743,.061,.043,2.186,GREEN)
            for j in range(16):
                h=2.777+.129*j
                g.beam((s*.061,y,h),(s*.061,y+side*.031,h),.026,'ceramic:#e4dec7',10)
        with g.at(0,0,0,0 if s>0 else pi):
            # Curved upward shell and a slightly recessed diffuser.
            profiles=[]
            for j in range(17):
                t=j/16
                x=.081+1.625*t
                z=6.086+1.21*t+.104*sin(t*pi)
                rise=.056+.394*sin(t*pi)**.834
                d=.071+.102*sin(pi*t)
                profiles.append([(x,-d,z),(x,d,z),(x,d-.021,z+rise),(x,-d+.021,z+rise)])
            loft(g,profiles,CERAMIC)
            for j in range(16):
                l,r=profiles[j],profiles[j+1]
                for k in (0,1):
                    g.beam(l[k],r[k],.0154,'metal:#aca99b',8)
                def panel(pts,b):
                    x,y,z=pts[b]
                    return x,y+(1 if b==0 else -1)*.021,z-.011
                g.face([panel(l,0),panel(l,1),panel(r,1),panel(r,0)],'ceramic:#d6dadd')
                if j in (2,6,11,14):
                    x,_,z=l[0]
                    g.box(x,0,z-.014,.04,.164,.009,'metal:#b2b2a0')
            g.beam((.069,0,5.991),(.484,0,6.519),.055,MINT,12)
    g.cyl(0,0,6.672,.113,.083,COVER,16)


def banner(g):
    # The 2017 reference has a pair of narrow red strips per column.
    for s in (-1,1):
        x=.334*s
        for z in (2.742,3.998):
            g.cyl(0,0,z,.119,.086,BLACK,16)
            g.beam((0,0,z),(.617*s,0,z),.026,BLACK,8)
        for j in range(12):
            u,v=j/12,(j+1)/12
            def p(q,k):
                return x+k*.202,-.014+.021*sin(5.12*q)+.021*k*q*q,2.774+q*1.189
            g.face([p(u,-1),p(u,1),p(v,1),p(v,-1)],'fabric:#b41e23')
        for k in range(4):
            # Characters in the distant image are unresolved. Use a pattern only.
            z=3.729-.233*k
            g.box(x,-.063,z,.034,.01,.122,'paint:#f0c895')
            g.box(x,-.063,z,.131,.01,.032,'paint:#f0c895')
        for m in (-1,1):
            g.box(x,-.054,3.383+.538*m,.383,.013,.014,'paint:#dc995c')


def lights(g,year):
    g.group('M3 · 路灯 · 透光锥罩与双翼壳')
    for x,y,theta,kind in fixtures(year):
        with g.at(x,y,LEVEL,theta):
            if kind=='wing':
                wing(g)
            else:
                flare(g,year=='2017')

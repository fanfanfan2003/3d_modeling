"""Masonry, arched arcade, reflected glazing, roof equipment and podium at Hualian."""
from clock_shared import *

R=26.891
HALF=8.808
LEFT=-19.044
RIGHT=17.04
SPRING=31.288
GLINT=['metal:#364e54','metal:#3f5259','metal:#516165','metal:#425b64','metal:#405660']
BLUE=['metal:#17232f','metal:#1d2e39','metal:#172737','metal:#1b2c3a']
FAC=('stone:#a39e97','stone:#97928d','stone:#a39c95','stone:#a2998e')
BASELINE=.348

def curve(x):
    return R-sqrt(R*R-min(abs(x),HALF)**2)+max(0,abs(x)-HALF)*.229

def point(x):
    return (x,curve(x))

def ribbon(g,z,h,thick,c,off,lo=LEFT,hi=RIGHT):
    """Joined horizontal band. Explicit courses share the same corner stations."""
    count=ceil((hi-lo)/.76)
    knots=[(x,curve(x)-off) for x in [lo+i*(hi-lo)/count for i in range(count+1)]]
    pts=[(u,v+d,z+t) for u,v in knots for d,t in
         [(-thick/2,-h/2),(thick/2,-h/2),(thick/2,h/2),(-thick/2,h/2)]]
    faces=[(i+j,i+(j+1)%4,i+4+(j+1)%4,i+4+j)
           for i in range(0,count*4,4) for j in range(4)]
    faces.extend([(3,2,1,0),tuple(range(4*count,4*count+4))])
    g.geom(pts,faces,c)

def facade(g):
    g.group('C3 · 华联 · 弧形幕墙与檐口')
    # The logo sits in a four-character black vertical bay. Reflections are allowed
    # over the dark inner face. Glazing is divided at the actual curved joints.
    for i in range(-6,6):
        with frame(g,point(i*1.46),point((i+1)*1.46)) as w:
            band=i in (-1,0)
            for j in range(12):
                z=10.795+(j+.5)*1.352
                c=BLUE[(i+j*5)%4] if band or i>1 else GLINT[(i*7+j*13)%5]
                g.box(0,.079,z,w-.029,.115,1.327,c)
                if not band:
                    g.box(0,.005,z,w-.037,.021,1.327,TINT)
                else:
                    g.box(0,.005,z,w-.037,.018,1.323,'granite:#20292e')
                g.box(0,.031,z-.676,w,.061,.025,'metal:#182127')
            g.box(-w/2,.012,18.896,.036,.068,16.242,'metal:#182c34')
            g.box(0,.195,18.896,w+.044,.121,16.25,INK)
    for sign in (-1,1):
        p,q=(LEFT,-8.76) if sign<0 else (8.76,RIGHT)
        with frame(g,point(p),point(q)) as w:
            panels(g,0,.006,18.95,w,16.383,5,14,FAC,t=.057,gap=.016)
            for x in [-w/2+.54,w/2-.54]:
                g.box(x,-.031,18.965,1.114,.173,16.4,LIME)
                for h,t,u,col in [(26.411,.27,.178,CAP),(26.676,.231,.34,LITE),
                                  (26.86,.148,.45,CAP),(11.25,.195,.33,CAP),
                                  (11.483,.244,.24,LITE)]:
                    g.box(x,-u/2,h,1.382,u,t,col)
    for k,(z,h,d,col) in enumerate([
        (27.016,.164,.291,PATINA),(27.157,.118,.525,LITE),(27.342,.251,.612,CAP),
        (27.552,.17,.751,LITE),(27.696,.119,.963,PATINA),(27.881,.311,1.057,CAP),
        (28.108,.156,1.173,LITE),(28.298,.234,1.208,CAP),(28.458,.105,1.294,PATINA),
        (33.342,.169,.463,CAP),(33.464,.082,.542,LITE),(33.951,.91,.41,LIME),
        (34.512,.261,.542,CAP),(34.721,.162,.712,LITE),(34.874,.143,.785,PATINA),
        (35.032,.176,.83,CAP)]):
        ribbon(g,z,h,d,col,d*.26)
    for x in [-18.02,-15.1,-11.71,-8.11,-5.43,-2.8,0,2.8,5.43,8.11,11.71,15.1]:
        flood(g,x,curve(x)-.65,28.509,1)
        flood(g,x,curve(x)-.443,35.123,.9)
    g.group('C3 · 华联 · 竖排金字与支架')
    for i,(s,z,w,h) in enumerate([('華',24.228,1.71,2.601),('聯',20.748,1.843,1.945),
                                  ('商',17.412,1.683,2.281),('厦',13.718,1.871,2.517)]):
        for side in (-1,1):
            for ss in (-1,1):
                disc(g,.43*side,-.126,z+ss*.511,.046,.233,BLACKAL,8)
        # Cursive hand in E17 is represented with a mildly sheared CJK serif.
        lettering_layers(g,s,.056,-.196,z,w*.915,h*.887,
                         [(.034,.114,'bronze:#99713b'),(.007,.026,'metal:#ffd879')],shear=.071)

PATINA='stone:#8c8275'

def arch(g,w):
    z=SPRING
    h=33.338-z
    r=1.383
    # Three rectangular openings, each with a round-headed light cut into the lintel.
    top=[(-w/2,z)]
    top.extend((r*cos(pi-i*pi/32),z+r*sin(pi-i*pi/32)) for i in range(33))
    top.extend([(w/2,z),(w/2,z+h),(-w/2,z+h)])
    prism(g,top,.034,.168,FAC[0])
    curtain(g,0,.067,(z+28.52)/2,w-.027,z-28.52,4,3,GLINT,GASKET)
    disc(g,0,.123,z,r,.073,GLINT[0],48)
    for k in range(1,5):
        t=k*pi/5
        span(g,(0,z),(r*cos(t),z+r*sin(t)),.03,.06,.074,GASKET)
    ring_xz(g,0,-.052,z,r-.032,r+.017,.12,INK,32,0,pi)
    ring_xz(g,0,-.092,z,r+.017,r+.14,.192,CAP,32,0,pi)
    ring_xz(g,0,-.193,z,r+.128,r+.194,.081,LIME,32,0,pi)
    for s in (-1,1):
        x=(w/2+r)/2*s
        g.box(x,-.081,z,w/2-r,.143,.14,CAP)
    # A small white key with an inset, bevelled oculus.
    k=.613
    top=[(k,28.51)]+[(k*cos(j*pi/24),z-.04+k*sin(j*pi/24)) for j in range(25)]
    prism(g,top+[(-k,28.51)],-.121,.245,'stone:#cfccc1')
    ring_xz(g,0,-.241,z-.04,k-.044,k,.049,LITE,24,0,pi)
    for s in (-1,1):
        g.box(s*(k-.024),-.244,29.889,.043,.053,2.749,LITE)
    disc(g,0,-.263,z+.01,.221,.05,BRICK,22)
    disc(g,0,-.297,z+.01,.189,.039,'granite:#4e3931',22)
    ring_xz(g,0,-.312,z+.01,.156,.186,.025,PATINA,20)

BRICK='stone:#928775'

def medal(g,w):
    curtain(g,0,.046,30.217,w-.042,3.422,4,3,BLUE,GASKET)
    g.box(0,-.028,32.633,w+.024,.275,1.397,FAC[2])
    trim(g,0,-.176,32.641,w-.786,.524,.058,.042,PATINA)
    g.box(0,-.081,30.1,2.345,.182,2.339,LIME)
    trim(g,0,-.179,30.1,2.341,2.338,.066,.082,CAP)
    disc(g,0,-.203,30.105,.869,.092,'granite:#695f53',40)
    ring_xz(g,0,-.28,30.105,.721,.837,.135,PATINA,44)
    ring_xz(g,0,-.33,30.105,.698,.733,.077,CAP,36)
    for j in range(8):
        t=j*pi/4
        x,z=.553*sin(t),30.105+.553*cos(t)
        disc(g,x,-.294,z,.084,.116,'stone:#998872',8)
    # Abstract relief; the mark in the photograph cannot be read as a specific emblem.
    for s in (-1,1):
        span(g,(-.27,30.105+s*.243),(.27,30.105+s*.243),-.326,.08,.122,CAP)
        span(g,(s*.157,29.876),(s*.122,30.325),-.319,.081,.119,CAP)
    disc(g,0,-.344,30.103,.056,.117,CAP,10)

def upper_lights(g):
    g.group('C3 · 华联 · 三拱高窗与墙徽')
    bounds=[LEFT,-13.93,-HALF,-HALF/3,HALF/3,HALF,13.93,RIGHT]
    for i,(a,b) in enumerate(zip(bounds,bounds[1:])):
        with frame(g,point(a),point(b)) as w:
            if 1<i<5:arch(g,w-.915)
            else:medal(g,w-.915)
    for i,x in enumerate(bounds):
        a=atan2(curve(x+.02)-curve(x-.02),.04)
        with g.at(x,curve(x),0,a):
            g.box(0,-.003,30.952,1.137,.701,4.907,FAC[i%4])
            g.box(0,-.158,32.804,1.331,.662,1.016,CAP)
            g.box(0,-.188,32.804,1.294,.674,.928,LIME)
            g.box(0,-.541,32.741,.253,.076,.236,BRICK)
            g.box(0,-.584,32.741,.142,.062,.124,PATINA)
            for zz,ww,hh in [(28.592,1.28,.154),(28.715,1.207,.095),
                             (32.259,1.294,.109),(32.339,1.358,.078)]:
                g.box(0,-.215,zz,ww,.567,hh,CAP)
    for a,b in [(LEFT,-HALF),(HALF,RIGHT)]:
        with frame(g,point(a),point(b)) as w:
            g.box(0,.052,35.698,w,.526,1.256,FAC[0])
            for z,d,h,col in [(36.08,.656,.176,CAP),(36.189,.833,.083,PATINA),
                              (36.301,.907,.143,LITE),(36.442,.988,.135,CAP)]:
                g.box(0,-.212,z,w+.125,d,h,col)
            for i in range(3):flood(g,(i-1)*w*.328,-.429,35.109,.86)

def fanlight(g):
    g.group('C3 · 华联 · 中央山花与扇窗')
    w=8.807
    z=35.116
    r=2.465
    # Recessed arched sash, panes and six radial frame members.
    pts=[(-w,z),(-w,35.982),(0,39.304),(w,35.982),(w,z)]
    pts.extend((r*cos(pi*i/36),z+r*sin(pi*i/36)) for i in range(37))
    prism(g,pts,.338,.622,LIME)
    for j in range(8):
        t=j*pi/8;t1=(j+1)*pi/8
        g.face([(0,.33,z),(r*cos(t),.33,z+r*sin(t)),
                (r*cos(t1),.33,z+r*sin(t1))],GLINT[(j+3)%5])
        span(g,(0,z),(r*cos(t),z+r*sin(t)),.242,.073,.097,BLACKAL)
    ring_xz(g,0,.207,z,1.964,2.027,.078,GASKET,36,0,pi)
    ring_xz(g,0,.082,z,2.211,2.454,.33,PATINA,42,0,pi)
    ring_xz(g,0,-.049,z,2.438,2.646,.282,CAP,42,0,pi)
    ring_xz(g,0,-.176,z,2.61,2.733,.235,LITE,42,0,pi)
    g.box(0,.139,z+.194,4.526,.1,.115,INK)
    for sign in (-1,1):
        for i,(x1,z1) in enumerate([(7.41,35.902),(4.08,37.517),(1.91,38.389)]):
            t=(i+.38)*pi/7
            span(g,(sign*2.745*cos(t),z+2.745*sin(t)),(sign*x1,z1),.007,.039,.052,PATINA)
        for zz,d,t,col in [(35.817,.314,.1,PATINA),(35.991,.451,.269,CAP),
                           (36.173,.553,.11,LITE),(36.303,.656,.155,PATINA),
                           (36.427,.725,.116,LITE)]:
            span(g,(sign*8.867,zz),(0,zz+3.206),-.046,t,d,col)
        # Side return from the flat tympanum to the curved upper wall.
        g.box(sign*8.734,.742,35.71,.241,1.914,1.164,CAP)
    span(g,(0,z+2.745),(0,39.14),.007,.045,.052,PATINA)


A=(-3.932,44.998)
B=(25.577,31.789)
C=(32.453,2.906)
D=(18.302,4.455)
FRONT=[point(LEFT),point(-13.93),point(-8.76)]
FRONT += [point(i*1.46) for i in range(-5,7)]
FRONT += [point(13.93),point(RIGHT)]
LOWER=(-11.5,37.381)
PORCH=[(-10.261,39.717),(-17.043,28.596),(-20.543,12.926)]
PLAN=FRONT+[D,C,B,A,LOWER]
HIGH=FRONT+[D,C,B,A]+PORCH

def rounded_lift(g):
    g.group('C3 · 华联 · 筒形玻璃梯塔')
    with g.at(16.792,2.88):
        radius=1.949
        g.cyl(0,0,23.763,1.68,40.036,DGLASS,28)
        for i in range(14):
            t0=(i-5)*tau/24;t1=t0+tau/24
            p=(radius*sin(t0),-radius*cos(t0))
            q=(radius*sin(t1),-radius*cos(t1))
            with frame(g,p,q) as w:
                curtain(g,0,.01,25.887,w,28.839,1,21,
                        ['metal:#334751','metal:#3e555c','metal:#415861'],SILL)
                for k in range(3):
                    g.box(0,.016,41.128+1.293*k,w-.014,.103,1.261,AL)
                g.box(-w/2,.059,42.423,.028,.074,3.925,STEEL)
        g.cyl(0,0,42.404,1.86,3.991,'metal:#979a9b',24)
        for z,r,c in [(11.344,1.973,STEEL),(40.382,2.036,STEEL),
                      (44.423,1.995,AL),(44.511,2.055,STEEL)]:
            g.cyl(0,0,z,r,.121,c,36)
        g.cyl(0,0,44.597,1.89,.1,SILL,42)
        g.box(0,0,10.395,3.558,3.14,2.076,DARK)
        for s in (-1,1):
            g.box(s*.78,-1.491,5.015,.915,.154,7.103,INK)

def cooling(g):
    """Two rooftop flared cowls and the narrow antenna visible beyond the gable."""
    g.group('C3 · 华联 · 冷却塔与通讯杆')
    deck=45.604
    for idx,(u,v) in enumerate(((20.091,20.147),(19.57,12.55))):
        with g.at(u,v):
            for s in (-1,1):
                g.box(s*1.296,0,deck+.174,.328,3.444,.342,GREY)
            g.cyl(0,0,deck+.754,1.825,.811,SILL,28)
            g.cyl(0,0,deck+1.391,1.907,.55,INK,28)
            for j in range(48):
                g.box(1.878*cos(j*pi/24),1.878*sin(j*pi/24),deck+1.4,
                      .071,.061,.554,AL,j*pi/24)
            lathe(g,0,0,[(1.928,deck+1.665),(2.025,deck+1.741),(2.025,deck+2.921),
                         (1.526,deck+3.802),(1.598,deck+3.922),(1.608,deck+4.611)],AL,32)
            for zz,rad,c in [(1.747,2.089,STEEL),(2.821,2.083,SILL),(3.781,1.649,STEEL),
                             (4.322,1.656,STEEL),(4.616,1.713,SILL)]:
                g.cyl(0,0,deck+zz,rad,.099,c,32)
            g.cyl(0,0,deck+4.689,1.431,.027,GASKET,32)
            for j in range(11):
                g.box(0,0,deck+4.719,2.84,.033,.047,STEEL,j*pi/11)
            for j in range(12):
                x,y=cos(j*pi/6),sin(j*pi/6)
                g.beam((2.034*x,2.034*y,deck+1.843),(2.034*x,2.034*y,deck+2.812),.038,SILL,6)
                g.beam((2.034*x,2.034*y,deck+2.812),(1.573*x,1.573*y,deck+3.723),.029,SILL,6)
    g.cyl(17.118,4.367,47.699,.069,6.633,STEEL,12)
    for i in range(3):
        with g.at(17.118,4.367,0,i*tau/3):
            g.box(0,-.307,48.142,.317,.133,1.547,AL)
            for z in (47.665,48.681):
                g.beam((0,-.232,z),(0,-.065,z-.106),.034,STEEL,8)
    hvac(g,7.12,31.71,35.992,4)

def roof_terrace(g,year):
    g.group('C3 · 华联 · 九层屋顶花园 · 推定')
    rng=Random(987)
    with frame(g,A,point(LEFT),35.992) as w:
        for x in [i*w/30-w/2 for i in range(31)]:
            g.cyl(x,.316,.576,.037,1.163,STEEL,8)
        for z in (.162,.839,1.138):
            g.box(0,.316,z,w,.058,.072,STEEL)
        for i in range(8):
            x=(i-3.5)*5.71
            g.box(x,1.259,.315,3.127,1.22,.63,BRICK)
            g.box(x,1.259,.653,3.018,1.104,.063,'soil:#594d37')
            for j in range(7):
                g.ball(x+rng.uniform(-1.26,1.26),1.25+rng.uniform(-.28,.28),.89,
                       .493,.36,rng.uniform(.36,.771),
                       rng.choice(['leaf:#4e582a','leaf:#54612c','leaf:#465636']),7)
            if i%2==0:
                g.cyl(x+.86,1.371,1.58,.084,1.95,'bark:#75614a',8,.049)
                for j in range(6):
                    g.ball(x+.857+rng.uniform(-.63,.63),1.537+rng.uniform(-.6,.65),
                           rng.uniform(2.3,2.91),.833,.693,.827,'leaf:#3c4b27',7)
        if year=='2025':
            # A small seating terrace represents the reported shared garden use.
            for x in (-7.3,-3.8,-.3,3.2,6.7):
                g.cyl(x,5,.394,.097,.788,SILL)
                g.cyl(x,5,.813,.71,.062,WOOD,20)
                for s in (-1,1):
                    g.cyl(x,5+s*1.057,.247,.25,.486,BLACKAL)
                    g.cyl(x,5+s*1.057,.506,.284,.086,WOOD)
            for x in (-9.633,0,8.523):
                for y in (3.3,6.4):
                    g.box(x,y,1.377,.13,.13,2.755,SILL)
            for y in (3.3,6.4):
                g.box(-.54,y,2.835,18.749,.162,.163,SILL)
            for j in range(44):
                g.box(-9.63+.422*j,4.86,2.993,.131,3.647,.142,WOOD)

def walls(g):
    # Roof, intermediate floor and sales floor. Ground-floor rooms sit inside the shell.
    g.group('C3 · 华联 · 九层主体及背街面 · 推定')
    slab(g,PLAN,BASELINE,.482,GREY)
    slab(g,PLAN,4.145,.318,DARK)
    slab(g,HIGH,35.992,.42,'stone:#a09a90')
    slab(g,HIGH,10.75,.47,BASE)
    # Opaque inner wall only above the cornice, outside the accessible street level.
    slab(g,[(x,y+.57) for x,y in FRONT]+[D,C,B,A],35.57,24.79,'stone:#5e5d59')
    for idx,(p,q) in enumerate([(D,C),(C,B),(B,A)]):
        with frame(g,p,q) as w:
            n=round(w/3.81)
            for i in range(n):
                x=w*((i+.5)/n-.5)
                if idx!=0:
                    for j in range(7):
                        z=9.256+j*3.978
                        g.box(x,-.083,z,w/n,.23,3.977,STONE2)
                        curtain(g,x,-.224,z+.408,w/n-.521,2.141,2,1,BLUE)
                g.box(x,.162,3.793,w/n,.106,6.914,BASE)
                if idx!=0:
                    curtain(g,x,.052,2.052,w/n-.296,3.26,3,1,GLINT)
                    g.box(x,-.111,4.129,w/n,.421,.233,DARK)
                    g.box(x,-.146,5.212,w/n-.364,.136,1.677,BLACKAL)
                    for hh in [4.567,4.726,4.903,5.079,5.255,5.431,5.607,5.783]:
                        g.box(x,-.223,hh,w/n-.382,.092,.086,SILL)
            for zz,hh,dd,col in [(7.111,.384,.471,BASE),(34.726,.351,.633,CAP),
                                  (35.091,.442,.404,LITE),(35.432,.297,.573,FAC[0]),
                                  (35.707,.196,.773,CAP),(35.986,.411,.681,LITE)]:
                g.box(0,-.059,zz,w+.281,dd,hh,col)
STONE2='stone:#ada8a0'

def hualian(g,year):
    walls(g)
    second_gable(g)
    machinery_room(g)
    facade(g)
    upper_lights(g)
    fanlight(g)
    rounded_lift(g)
    cooling(g)
    roof_terrace(g,year)


def second_gable(g):
    """High side crest and the shaded arcade, both partly obscured by trees in E17."""
    g.group('C3 · 华联 · 侧山花与步行街橱窗')
    for p,q in ((A,LOWER),(LOWER,point(LEFT))):
        with frame(g,p,q) as w:
            n=round(w/4.29)
            step=w/n
            for i in range(n):
                x=(i-(n-1)/2)*step
                g.box(x,1.306,3.841,step,.472,6.912,BASE)
                curtain(g,x,.202,2.129,step-.312,3.541,3,2,
                        ['metal:#263636','metal:#303b3c','metal:#3b4d50'])
                curtain(g,x,.027,5.267,step-.375,2.043,2,1,BLUE)
                g.box(x,.08,3.997,step,.34,.28,BASE)
                g.box(x,.034,6.548,step,.283,.662,DARK)
                for xx in (-.118,.118):
                    g.box(x+xx,-.016,2.072,.034,.069,.625,STEEL)
                if i in (2,3):
                    g.box(x,-.113,5.169,step-.264,.246,1.722,BLACKAL)
                    g.box(x,-.249,5.169,step-.389,.057,1.591,'screen:#7c6883')
                    g.box(x,-.298,5.141,step-.669,.05,.092,'screen:#c9aeae')
                if i==4:
                    g.box(x,-.208,4.427,step-.206,.136,.761,AL)
                    g.text('华联商厦',x,-.286,4.417,2.937,.41,BLACKAL)
            for x in [k*step-w/2 for k in range(n+1)]:
                g.box(x,.141,3.858,.375,.717,7.115,BASE)
                g.box(x,-.124,.694,.433,.306,.671,DARK)
                g.beam((x,-.212,5.655),(x,-1.151,4.389),.045,STEEL)
            for z in (4.308,6.972):
                g.box(0,-.411,z,w+.083,1.552,.22,DARK)
                g.box(0,-1.096,z-.131,w-.211,.052,.026,'ceramic:#dfc38c')
    slab(g,HIGH,7.411,.323,DARK)
    contour=[A,*PORCH,point(LEFT)]
    for j,(p,q) in enumerate(zip(contour,contour[1:])):
        with frame(g,p,q) as w:
            n=max(2,round(w/4))
            for i in range(n):
                x=w*((i+.5)/n-.5)
                with g.at(x,.094):
                    panels(g,0,.118,19.291,w/n,17.076,2,13,FAC,t=.127)
                    curtain(g,0,.008,18.926,w/n-.242,15.992,3,10,BLUE,GASKET)
                    g.box(w/(2*n),-.043,19.076,.259,.377,16.758,CAP)
                    g.box(0,-.019,30.627,w/n,.664,5.481,LIME)
                    if w/n>2.8:
                        with g.at(0,-.347):medal(g,w/n-.574)
                    g.box(0,-.017,34.862,w/n,.739,2.853,FAC[(i+1)%4])
                    g.box(0,.109,8.821,w/n,.438,3.38,BASE)
                    g.box(0,-.17,7.87,.318,.156,.435,CAP)
                    g.box(0,-.261,7.861,.204,.043,.301,INK)
            for zz,hh,d,col in [(7.512,.276,.412,DARK),(10.628,.25,.603,DARK),
                                (27.184,.268,.621,CAP),(27.472,.35,.779,LIME),
                                (27.801,.295,.958,CAP),(28.103,.291,1.073,FAC[1]),
                                (33.374,.241,.722,CAP),(34.703,.268,.913,CAP),
                                (35.028,.389,1.053,LIME),(36.191,.287,1.112,CAP)]:
                g.box(0,-.064,zz,w+.31,d,hh,col)
            if j==2:
                pts=[(-7.33,36.15),(0,39.331),(7.33,36.15)]
                prism(g,pts,-.121,.613,FAC[0])
                for sign in (-1,1):
                    span(g,(0,39.413),(sign*7.25,36.318),-.422,.24,.533,CAP)
                    span(g,(0,39.151),(sign*7.07,36.081),-.425,.111,.357,LITE)
                for i in range(6):
                    t=i*pi/6;s=(i+1)*pi/6
                    g.face([(0,-.457,36.332),(1.441*cos(t),-.457,36.332+1.441*sin(t)),
                            (1.441*cos(s),-.457,36.332+1.441*sin(s))],GLINT[i%5])
                    span(g,(0,36.332),(1.441*cos(t),36.332+1.441*sin(t)),-.487,.068,.103,INK)
                ring_xz(g,0,-.536,36.332,1.427,1.561,.327,PATINA,28,0,pi)
                ring_xz(g,0,-.626,36.332,1.561,1.747,.277,LITE,28,0,pi)

def machinery_room(g):
    """The roof steps up behind the oblique parapet carrying the two cooling towers."""
    g.group('C3 · 华联 · 屋顶机房及百叶')
    x,y=21.282,15.862
    g.box(x,y,40.316,7.831,22.481,8.766,FAC[0])
    for i in range(4):
        angle=i*pi/2
        d=22.481 if i%2==0 else 7.831
        w=7.831 if i%2==0 else 22.481
        with g.at(x,y,0,angle):
            with g.at(0,-d/2):
                n=round(w/3.72)
                for j in range(n):
                    u=w*((j+.5)/n-.5)
                    g.box(u,-.024,39.427,w/n,.093,6.418,FAC[3])
                    g.box(u,-.115,40.276,w/n-.39,.178,4.963,INK)
                    for k in range(22):
                        g.box(u,-.224,38.087+k*.206,w/n-.509,.181,.119,BLACKAL)
                    g.box(u-w/(2*n),-.086,39.417,.352,.461,6.416,CAP)
                for z,h,t,col in [(43.109,.231,.882,CAP),(43.74,.952,.734,LIME),
                                   (44.403,.389,.893,CAP),(44.702,.227,1.08,LITE),
                                   (44.958,.231,1.13,PATINA)]:
                    g.box(0,-.043,z,w+t,t,h,col)
    g.box(x,y,44.914,8.132,22.74,.426,GREY)
    # Frames carry the two cowls above the parapet, outside the curved lift.
    for u in (18.64,21.326):
        g.box(u,16.27,45.318,.21,13.461,.382,STEEL)
    for v in (10.588,14.691,18.264,22.038):
        g.box(20.011,v,45.553,3.996,.243,.112,SILL)
    for u in (22.679,23.317):
        g.beam((u,9.952,45.719),(u,22.325,45.719),.148,STEEL,14)
        for v in (11.751,20.751):
            g.beam((u,v,45.719),(u,v,46.911),.155,SILL,14)
            g.beam((u,v,46.911),(21.916,v,46.911),.156,STEEL,14)

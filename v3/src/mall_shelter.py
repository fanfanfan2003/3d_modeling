"""Winged white shelter, two rows of flowering planter boxes and stone marker."""
from math import pi, tau, sin, cos
from random import Random
from mall_seating import tuft,wave
from mall_layout import xy,LEVEL,SHELTERS
from park_tools import loft,bevel,prism,lathe,trim

WHITE='paint:#dedcd3'
SILVER='metal:#9d9c94'
SHADOW='metal:#404341'
INNER='stone:#99948c'
GOLD='bronze:#e8bd67'
FOLIAGE=['leaf:#263f18','leaf:#425b26','leaf:#4d6720','leaf:#80924a','leaf:#657e2d']
BLOOM=['leaf:#bd3539','leaf:#c34338','leaf:#a92c39','leaf:#d84b47','leaf:#ffb235','leaf:#cf8941']


def blossom(g,p,rng,material):
    x,y,z=p
    tilt=rng.uniform(-.7,.7)
    angle=rng.uniform(0,tau)
    scale=rng.uniform(.031,.068)
    vertices=[p]
    faces=[]
    for j in range(5):
        a=angle+tau*j/5
        for k in (-1,1):
            az=a+k*.519
            vertices.append((x+scale*cos(az),y+scale*sin(az),z+scale*(.43+tilt*cos(az))))
        faces.append((0,1+j*2,2+j*2))
    g.geom(vertices,faces,material)
    radius=.0123
    g.face([(x+radius*cos(j*tau/5),y+radius*sin(j*tau/5),z+.006) for j in range(5)],'leaf:#efb540')


def flowers(g,rnd,l,d,z,detail=True):
    g.box(0,0,z-.029,l-.057,d-.057,.058,'soil:#47382a')
    # Flower stems with paired pointed leaves about a common vector.
    for _ in range(round(l*d*(53 if detail else 30))):
        x,y=[rnd.uniform(-b*.468,b*.468) for b in (l,d)]
        h=rnd.uniform(.19,.412)
        drift=rnd.uniform(-.082,.082)
        if detail:
            g.beam((x,y,z-.016),(x+drift,y,z+h),.0039,'leaf:#48532a',4)
        for j in range(11 if detail else 6):
            a=rnd.uniform(0,tau)
            b=rnd.uniform(.095,.741)
            r=rnd.uniform(.041,.141)
            c,s=r*cos(a),r*sin(a)
            u,v,w=x+b*drift,y,z+h*b
            dz=r*rnd.uniform(.051,.76)
            g.geom([(u,v,w),(u+.464*c+.29*s,v+.464*s-.29*c,w+dz+.016),
                    (u+c,v+s,w+dz*.6),(u+.48*c-.29*s,v+.48*s+.29*c,w+dz+.02),
                    (u+.52*c,v+.52*s,w+.61*dz)],
                    [(0,1,4),(4,1,2),(0,4,3),(3,4,2)],rnd.choice(FOLIAGE))
        if rnd.random()<.61:
            blossom(g,(x+drift,y,z+h),rnd,rnd.choice(BLOOM))


def trough(g,rnd,detail):
    w=2.445
    for sign in (-1,1):
        bevel(g,sign*.946,0,.125,.408,.774,.248,'granite:#c6bdb3',.019)
        g.box(sign*.946,0,.036,.417,.798,.071,'metal:#766e61')
        g.box(sign*1.167,0,.512,.089,.866,.565,WHITE)
        bevel(g,0,sign*.414,.51,w,.055,.546,WHITE,.011)
        g.box(0,sign*.45,.737,w-.08,.014,.015,'metal:#a8a28f')
        bevel(g,0,sign*.418,.791,w+.021,.107,.065,'stone:#e3ddd2',.011)
        for k in (-1,1):
            g.beam((k*1.123,sign*.444,.317),(k*1.123,sign*.452,.317),.0144,SILVER,8)
    g.box(0,0,.283,w,.876,.125,'stone:#b2a697')
    flowers(g,rnd,2.29,.714,.738,detail)


def roof(g):
    def height(x):
        return 4.478-.0195*x*x
    for j in range(33):
        x=-6.683+j*.405
        x1=x+.397
        z0,z1=height(x),height(x1)
        loft(g,[[(p,-2.689,q),(p,2.689,q),(p,2.689,q+.087),(p,-2.689,q+.087)]
                for p,q in ((x,z0),(x1,z1))], 'metal:#cac8bc' if j%5 else 'metal:#b6b3a9')
        for y in (-2.469,2.469):
            g.beam((x,y,z0-.018),(x1+.008,y,z1-.018),.041,WHITE,8)
        g.box(x+.401,0,z1-.022,.039,5.472,.081,WHITE)
        if j%3==0:
            for i in (-1,1):
                g.box(x+.194,i*1.524,z0-.043,.127,1.234,.076,SILVER)
                g.box(x+.194,i*1.524,z0-.086,.093,1.192,.017,'ceramic:#e2e3d9')
    for sign in (-1,1):
        y=sign*2.731
        section=[]
        for i in range(41):
            x=6.733*(-1+i/20)
            d=.457+.069*cos(x*.75)
            z=height(x)
            section.append([(x,y+u,z+v) for u,v in
                            [(-.118,-d+.039),(-.081,-d),(.081,-d),(.118,-d+.039),
                             (.118,.154),(.087,.188),(-.087,.188),(-.118,.154)]])
        loft(g,section,WHITE)
        for i in range(40):
            x0,y0,z0=section[i][2 if sign>0 else 1]
            x1,y1,z1=section[i+1][2 if sign>0 else 1]
            g.beam((x0,y0+sign*.031,z0+.032),(x1,y1+sign*.031,z1+.032),.018,SILVER,7)
        g.box(sign*6.688,0,height(6.688)-.128,.221,5.577,.574,WHITE)
        g.box(sign*6.686,0,height(6.688)+.199,.258,5.631,.038,SILVER)
    # One central square column at each end with forked cantilever braces.
    for s in (-1,1):
        x=5.803*s
        h=height(x)
        bevel(g,x,0,.12,.713,.702,.236,'granite:#a59b87',.014)
        bevel(g,x,0,h/2.,.436,.471,h,WHITE,.024)
        g.box(x,0,h-.26,.341,5.573,.33,WHITE)
        for sign in (-1,1):
            for f in (-1,1):
                g.cyl(x+.271*sign,.272*f,.253,.032,.043,'steel:#68645e',6)
            with g.at(x,0,0,pi/2):
                prism(g,[(.182*sign,2.542),(.231*sign,h-.116),(2.441*sign,h-.116),
                         (2.441*sign,h-.288),(.561*sign,3.314)],0,.315,WHITE)
        for k in (-1,1):
            g.beam((x+.256*s,k*.146,.073),(x+.256*s,k*.146,h-.241),.049,SILVER)
            for z in (.611,1.642,2.648):
                g.beam((x+.233*s,k*.146,z),(x+.257*s,k*.146,z),.063,SHADOW,10)


def pavilions(g,year):
    if year=='2017':
        return
    for i,d in enumerate(SHELTERS):
        x,y,a=xy(d)
        with g.at(x,y,LEVEL,a):
            rng=Random(4948+i)
            g.group('M3 · 雨棚 · 下弦边梁和钢柱')
            roof(g)
            g.group('M3 · 雨棚 · 开槽花箱与花卉')
            for side in (-1,1):
                for j in range(-2,3):
                    with g.at(j*2.572,side*3.517):
                        trough(g,rng,i==0)
            g.group('M3 · 雨棚 · 中心坐凳')
            for j in range(-1,2):
                with g.at(j*3.492,0):
                    wave(g,rng,3.12)
    g.group('M3 · 高巷口 · 街标和花境')
    x,y,a=xy(413.1)
    with g.at(x,y,LEVEL,a+pi/2):
        lathe(g,0,0,[(4.152,-.011),(4.164,.083),(4.111,.094),(4.111,.628),
                       (4.141,.652),(4.169,.684),(4.164,.71),(3.968,.71),(3.968,.667)],
              'granite:#d5cbbd',80)
        bevel(g,0,0,1.802,6.528,.638,2.019,'granite:#783729',.031)
        g.text('人民路步行街',0,-.327,1.948,5.907,.891,GOLD)
        g.box(3.173,0,2.279,.622,.781,3.162,'glass:#97c8b7')
        for j in range(8):
            x=-3+.875*j
            h=3.29+.54*sin(j*.72)
            g.box(x,.69,h*.5,.113,.128,h,'steel:#d3d8d3')
            g.box(x+.412,.69,h,.934,.143,.119,'steel:#bcc7bb')
        for j in range(8):
            with g.at(0,0,0,tau*j/8):
                with g.at(0,-3.266,.022):
                    flowers(g,Random(j+137),2.427,.684,.662,False)

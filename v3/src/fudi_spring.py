"""Guangji Spring. Geometry traced as proportions from IMG-2016-01, Q03, Q06.
ENOUGH FOR VISUAL STUDY ONLY. No surveyed elevations or shaft wall details."""
from math import sin, cos, atan2, pi, tau, hypot, exp, floor
from random import Random
from shapely.geometry import Polygon, box, Point
from shapely.affinity import rotate
from fudi_forms import lathe, bevel, prism, strip, polyline, span, rect, oval, lettering
from fudi_sculpture import figures
from fudi_backdrop import backdrop
from fudi_stone import carved_panel,weather

GOLD='metal:#aa8d5a'
STEEL='steel:#c6c1b5'
CEDAR='wood:#9d502a'
ROSE='spring_granite:#a18a7c'
PLINTH='spring_granite:#998171'
ASH='granite:#bebbb9'
RIM='stone:#c5c1bd'
IRON='metal:#393937'
DARK='stone:#5e5952'
TEAL='paint:#1e422e'
SHAFT='stone:#201e20'
TINT='glass:#859a9a'
H=.136


def octagon(apothem):
    return [(apothem*cos(a)/cos(pi/8),apothem*sin(a)/cos(pi/8))
            for a in [(j+.5)*pi/4 for j in range(8)]]


def perimeter(r):
    """Tie outer edge in W to observed corner positions, keeping the platform fixed.
    North and south displacements taper into the inner octagon. Adjacent corners
    move together so the grout lines continue at 45 degrees."""
    points=octagon(r)
    taper=max(0,min(1,(r-2.061)/(3.467-2.061)))
    upper=.165*taper
    lower=.357*taper
    def shift(i,dx,dy):
        x,y=points[i]
        points[i]=(x+dx,y+dy)
    shift(2,upper,0)
    shift(3,0,-upper)
    shift(4,0,lower)
    shift(5,lower,0)
    return points


def course(r,i):
    """Project the two endpoints into the frame whose +Y follows this face."""
    a=i*pi/4
    pts=perimeter(r)
    left,right=[(x*cos(a)+y*sin(a),y*cos(a)-x*sin(a))
                for x,y in (pts[(2+i)%8],pts[(1+i)%8])]
    assert abs(left[1]-right[1])<.0001 and left[0]<right[0]
    return left[0],right[0],left[1]


def put_floor(g,site,x0,x1,y0,y1,u,v,z,rnd,palette,offset=False):
    """Trim paving to the apron and leave real cut-outs at the four collars."""
    for i in range(int((x1-x0)/u)+2):
        for j in range(int((y1-y0)/v)+2):
            x=x0+i*u
            y=y0+j*v-(i%2)*.5*v*offset
            tile=box(x+.003,y+.003,x+u-.003,y+v-.003)
            if not site.intersects(tile):continue
            c=rnd.choice(palette)
            if site.contains(tile):
                g.box(x+.5*u,y+.5*v,z-.006,u-.006,v-.006,.012,c)
            else:g.paving(site.intersection(tile),z,c)


def apron(g):
    rnd=Random(661)
    g.group('F3 · 古泉 · 井台拼缝与折角石阶')
    outer=Polygon(perimeter(3.694))
    base=box(-9.569,-8.24,8.42,8.24)
    inner=Polygon(octagon(1.583))
    for i in range(4):
        x,y=.9*cos(pi/2*i),.9*sin(pi/2*i)
        inner=inner.difference(Point(x,y).buffer(.288,quad_segs=24))
    g.box(-.5745,0,.0043,17.989,16.48,.0146,'stone:#69635b')
    g.paving(base.difference(inner),.012,'stone:#69635b')
    put_floor(g,base.difference(outer),-9.569,8.42,-8.24,8.24,.452,.313,.019,rnd,
              ['stone:#a59a8c','stone:#a89c8d','stone:#a09487','stone:#ab9b91'])
    prism(g,perimeter(3.693),.012,.020,'stone:#615c58')
    # Running bond turns through 45° at mitred corners, following the inner octagon.
    palette=['brick:#a39b91','brick:#afa599','brick:#9f968e','brick:#908883',
             'brick:#95867a','brick:#ab9d93']
    for i in range(8):
        with g.at(0,0,a=i*pi/4):
            l0,r0,lo=course(2.061,i)
            l1,r1,hi=course(3.467,i)
            unit=(hi-lo)/6
            region=Polygon([(l0+.002,lo),(r0-.002,lo),(r1-.002,hi),(l1+.002,hi)])
            for j in range(6):
                y0=lo+j*unit+.0022
                y1=y0+unit-.0044
                for k in range(-5,5):
                    x=(k+.5+.5*(j%2))*.411
                    stone=box(x-.203,y0,x+.203,y1).intersection(region)
                    if stone.is_empty: continue
                    z=.026+rnd.uniform(-.0008,0)
                    if stone.area<.000001:continue
                    pts=list(stone.exterior.coords)[:-1]
                    if not stone.exterior.is_ccw:pts.reverse()
                    prism(g,pts,.0197,z,rnd.choice(palette))
    g.paving(inner,.129,'stone:#6b6865')
    central=Polygon([(-1.553,0),(0,-1.553),(1.553,0),(0,1.553)])
    tones=['granite:#a7a59f','granite:#a3a19b','granite:#a9a7a1']
    put_floor(g,inner.difference(central),-1.584,1.584,-1.584,1.584,.264,.264,H,rnd,tones)
    with g.at(0,0,a=pi/4):
        put_floor(g,rotate(inner.intersection(central),-45,origin=(0,0)),
                  -1.099,1.099,-1.099,1.099,.314,.314,H,rnd,tones)
    for i in range(8):
        with g.at(0,0,a=i*pi/4):
            u=1.59
            v=2.061
            half1=u*.414214-.002
            half2=v*.414214-.002
            prism(g,[(-half1,u),(half1,u),(half2,v),(-half2,v)],.022,H-.002,ASH)
            g.box(0,v+.001,.066,2*half2,.006,.066,'stone:#7b7368')
            g.box(0,u-.005,.105,2*half1,.012,.051,'stone:#564f4d')
            g.box(0,u+.005,H-.002,2*half1,.004,.002,'stone:#d7d3c7')
            for j in range(4):
                l0,r0,lo=course(3.474,i)
                l1,r1,hi=course(3.692,i)
                a0=l0+(r0-l0)*j/4
                b0=l0+(r0-l0)*(j+1)/4
                a1=l1+(r1-l1)*j/4
                b1=l1+(r1-l1)*(j+1)/4
                g.face([(a0+.001,lo,.021),(b0-.001,lo,.021),
                        (b1-.001,hi,.021),(a1+.001,hi,.021)],'stone:#81786e')
    weather(g)
    # Scattered dark spots on the outer granite apron, kept off the joints.
    rr=Random(566)
    for i in range(152):
        x,y=rr.uniform(-6.16,-3.87),rr.uniform(-4.23,4.23)
        if (abs((x+9.569)%.452-.226)>.187 or
                abs((y+8.24)%.313-.1565)>.118): continue
        u=rr.uniform(.004,.023)
        pts=[]
        for j in range(9):
            a=tau*j/9
            r=rr.uniform(.61,1.08)*u
            pts.append((x+r*cos(a),y+.79*r*sin(a),.01939))
        g.face(pts,rr.choice(('stone:#837b72','stone:#958b7f','stone:#887d72')))



def worn_collar(g,idx):
    """A shaped exterior, varied chipped rim and an open throat with dark interior.
    Q06 near right, near left, far left, far right correspond to west, north, east, south."""
    rnd=Random(197+idx)
    n=128
    r=(.215,.185,.239,.194)[idx]
    rad=(.386,.404,.397,.40)[idx]
    h=(.434,.422,.44,.411)[idx]
    wob=[rnd.uniform(-.003,.003) for _ in range(n)]
    cracks=[(rnd.random()*tau,rnd.uniform(.025,.08),rnd.uniform(.006,.025)) for _ in range(13)]
    if idx==1:cracks.extend([(5.17,.2,.055),(2.91,.082,.039)])
    if idx==0:cracks.extend([(3.44,.15,.026),(4.57,.055,.039)])
    def pits(t):
        return sum(b*exp(-(2*sin((t-a)/2)/w)**2) for a,w,b in cracks)
    def at(j,e):
        return (j+e)*tau/n
    levels=[
        (.001,rad+.013,1),(.031,rad+.017,1),(.082,rad+.012,1),
        (.126,rad+.008,1),(.2,rad,1),(.248,rad-.004,1),(.278,rad-.006,1),
        (.285,rad-(.015 if idx==3 else .008),1),(.294,rad-.007,1),
        (h-.064,rad-.009,1),(h-.037,rad-.014,.95),(h-.021,rad-.019,.90),
        (h-.008,rad-.032,.8),(h,rad-.059,.54),(h+.003,(rad+r)/2,.29),
        (h-.004,r+.035,.08),(h-.019,r+.009,0),(h-.037,r,0),
        (h-.061,r-.004,0),(.265,r-.007,0),(.2,r-.013,0),(.102,r-.019,0),
        (.036,r-.018,0),(-.09,r-.015,0)]
    rows=[]
    for k,(z,rr,angular) in enumerate(levels):
        ring=[]
        for j in range(n):
            t=at(j,0)
            chamfer=1/cos(t%(pi/4)-pi/8)-1
            m=pits(t)
            lip=max(0,1-abs(14-k)/6)
            irr=.0027*sin(4*t+idx)+.0031*sin(9*t+idx*2)+.0019*sin(22*t+z*11)+wob[j]
            scallop=.017*sin(3*t+idx)+.012*cos(5*t+idx*.52)
            radius=rr*(1+angular*chamfer)+irr+(1-angular)*scallop
            radius+=min(1,(k-13)/3)*m*lip+rnd.uniform(-.0015,.0015)
            height=z+(irr+.004*sin(2*t+idx))*lip*1.8-m*(.38+lip)*lip
            if k!=0:height+=rnd.uniform(-.0016,.0016)
            ring.append((radius*cos(t),radius*sin(t),height))
        rows.append(ring)
    for k,(a,b) in enumerate(zip(rows,rows[1:])):
        if k<2:c=['stone:#867e74','stone:#9d978d'][k]
        elif k<10:c=('stone:#b7b2ad','stone:#bcb9b3','stone:#aaa7a2','stone:#c4beb4')[idx]
        elif k<17:c=('stone:#d2cfc9','stone:#c9c6c3','stone:#d3d1ca','stone:#cbc7bd')[idx]
        else:c=['stone:#b9b5b0','stone:#a9a5a0','stone:#878076','stone:#544f4b',
                'stone:#32302c','stone:#201d19'][k-17]
        strip(g,[a,b],c)
    # Jagged, shallow mineral veins and hairline fractures only on the exposed face.
    def point(j,k):
        u=floor(j); f=j-u
        v=floor(k); q=k-v
        def mix(a,b,d):return tuple((1-d)*x+d*y for x,y in zip(a,b))
        def single(row):return mix(row[u%n],row[(u+1)%n],f)
        x,y,z=mix(single(rows[v]),single(rows[v+1]),q)
        up=max(0.,1.-abs(k-14.28)/3.774)
        f=1.+.003*(1-up)*(1 if k<=14.28 else -1)
        return (x*f,y*f,z+.0014*up)
    for _ in range(4):
        a=rnd.randrange(n)
        points=[point(a+j,rnd.uniform(3.03,3.48)+.127*sin(j)) for j in range(13)]
        polyline(g,points,.00145,'stone:#544d43',4)
    for j in ([54,82,20] if idx==0 else [9,33,77,101]):
        points=[point(j+sin(k*.52)*.8+rnd.random(),k) for k in range(2,12)]
        polyline(g,points,.00185,'stone:#675d51',5)
    # Localise damage seen on three of the outward faces in Q06.
    # angle is in 128 samples/revolution, k follows the profile above.
    # Linear interpolants lie just outside stone to keep the incisions legible.
    lines=(
        [(20,5.74,54,5.461),(41,5.69,48,.84),(38,8.19,43,13.93),
         (45,7.23,40,9.71),(53,7.54,59,2.49),(18,17.7,11,21.2)],
        [(32,3.13,62,4.193),(54,4.1,63,9.6),(42,12.47,45,16.1),
         (55,12.23,65,8.424),(84,11.1,93,18.33)],
        [(106,16.2,102,19.09),(92,16.03,98,18.667),(45,10.33,57,8.27)],
        [(95,18.421,104,18.97),(37,6.956,54,6.13),(37,8.49,57,8.241),
         (57,12.41,52,10.922)])
    for u,v,a,b in lines[idx]:
        count=max(8,round(hypot(a-u,b-v)*1.51))
        pts=[]
        for j in range(count+1):
            t=j/count
            ang=u+(a-u)*t+rnd.uniform(-.34,.34)
            k=v+(b-v)*t+.31*sin(t*8)+rnd.uniform(-.139,.139)
            pts.append(point(ang,k))
        polyline(g,pts,.00161,'stone:#574d42',5)
    # Broken, irregular mineral tracery over the lip, wet foot and neck.
    for k_damage in range(157):
        if k_damage<38:
            u=rnd.uniform(0,128)
            k=rnd.uniform(1.02,1.99)
            inks=('soil:#715e4b','soil:#726454','soil:#8b8170')
        elif k_damage<76:
            u=rnd.uniform(0,128)
            k=rnd.uniform(12.408,16.151)
            inks=('stone:#b9b3ac','stone:#9b9386','stone:#a59e97','stone:#e2dbd7')
        else:
            u=rnd.uniform(0,128)
            k=rnd.uniform(3.082,10.054)
            inks=('stone:#a8a09a','stone:#afa8a0','stone:#cbc4b9','stone:#999690')
            if idx in (2,3) and k_damage>=116:
                u=rnd.uniform(36.02,53.9)
                k=rnd.uniform(1.93,3.35) if idx==3 else rnd.uniform(6.13,12.129)
                inks=('soil:#655745','soil:#7b6a51','soil:#8f8071')
        w=rnd.uniform(.053,.607)
        h=rnd.uniform(.072,.31)
        c=rnd.choice(inks)
        a,b,d,e=point(u-w,k),point(u,k-h),point(u+w*.782,k+.012),point(u+.049,k+h)
        g.face([a,b,d,e],c)
    for a in [17.,55.,95.,118.]:
        pol=[point(a+rnd.uniform(-.36,.36)+.19*j,16.77+j*.323) for j in range(11)]
        polyline(g,pol,.0021,'stone:#6a6157',4)
    # The shared site plane ends the visible shaft. This is a shaded proxy, not water level.
    g.cyl(0,0,-.085,r+.053,.011,'water:#111513',56)
    for j in range(2):
        lathe(g,0,0,-.078,[(.0,.058+j*.037),(.001,.059+j*.037)],'water:#272c2c',40,False)
    if idx==0:
        with g.at(0,0,0,-pi/2-pi/8):
            g.text('关勇义泉',0,-rad-.012,.176,.261,.054,'stone:#686057')


def marker(g):
    """West protection marker. Back lettering is left as line rhythm, not invented text."""
    g.group('F3 · 古泉 · 省级文保碑与石刻')
    with g.at(-2.59,.09,0,-pi/2):
        for z,w,d,h,r in [(.072,1.618,.942,.092,.006),(.126,1.487,.59,.016,.003),
                  (.139,1.451,.517,.010,.003),
                  (.34925,1.425,.48,.4105,.003),(.569,1.488,.535,.029,.007),
                  (.605,1.555,.619,.05,.014),(.666,1.599,.654,.076,.006),
                  ]:
            bevel(g,0,0,z,w,d,h,r,PLINTH)
        carved_panel(g,ROSE)
        rnd=Random(61)
        for j in range(9):
            for k in range(25 if j<8 else 12):
                u=.602-k*.049
                for t in (0,1):
                    g.box(u+rnd.uniform(-.004,.004),.1437,.844+.088*j+t*.014,
                          rnd.uniform(.011,.031),.001,.007,TEAL)
    with g.at(5.86,0,.298,pi/2):
        # Visible from the east; a distinct glazed plaque and relief base.
        bevel(g,0,0,.094,2.109,.743,.147,.018,ASH)
        bevel(g,0,0,.277,1.96,.601,.277,.014,ASH)
        bevel(g,0,0,.484,1.796,.569,.15,.011,ASH)
        bevel(g,0,0,.834,1.78,.462,.569,.009,RIM)
        bevel(g,0,0,1.151,1.902,.516,.089,.007,ASH)
        # Dark insert sits behind the greenish glass cover and has a faint line texture.
        g.box(0,.02,1.528,1.498,.149,.641,'granite:#565853')
        for row in range(7):
            for j in range(25):
                if (row*23+j*17)%19<3:continue
                u=(j-12)*.052
                v=1.302+row*.079
                g.box(u,.0954,v,.021,.002,.006,'stone:#63655e')
                g.box(u+.007,.0953,v-.011,.008,.002,.026,'stone:#4a4c48')
        for s in (-1,1):
            g.box(0,.185*s,1.583,2.286,.013,.782,TINT)
            g.box(1.144*s,0,1.583,.016,.37,.782,TINT)
            g.box(1.144*s,.191,1.583,.014,.016,.782,'metal:#7d998b')
            g.box(1.129*s,.192,1.584,.015,.018,.771,'metal:#909f99')
            g.box(0,.181*s,1.971,2.297,.017,.03,'metal:#9db7af')
        g.box(0,0,1.973,2.301,.37,.012,TINT)
        for j in (-1,0,1):
            g.beam((j*.586,-.296,.296),(j*.586,-.327,.296),.101,'bronze:#735d41',28)
            g.beam((j*.586,-.329,.296),(j*.586,-.332,.296),.082,'granite:#b5aea3',28)
        g.beam((0,-.224,.846),(0,-.257,.846),.241,'stone:#989281',36)
        g.beam((0,-.248,.846),(0,-.262,.846),.197,'stone:#bcb4aa',36)
        for sign in (-1,1):
            for j in range(4):
                pts=[]
                for k in range(26):
                    a=k/25*tau*1.29
                    r=.116*(1-k/34)
                    pts.append((sign*(.337+.126*j+r*cos(a)),-.244,.733+j%2*.21+r*sin(a)))
                polyline(g,pts,.012,'stone:#aba392',7)


def lamp(g):
    g.group('F3 · 古泉 · 单臂灯与透光筒 · 光顺')
    with g.at(-1.75,1.575):
        g.cyl(0,0,2.168,.049,4.30,GOLD,48)
        g.cyl(-.011,.083,.517,.044,1.,GOLD,32)
        g.beam((-.27,.193,4.008),(.622,-.658,4.047),.047,GOLD,32)
        g.cyl(.514,-.566,3.843,.019,.382,GOLD,24)
        from lantern_housing import housing
        g.group('F3 · 古泉 · 灯罩钣金与磨损')
        with g.at(.514,-.566,3.11):
            housing(g)
        # Base ferrule and cover to the second offset service tube.
        for x,y,r,z in [(0,0,.059,.102),(-.011,.083,.049,.043)]:
            g.cyl(x,y,z,r,.018,'bronze:#876b47',32)
        g.cyl(-.011,.083,1.017,.045,.009,'metal:#b29968',24)


def offset(path,d):
    angles=[atan2(q[1]-p[1],q[0]-p[0])+pi/2 for p,q in zip(path,path[1:])]
    result=[]
    for (x,y),a,b in zip(path,[angles[0]]+angles,angles+[angles[-1]]):
        u=(a+b)*.5
        length=d/cos(.5*(a-b))
        result.append((x+length*cos(u),y+length*sin(u)))
    return result


def between(a,b,t):
    return tuple(u+(v-u)*t for u,v in zip(a,b))


RIDGE=((-0.215,5.221,4.294),(2.436,5.085,4.304),(6.025,2.208,4.546),
       (6.025,-2.265,4.546),(2.436,-5.136,4.409),(-.314,-5.156,4.434))


def squared_member(g,a,b,w,h,c):
    """Timber between non-level ridge stations with a plumb rectangular section."""
    dx=b[0]-a[0]
    dy=b[1]-a[1]
    d=hypot(dx,dy)
    u=-dy/d*w*.5
    v=dx/d*w*.5
    strip(g,[[(x+i*u,y+i*v,z+j*h*.5) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))]
             for x,y,z in (a,b)],c,caps=True)


def lightline(g,a,b,step=.89):
    """Segmented linear luminaire, pairs of retaining bands and tail at the corner."""
    n=max(1,round(hypot(*[v-u for u,v in zip(a,b)])/step))
    for j in range(n):
        p,q=between(a,b,(j+.009)/n),between(a,b,(j+.991)/n)
        g.beam((p[0]+.009,p[1],p[2]-.014),(q[0]+.009,q[1],q[2]-.014),.022,
               'metal:#788690',8)
        g.beam((p[0]-.019,p[1],p[2]+.003),(q[0]-.019,q[1],q[2]+.003),.018,
               'screen:#b7b0ab',10)
        for v,t in ((p,.045),(q,.955)):
            g.beam(v,between(p,q,t),.033,'steel:#d4cfc7',10)
        for t in (.122,.867):
            g.beam(between(p,q,t),between(p,q,t+.011),.035,'metal:#a59d8e',8)
    end=between(a,b,.059/n)
    mid=between(a,end,.5)
    polyline(g,[a,(mid[0]-.016,mid[1],mid[2]-.092),
                (end[0]-.019,end[1],end[2]-.063),end],.004,'plastic:#dbcdbc',5)


def gable(g,base,ends):
    """The visible sawn timber on the two western end frames."""
    x,y,z=base
    g.box(x+.063,y,3.067,.223,2.593,.165,'wood:#6f381d')
    g.box(x+.103,y,3.628,.183,.154,.939,'wood_z:#7e401f')
    lightline(g,(x-.107,y,z+.047),(x-.107,y,z-.303),.349)
    polyline(g,[(x-.136,y,z+.027),(x-.166,y-.041,z+.026),
                (x-.17,y-.058,z-.014),(x-.14,y,z-.023),
                (x-.097,y,z-.091)],.006,'plastic:#efece6',6)
    for end in ends:
        a=(x+.129,y,z-.21)
        b=(x+.129,end[1],3.122)
        c=(x+.129,y,3.101)
        g.face([a,b,c],'wood:#6f331b')
        for j in range(7):
            g.beam(between(a,c,(j+.4)/7),between(b,c,(j+.4)/7),.026,'wood:#844524',6)
        # White electrical trunking follows the rake and finishes in a short loop.
        u=(x-.062,y,z-.184)
        v=(x-.062,end[1],3.188)
        lightline(g,u,v,.61)
        for t in (.072,.342,.616,.922):
            p=between(u,v,t)
            g.beam(p,(p[0]+.093,p[1],p[2]),.011,STEEL,7)


def cover(g,p,rnd):
    # Fit the six ridge turns visible from the west, retaining level eaves.
    ridge=RIDGE
    for i,(a,b) in enumerate(zip(ridge,ridge[1:])):
        length=hypot(a[0]-b[0],a[1]-b[1])
        def shift(v,dz,xx=0):return (v[0]+xx,v[1],v[2]+dz)
        g.beam(a,b,.076,'wood:#a6623e',24)
        squared_member(g,shift(a,-.238),shift(b,-.238),.189,.326,'wood:#a65c34')
        squared_member(g,shift(a,-.126),shift(b,-.126),.268,.065,'wood:#b87343')
        lightline(g,shift(a,.084,-.044),shift(b,.084,-.044))
        for t in (.089,.504,.917):
            x,y=between(p[i],p[i+1],t)
            ztop=between(a,b,t)[2]-.247
            g.box(x,y,(ztop+3.188)/2,.135,.146,ztop-3.188,CEDAR)
            g.box(x,y,3.151,.155,1.986,.17,CEDAR,atan2(b[1]-a[1],b[0]-a[0]))
        for s in (-1,1):
            edge=offset(p,s*1.272)
            u,v=edge[i],edge[i+1]
            span(g,u,v,3.147,.111,.132,'wood:#8e4e2a')
            q=offset(p,s*1.35)
            edgeout=offset(p,s*1.396)
            lightline(g,(*edgeout[i],3.183),(*edgeout[i+1],3.183))
            p0=shift(a,-.126)
            q0=(*q[i],3.174)
            g.beam(p0,q0,.082,'wood:#a7633d',16)
            lightline(g,shift(p0,.081,-.029),shift(q0,.043,-.031))
            if i==4:
                v0=shift(b,-.126)
                v1=(*q[i+1],3.174)
                g.beam(v0,v1,.083,'wood:#98603f',16)
                lightline(g,shift(v0,.081,-.029),shift(v1,.043,-.031))
            if i==2 and s==-1:
                # Three shorter timbers disappear behind the diagonal hips in W.
                # End against the side of the hip, never across the other roof.
                for side,px,tx in [(1,1438,1391),(1,1477,1438),(-1,2118,2128)]:
                    corner=2 if side==1 else 3
                    x,y,z=shift(ridge[corner],-.282)
                    top=(x,(1784-px)*(7.45+x)*36/(24*3568),z)
                    ex,ey=q[corner]
                    foot=(ex,(1784-tx)*(7.45+ex)*36/(24*3568),3.215)
                    gap0=side*(y-top[1])
                    gap1=side*(ey-foot[1])
                    k=(gap0-.094)/(gap0-gap1)
                    assert .06<k<.95
                    g.beam(top,between(top,foot,k),.059,'wood:#d4976a',24)
                # Loose service loops under the front strip. Only the fittings
                # are visible. The route of concealed wiring is unknown.
                for y in (.95,-.286):
                    cx=4.613
                    polyline(g,[(cx+.049,y,3.201),(cx,y+.013,3.185),
                                (cx-.015,y+.025,3.149),(cx-.008,y-.017,3.133),
                                (cx+.009,y-.069,3.135),(cx+.02,y-.025,3.19)],
                             .004,'plastic:#dcd6cd',6)
            count=13 if i==2 else round(length/.249)
            for j in range(count):
                t=(j+.5)/count
                start=shift(between(a,b,t),-.282)
                end=(*between(q[i],q[i+1],t),3.215)
                # W 2016. The 13 exposed ends and their points at the head
                # beam differ by only ~40 px at the left end. Project the
                # two rows separately instead of fanning out at the ridge.
                if i==2 and s==-1:
                    heads=(1518,1562,1611,1656,1704,1748,1797,1843,1888,1936,1981,2027,2073)
                    tips=(1481,1531,1581,1632,1683,1736,1788,1839,1890,1939,1987,2031,2077)
                    def sight(p,px):
                        return (p[0],(1784-px)*(7.45+p[0])*36/(24*3568),p[2])
                    start=sight(start,heads[j])
                    end=sight(end,tips[j])
                tone=rnd.choice(['wood:#efb88d','wood:#e09b68','wood:#e9ae80'])
                g.beam(start,end,.059,tone,24)
                g.beam(between(start,end,.992),end,.0594,'wood:#854521',24)
                if s==-1:
                    # End-grain plug, narrow ferrule and exposed fixing under
                    # each rafter. Keep the exposed face circular.
                    v=between(start,end,.963)
                    g.beam(between(start,end,.961),v,.0602,'bronze:#b99164',20)
                    g.cyl(v[0],v[1],v[2]-.051,.011,.028,'steel:#a89f95',9)
                    if j%3==1:
                        g.beam(between(start,end,1.00001),between(start,end,1.0006),
                               .007,'steel:#946d4d',8)
                if j%4==0:
                    x,y=between(u,v,t)
                    g.cyl(x,y,3.205,.027,.107,'steel:#aa9d87',8)
        if i==2:
            # Open eastern sight line between the returned ends of the wall in W.
            for x,y in offset(p,1.188)[2:4]:
                lathe(g,x,y,.323,[(0,.083),(.058,.143),(.106,.141),(.151,.113),
                                   (.181,.087)],'stone:#9b8c7f',16)
            continue
        wall=offset(p,1.188)
        u,v=wall[i],wall[i+1]
        span(g,u,v,.561,.197,.48,'stone:#605857')
        span(g,u,v,.825,.236,.054,'granite:#514e4b')
        for k in range(6):
            step=1/max(4,round(hypot(u[0]-v[0],u[1]-v[1])/.282))
            start=-.5*step if k%2 else 0.
            while start<1:
                x=between(u,v,max(0,start+.007*step))
                y=between(u,v,min(start+.993*step,1))
                if (x[0]-y[0])**2+(x[1]-y[1])**2>1e-4:
                    span(g,x,y,.36+k*.078,.205,.072,
                         rnd.choice(['brick:#756e68','brick:#625c56','brick:#6b6259'] if i<2 else
                         ['brick:#4f4947','brick:#403739','brick:#564e49']))
                start+=step
    for j in (0,5):
        gable(g,ridge[j],[offset(p,t)[j] for t in (-1.35,1.35)])


def arcade(g):
    """Mitered double colonnade. Exposed circular rafters, lamps clipped to eaves."""
    g.group('F3 · 古泉 · 折廊与照明')
    p=[(-.42,4.92),(2.51,4.92),(6.025,2.285),(6.025,-2.285),(2.51,-4.92),(-.42,-4.92)]
    rnd=Random(886)
    for t,z in [(-1.56,.169),(-1.155,.321)]:
        u,v=offset(p,t),offset(p,1.323)
        for i in range(5):
            a,b,c,d=u[i],u[i+1],v[i+1],v[i]
            prism(g,[a,b,c,d],z-.154,z-.042,'granite:#777374')
            count=round(hypot(p[i][0]-p[i+1][0],p[i][1]-p[i+1][1])/.611)
            for j in range(count):
                a1=between(a,b,(j+.004)/count);b1=between(a,b,(j+.996)/count)
                d1=between(d,c,(j+.004)/count);c1=between(d,c,(j+.996)/count)
                rows=1 if z<.3 else 5
                for k in range(rows):
                    low=(k+.004)/rows
                    high=(k+.996)/rows
                    prism(g,[between(a1,d1,low),between(b1,c1,low),between(b1,c1,high),
                            between(a1,d1,high)],z-.043,z,rnd.choice([ASH,'granite:#afaaa2','granite:#c0bdb3']))
            span(g,a,b,z-.014,.015,.028,'granite:#d1cbc1')
    for j,v in enumerate((offset(p,-.927),offset(p,.927))):
        if not j:
            # W: second inner supports at about (735,1458) and (2826,1464).
            # Bring the beam elbows, cap blocks and stone bases together.
            # The first, measured pair of posts and all roof stations stay fixed.
            v[1]=(1.71,4.04)
            v[4]=(1.73,-4.025)
        for i in range(5):
            span(g,v[i],v[i+1],3.099,.192,.225,CEDAR)
            span(g,v[i],v[i+1],2.991,.197,.02,'wood:#733e27')
        for i,(x,y) in enumerate(v):
            x+=(.386 if i in (0,5) else 0)
            if i in (0,5):y+=.069
            g.group('F3 · 古泉 · 廊柱与鼓础 · 光顺')
            lathe(g,x,y,.321,[(0,.143),(.018,.177),(.069,.21),(.101,.222),(.146,.225),
                      (.181,.209),(.201,.182),(.212,.171),(.22,.179)],
                  'spring_granite:#84705c' if y>0 else 'spring_granite:#917b6f',32)
            lathe(g,x,y,0,[(.541,.138),(.547,.14),(3.007,.14),(3.014,.137)],
                  'metal:#ba9a63' if y>0 else 'metal:#af925b',56)
            for z in (.546,2.994):g.cyl(x,y,z,.144,.019,GOLD,32)
            g.group('F3 · 古泉 · 折廊与照明')
            bevel(g,x,y,3.122,.297,.297,.238,.01,CEDAR)
    cover(g,p,rnd)
    lamp(g)


def make(g,old):
    apron(g)
    g.group('F3 · 古泉 · 四眼石栏与井内水面示意 · 光顺')
    for i,(x,y) in enumerate(((-.9,0),(0,.9),(.9,0),(0,-.9))):
        with g.at(x,y,H):
            worn_collar(g,i)
    marker(g)
    arcade(g)
    g.group('F3 · 古泉 · 汲水群像形态推演')
    figures(g,H)
    backdrop(g,old)

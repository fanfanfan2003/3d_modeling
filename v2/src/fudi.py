"""澄江福地 and the north frontage of 人民路. World XY referenced to P05, metres.
Evidence and limits: v2/research/fudi.md. Internal keys are NOT house numbers.
"""
from math import sin, cos, hypot, atan2, pi, tau
from random import Random
from shapely.geometry import Polygon, box, LineString, Point
from shapely.affinity import rotate, translate
from shapely.ops import unary_union
from pathlib import Path
import json
import os
import trees, life, shops

# One deterministic era per build process. Keep survey geometry shared.
OLD = os.environ.get('JIANGYIN_YEAR', '2025') == '2017'


# Approximate roof envelopes regularised from the Shi / Overture footprints.
# centre X,Y, width,depth, radians, storeys, material family
COURTS = [
    (191, 4, 23, 9, .052, 2, 'timber'),
    (230, 5, 33, 35, .30, 2, 'amber'),
    (280,-33, 88, 16,-.254, 3, 'brick'),
    (283,-3, 41, 23,-.270, 3, 'white'),
    (237, 59, 31, 14,-1.39, 2, 'brick'),
    (261, 55, 35, 19,-1.34, 3, 'white'),
    (269, 26, 24, 12, .20, 3, 'timber'),
    (290, 46, 26, 13, .03, 2, 'brick'),
    (312, 66, 41, 19,-.198, 4, 'white'),
    (318, 31, 24, 24,-.156, 3, 'brick'),
    (342,-15, 64, 16,1.425, 3, 'amber'),
    (353, 72, 39, 16,1.31, 3, 'brick'),
]
# Additional perimeter shops. Frontage y ≈ 15.4 − .33 x.
def street(x0,x1,d,n,kind):
    a=atan2(-.33,1)
    mid=(x0+x1)*.5
    return (mid-.5*d*sin(a),15.4-.33*mid+.5*d*cos(a),(x1-x0)/cos(a),d,a,n,kind)

EDGE=[
    street(145,171,21,3,'outlet'),
    street(177,220,20,3,'gold'),
    street(246,302,14,3,'retail'),
    street(308,334,23,3,'silver'),
    (270,83,31,8,-.04,2,'retail'),
    (311,84.6,34,7,-.128,2,'retail'),
]
SPRING=(191,-14)

def region():
    file=Path(__file__).resolve().parents[2]/'references/江阴老城中心/map/fieldwork/districts.geojson'
    ring=json.loads(file.read_text())['features'][1]['geometry']['coordinates'][0]
    return Polygon([((x-120.266511)*94585,(y-31.9082347)*110885) for x,y in ring])

def envelope(r):
    x,y,w,d,a,_,_=r
    return translate(rotate(box(-w/2,-d/2,w/2,d/2),a,use_radians=True),x,y)

INK='#2c3035'
GREY='#797877'
PAPER='#f5f1e7'
GLASS='#466570'
GLOW='#ffe3a2'
RED='#c32524'
GOLD='#e9b452'
CORNICE='#43372f'
WOOD='#874831'
BLUE='#20588b'
TEAL='#7ea0aa'
TILE='#50545b'
BRONZE='#4a3930'
STONE='#bdb8b2'

def run(g,p,q,w,z,h,c):
    dx,dy=q[0]-p[0],q[1]-p[1]
    g.box((p[0]+q[0])/2,(p[1]+q[1])/2,z,hypot(dx,dy),w,h,c,atan2(dy,dx))

def bronze(g,pose):
    # Local +X is the figure's gaze. Separate adult, child and bent drawing poses.
    pull = pose=='lift'
    seated=pose=='wash'
    child = pose=='child'
    hip=(0,0,.49 if seated else (.64 if child else .83))
    neck=(.52 if pull else .15,0,.99 if seated or child else (1.17 if pull else 1.39))
    def limb(a,b,r):
        g.beam(a,b,r,BRONZE,8)
        g.ball(*b,r,r,r,BRONZE,7)
    g.beam(hip,neck,.165 if not child else .118,BRONZE,11)
    g.ball(*hip,.174,.181,.155,BRONZE,8)
    g.ball(neck[0]-.066,0,neck[2]-.076,.15,.224,.157,BRONZE)
    g.ball(neck[0]+.076,0,neck[2]+.1,.112,.113,.149,BRONZE,9)
    g.ball(neck[0]+.173,0,neck[2]+.078,.034,.029,.038,BRONZE,6)
    if seated:
        g.box(0,0,.176,.33,.40,.35,BRONZE)
        g.ball(neck[0]-.045,0,neck[2]+.115,.076,.073,.079,BRONZE)
        for i in range(8):
            g.ball(-i*.013,.025*(-1)**i,1.066-.048*i,.04,.041,.048,BRONZE,6)
    for s in (-1,1):
        knee=(.38 if seated else .125+s*.12,.115*s,.436 if not child else .339)
        foot=(.47 if seated else -.046+s*.145,.12*s,.083)
        limb((0,.106*s,hip[2]),knee,.092)
        limb(knee,foot,.067)
        g.ball(foot[0]+.06,foot[1],.071,.158,.069,.067,BRONZE,8)
        elbow=(neck[0]+.082,.22*s,neck[2]-.297)
        hand=(neck[0]+.214,.15*s,neck[2]-.479)
        limb((neck[0]-.05,.157*s,neck[2]-.065),elbow,.068)
        limb(elbow,hand,.054)
    if pose=='carrier':
        g.beam((-.73,-.21,1.615),(.94,-.21,1.02),.029,BRONZE)
        g.cyl(.74,-.24,.16,.146,.31,BRONZE,11,.175)
        g.cyl(.74,-.24,.321,.153,.012,'#79634d',11)
        for i in (-1,1):
            g.beam((.74+i*.147,-.24,.299),(.74+i*.079,-.24,.541),.014,BRONZE)
        g.beam((.655,-.24,.54),(.825,-.24,.54),.019,BRONZE)

def collar(g,rnd):
    # Irregular octagonal outside, worn circular lip, shaded open interior.
    n=32
    rings=[]
    for row,(r,z) in enumerate(((.41,.01),(.419,.07),(.39,.39),(.363,.449),(.241,.451),(.232,.391),(.217,.039))):
        pts=[]
        for j in range(n):
            t=j*tau/n
            b=r+rnd.uniform(-.01,.01)
            if row<4: b/=cos(t%(pi/4)-pi/8)
            pts.append((b*cos(t),b*sin(t),z+rnd.uniform(-.011,.011)))
        if rings:
            col=['#7e7972','#998e85','#b9b4ae','#ccc7bf','#d7d1c8','#a7a09a','#645c55'][row]
            for j in range(n):
                a,b=rings[-1][j-1],rings[-1][j]
                g.face([a,b,pts[j]],col)
                g.face([a,pts[j],pts[j-1]],col)
        rings.append(pts)
    g.cyl(0,0,.026,.237,.02,'#1d1e20',16)

def spring(g,stage):
    rnd=Random(1061)
    with g.at(0,0,a=pi/8):
        g.cyl(0,0,.025,3.77,.044,'#867d74',8)
        g.cyl(0,0,.061,3.52,.035,'#9d948b',8)
        g.cyl(0,0,.129,2.55,.119,'#c3b9ac',8)
        g.cyl(0,0,.188,2.01,.02,'#a39a8d',8)
    # Fan of cuts in the pale paving around the weathered rims.
    for j in range(8):
        a=j*pi/4
        with g.at(0,0,0,a):
            g.box(0,1.871,.196,1.569,.012,.009,'#776d61')
            g.box(0,2.159,.189,.012,.398,.009,'#6b6159')
        with g.at(0,0,0,a+pi/8):
            g.box(0,2.273,.192,.012,.544,.01,'#665f57')
    for i in range(4):
        with g.at(.9*cos(pi/2*i),.9*sin(pi/2*i),.191,i*.57):
            collar(g,rnd)
    if stage>=3:
        # Western rim inscription documented in JYH16. Stamp, not a scan.
        with g.at(-.9,0,.191,-pi/2):
            g.text('关勇义泉',0,-.432,.235,.295,.081,'#635e52')
    # Open west side, two steps up. Pairs of exposed rafters rest on wood purlins.
    pts=[(-2.55,3.66),(1.61,3.66),(3.66,1.61),(3.66,-1.61),(1.61,-3.66),(-2.55,-3.66)]
    # Continuous slabs remove coplanar corner intersections at the mitres.
    for level in range(2):
        path=LineString(pts)
        deck=path.buffer(1.06-level*.28,cap_style=2,join_style=2)
        z=.173+level*.16
        g.paving(deck,z,'#afa9a2')
        for p,q in zip(deck.exterior.coords,list(deck.exterior.coords)[1:]):
            g.face([(*p,z-.169),(*q,z-.169),(*q,z),(*p,z)],'#6f685f')
            run(g,p,q,.036,z-.018,.044,STONE)
    for p,q in zip(pts,pts[1:]):
        dx,dy=q[0]-p[0],q[1]-p[1]
        length=hypot(dx,dy)
        with g.at((p[0]+q[0])/2,(p[1]+q[1])/2,0,atan2(dy,dx)):
            g.box(0,.784,.608,length+.74,.208,.5,'#4f4943')
            g.box(0,.784,.889,length+.77,.257,.083,INK)
            g.box(0,0,3.004,length+.06,.22,.28,'#844721')
            for s in (-1,1):
                g.box(0,s*1.063,2.895,length+.38,.085,.085,'#e1c5a6')
                g.box(0,s*.835,2.95,length+.34,.097,.127,'#864222')
            g.box(0,0,3.527,length,.125,.124,WOOD)
            for j in range(round(length/.18)+1):
                x=(j/round(length/.18)-.5)*length
                for s in (-1,1):
                    g.beam((x,0,3.491),(x,s*1.076,2.883),.045,'#ad5b2f',7)
    for x,y in pts:
        g.ball(x,y,.455,.22,.22,.148,'#b0a596',12)
        g.cyl(x,y,1.8,.137,2.46,'#a98245',12)
        g.cyl(x,y,3.213,.102,.53,WOOD,8)
        g.box(x,y,2.92,.337,.382,.19,WOOD)
    # Province marker faces west, with stele display facing the opposite side.
    with g.at(-2.83,0,0,-pi/2):
        for z,w,d,h in [(.108,1.74,.67,.106),(.425,1.46,.487,.54),(.742,1.585,.589,.088),(1.228,1.371,.297,.895)]:
            g.box(0,0,z,w,d,h,'#af9d8f')
        g.box(0,.177,1.444,1.236,.022,.66,'#637072')
        g.text('江苏省文物保护单位',0,-.156,1.504,1.203,.093,'#374941')
        g.text('广济古泉',0,-.156,1.293,.75,.149,'#1e4134')
        g.text('时代  宋',0,-.156,1.095,.28,.063,'#354a41')
        g.text('江苏省人民政府二〇一一年公布',0,-.156,.991,1.048,.057,'#354a41')
        g.text('江阴市人民政府二〇一三年立',0,-.156,.884,.991,.057,'#354a41')
        # Reverse side of the plinth has round inserts and a central relief.
        for s in (-1,0,1):
            g.beam((s*.417,.24,.446),(s*.417,.274,.446),.104,'#938274',12)
            g.beam((s*.417,.269,.446),(s*.417,.283,.446),.067,'#b2a390',12)
    for x,y,a,k in [(-2.05,-1.588,pi*.43,'carrier'),(1.233,-1.044,2.175,'lift'),(1.358,1.017,-1.98,'wash'),(.7,1.803,-1.7,'child')]:
        with g.at(x,y,.199,a):
            bronze(g,k)
    g.cyl(-.89,-.909,.332,.175,.269,BRONZE,10,.201)
    g.cyl(-.89,-.909,.466,.181,.019,'#6e5746',10)
    for h in (-1,1):
        g.beam((-.89+h*.187,-.909,.457),(-.89+h*.13,-.909,.72),.016,BRONZE,6)
    g.beam((-1.02,-.909,.724),(-.76,-.909,.724),.027,GOLD,6)
    g.cyl(.58,.763,.281,.211,.196,BRONZE,11,.249)
    g.cyl(.58,.763,.375,.226,.019,'#6b5446',11)
    g.cyl(-2.44,1.26,1.897,.048,3.72,'#a68346',10)
    g.beam((-2.44,1.49,3.713),(-2.44,.69,3.713),.036,'#ac874e',8)
    g.cyl(-2.44,.72,3.322,.014,.729,WOOD)
    g.cyl(-2.44,.72,3.039,.126,.367,'#bd914a',12)
    g.cyl(-2.44,.72,3.032,.128,.061,'#efdaac',12)
    # Gray parapet, fretted screen, climbing plants and red lanterns on east sightline.
    for s in (-1,1):
        with g.at(5.9,s*3.7,0,-pi/2):
            g.box(0,0,.36,4,.37,.7,'#544d46')
            for i in range(9):
                g.box(i*.45-1.8,0,1.51,.021,.036,1.793,BRONZE)
            for j in range(5):
                g.box(0,0,.686+.429*j,3.6,.041,.022,BRONZE)
            for j in range(6):
                with g.at(rnd.uniform(-1.76,1.76),0,.693):
                    trees.bush(g,j+80,.77)
    if OLD:
        period_planting(g)
    g.box(8,-5,1.2,.3,4,2.4,'#6c4144' if OLD else '#716c64')
    if OLD:
        for i in range(14):
            for j in range(8):
                if rnd.random()>.2:
                    g.box(7.83,-6.7+i*.253,.34+j*.22,.026,rnd.uniform(.047,.17),.083,GOLD)
    # Yellow vertical storefront beside the well, continuing the view down the alley.
    with g.at(14.15,5.96,0,-pi/2):
        g.box(0,1.546,4.594,8.592,3.102,9.187,'#e6dac1')
        g.box(0,-.077,6.349,8.568,.206,5.362,'#b4884e')
        for j in range(49):
            g.box(.173*j-4.182,-.228,6.34,.043,.075,5.297,'#d4a96a')
        g.box(0,-.163,1.522,8.217,.397,3.086,GLASS)
        g.box(0,-.244,3.502,8.707,.521,.894,INK)
        for j in (-2.56,0,2.56):
            g.box(j,-.294,6.529,1.378,.201,3.097,INK)
            g.box(j,-.419,6.507,1.241,.079,2.941,'#55717b')
            g.box(j,-.47,6.511,.067,.06,3.011,INK)
            g.box(j,-.482,6.284,1.217,.058,.094,INK)
        if OLD:
            g.text('SEEN 舜牌',-.322,-.546,3.51,3.767,.586,PAPER)
        for x in (7,11,15):
            run(g,(x,-3),(x,3),.018,3.03,.019,INK)
            for i in range(5):
                lantern(g,x,(i-2)*1.21,2.721)

def period_planting(g):
    """2016 west-to-east photograph: a foliage panel, potted cycads, lane carpet."""
    for x,y in [(11.71,2.48),(10.98,-3.59)]:
        g.cyl(x,y,.282,.304,.532,'#9b692f',10,.396)
        g.cyl(x,y,.531,.421,.084,'#d7a351',10)
        g.cyl(x,y,.849,.122,.747,'#543c2b',9,.159)
        for j in range(17):
            with g.at(x,y,1.111,j*tau/17):
                z=.393+.251*sin(3*j)
                a=(0,0,0)
                b=(.494,0,z)
                c=(.941,0,z-.233)
                g.beam(a,b,.022,'#506536',5)
                g.beam(b,c,.017,'#566e31',5)
                for k in range(9):
                    t=(k+.5)/9
                    xx,zz=.95*t,z*min(2*t,1)-.233*max(2*t-1,0)
                    for sign in (-1,1):
                        g.face([(xx-.046,0,zz),(xx+.167,sign*.125,zz-.071),
                                (xx+.052,0,zz+.011)],'#436334' if k%3 else '#628246')
    for j in range(8):
        for k in range(4):
            g.ball(6.03,2.074+j*.414,.953+.392*k,.249,.359,.323,
                   '#385b34' if (j+k)%2 else '#416938',6)
    g.box(14,0,.023,13,1.19,.021,'#a33325')
    with g.at(13.571,2.241,2.486,-pi/2):
        g.box(0,0,0,.379,.046,.225,BLUE)
        g.text('120',0,-.029,0,.312,.159,PAPER)


def lantern(g,x,y,z):
    g.cyl(x,y,z,.055,.584,GOLD,6)
    g.ball(x,y,z,.226,.226,.241,'#c92920',9)
    g.cyl(x,y,z-.314,.021,.108,GOLD,5)

def roof(g,w,d,h,i,stage):
    """Intersecting hip roofs with clipped gables and exposed tile courses."""
    rows=max(1,round(w/24))
    for k in range(rows):
        x=(k+.5-rows*.5)*w/rows
        with g.at(x,0,h):
            a=w/rows*.5+.604
            b=d*.5+.639
            rise=min(4.04,b*.404)+.32*((i+k)%3)
            tip=min(a*.6,b*.48)
            c=['#54585e','#484e56','#65686d'][(i+k)%3]
            g.box(0,0,.043,a*2,b*2,.244,'#363a3f')
            for sign in (-1,1):
                p=(-a,sign*b,.147)
                q=(a,sign*b,.147)
                r=(a-tip,0,rise); t=(-a+tip,0,rise)
                g.face([p,q,r,t] if sign<0 else [q,p,t,r],c)
                g.face([(a*sign,-sign*b,.147),(a*sign,sign*b,.147),(sign*(a-tip),0,rise)],c)
                g.box(0,sign*(b-.22),-.113,a*2,.342,.16,PAPER)
                for s in (-1,1):
                    g.beam((a*s,sign*b,.17),((a-tip)*s,0,rise),.108,'#878781',6)
                if stage>=3:
                    for j in range(1,int(b/.52)):
                        u=j*.52/b
                        g.box(0,sign*b*(1-u),.147+(rise-.147)*u,2*(a-tip*u),.053,.036,'#42474b')
            g.box(0,0,rise,2*(a-tip)+.18,.19,.19,'#84888a')
            if k==0 and i in (2,4,5,9,10):
                for q in (-1,1):
                    with g.at(q*(a*.49),-b+.87,.05):
                        g.box(0,.67,.637,2.34,1.7,1.153,PAPER)
                        g.box(0,-.2,.636,1.91,.061,.91,GLASS)
                        g.box(0,-.233,.63,.068,.064,.97,INK)
                        g.face([(-1.222,-.19,1.186),(1.222,-.19,1.186),(0,-.19,1.964)],PAPER)
                        for side in (-1,1):
                            g.face([(0,-.365,1.969),(1.407*side,-.365,1.112),(1.407*side,2.81,1.112),(0,2.94,1.969)],TILE)
                            g.beam((0,-.361,1.968),(1.4*side,-.361,1.108),.064,INK,5)

def window(g,w,z,clr,style,k,stage):
    fr=CORNICE if style=='timber' else '#353c40'
    depth=.44 if style in ('white','amber') and k%4==2 else .14
    c=(GLASS,'#394d58','#5a7580','#506570')[k%4]
    g.box(0,-.5*depth,z,w,depth,2.635,fr)
    g.box(0,-depth,z+.034,w-.14,.074,2.387,c)
    # High transom, stone sill and alternating metal louvre panels.
    g.box(0,-depth-.061,z+.679,w,.067,.068,fr)
    g.box(0,-depth,z-1.332,w+.29,.241,.123,clr)
    g.box(0,-depth-.053,z,.072,.07,2.56,fr)
    if style=='timber' or k%7==0:
        for j in (-.332,-.163,.163,.332):
            g.box(j*w,-depth-.065,z,.042,.054,2.426,fr)
    if stage==3:
        if k%3==2:
            for j in range(4):
                g.box(0,-depth-.133,z-1.246+j*.103,w,.131,.066,INK)
        if k%3==0:
            g.box(0,-depth-.046,z+1.026,w-.24,.012,.196,'#69818a')
        if k%7==0:
            g.box(.185,-depth-.33,z-1.387,1.183,.609,.609,'#dbd7d0')
            g.beam((0,-depth-.634,z-1.387),(0,-depth-.656,z-1.387),.219,GREY,9)
            for j in range(3):
                g.box(.56,-depth-.642,z-1.493+.114*j,.206,.023,.045,GREY)

def storefront(g,w,kind,i,j,key,stage):
    cap=RED if key=='蜜雪冰城' else INK
    if key in ('意尔康','正新鸡排','卡奇游乐园'):cap='#ad292c'
    if key=='屈臣氏':cap='#177875'
    if key=='时尚莱迪':cap='#155b85'
    if kind in ('gold','silver') and key in ('老凤祥银楼','银楼'):
        cap='#631e14'
    if not key: cap=(INK,'#7a6756','#4e5a64','#4d4241','#b2906a')[(i+j)%5]
    g.box(0,-.085,1.564,w-.05,.207,3.104,'#3d545d')
    g.box(0,-.214,3.562,w-.004,.472,.924,cap)
    g.box(0,-.16,.14,w,.21,.252,'#635f5a')
    for k in range(5):
        g.box(w*(k/4-.5),-.217,1.584,.086,.087,3.043,INK)
    g.box(0,-.25,2.487,w,.061,.065,INK)
    g.box(0,-.222,1.244,1.58,.063,2.41,'#2e4046')
    g.box(0,-.27,1.246,1.616,.047,.043,TEAL)
    g.box(0,-.258,1.239,.041,.097,2.428,INK)
    if key:
        letter=GOLD if key in ('老凤祥银楼','银楼','宝灵珠宝') else PAPER
        g.text(key,0,-.484,3.548,min(.773*len(key),w-.47),.61,letter)
    if stage>=2:
        g.box(0,-.76,3.021,w,1.586,.071,TEAL)
        g.box(0,-1.53,3.026,w,.114,.153,'#686f71')
        g.box(0,-.33,2.916,w-.38,.045,.032,GLOW)
        for s in (-1,1):
            x=(w/2-.251)*s
            g.beam((x,-.429,3.953),(x,-1.504,3.04),.018,INK,5)
            if stage>=3:
                g.box(s*.095,-.312,1.145,.034,.068,.596,GOLD)
                g.face([(s*.212*w,-.194,1.693),(s*.453*w,-.194,2.05),
                        (s*.453*w,-.194,2.406),(s*.212*w,-.194,2.406)],'#709095')
        if i%3!=0: lantern(g,w*.276,-1.31,2.728)
    if not OLD and stage==3 and (i+j)%3==1:
        g.box(-w*.316,-.229,1.392,.892,.074,1.613,PAPER)
        g.box(-w*.316,-.286,1.573,.802,.055,1.124,'#be6b4c')
        g.box(-w*.316,-.286,.839,.578,.034,.045,INK)

SIGNS_2017={
    (1,3):['特色海鲜'],
    (3,0):['屈臣氏','时尚莱迪'],
    (7,0):['三月叁'],
}
SIGNS_2025={
    (2,0):['快鱼','正新鸡排'], (2,2):['美食城'],
    (10,0):['蜜雪冰城','古茗'],
    (11,0):['瑞幸咖啡'], (12,0):['京东奥莱','HLA海澜之家'],
    (13,0):['森马','D·F','银楼','意尔康','宝灵珠宝'],
    (15,0):['老凤祥银楼'],
}
SIGNS=SIGNS_2017 if OLD else SIGNS_2025
WALL={'timber':'#dad2bf','amber':'#a69c87','white':'#eee9dc','brick':'#767577',
      'outlet':'#d9d5cb','gold':'#bd9c7a','retail':'#cdc1ac','silver':'#81796e'}

def commercial(g,i,r,stage):
    x,y,w,d,a,n,kind=r
    h=4.32+(n-1)*3.78
    wall=WALL[kind]
    with g.at(x,y,0,a):
        g.box(0,0,h/2,w,d,h,wall)
        if not stage:return
        if i<12 or i==14:
            roof(g,w,d,h,i,stage)
        else:
            g.box(0,0,h+.142,w+.564,d+.564,.32,'#5f6062')
            g.box(0,0,h+.289,w-.514,d-.514,.141,'#b1aaa1')
            if stage>=2:
                for j in range(4):
                    g.box(2*j-3,1,h+.83,1.523,1.273,1.,'#99968f')
                    g.cyl(2*j-3,1,h+1.317,.532,.092,INK,9)
        for s,(fx,fy,length) in enumerate([(0,-d/2,w),(w/2,0,d),(0,d/2,w),(-w/2,0,d)]):
            with g.at(fx,fy,0,s*pi/2):
                if i==12 and s==0 and not OLD:
                    outlet(g,length,stage)
                    continue
                if i==15 and s in (0,1) and not OLD:
                    silver(g,length,stage)
                    continue
                count=max(1,round(length/6.53))
                names=SIGNS.get((i,s),[])
                for k in range(count):
                    with g.at((k+.5-count/2)*length/count,0):
                        key=names[k] if k<len(names) else ''
                        storefront(g,length/count,kind,i*4+s,k,key,stage)
                        if not OLD and stage==3 and s==0 and i%4==1 and k==1:
                            shops._menu(g,-1.04,'#d19260')
                for fl in range(1,n):
                    z=4.32+3.78*(fl-1)
                    g.box(0,-.196,z,length+.164,.535,.225,INK if kind=='brick' else CORNICE)
                    if kind=='brick':
                        for j in range(3):
                            g.box(0,-.03,z+.2+j*.156,length,.12,.069,'#535455')
                    panes=round(length/3.634)
                    span=length/panes
                    for k in range(panes):
                        with g.at((k+.5-panes*.5)*span,0):
                            window(g,span*(.64 if kind=='brick' else .839),z+1.956,wall,kind,i+k,stage)
                    if kind in ('timber','silver'):
                        for j in range(panes+1):
                            g.box((j-panes/2)*span,-.142,z+1.881,.19,.402,3.71,WOOD)
                if i==13 and s==0 and not OLD:
                    span=length/count
                    g.box(-length*.5+span*.66,-.679,7.606,span*1.342,.725,6.13,'#28363a')
                    for k in range(9):
                        g.box(-length*.5+span*k/6,-1.053,7.606,.047,.058,6.11,GREY)
                    g.text('SEMIR',-length*.5+span*.66,-1.083,7.73,span*1.12,1.83,PAPER)
                    u=2.5*span-length*.5
                    g.box(u,-.674,3.708,span,.727,1.48,GOLD)
                    g.text('银楼',u,-1.053,3.716,2,1,'#5c2a1b')
                    for k in range(16):
                        g.box(u+(k-7.5)*.372,-.669,6.5,.094,.097,3.82,CORNICE)
                    for sign in (-1,1):
                        g.cyl(u+sign*(span/2-.22),-.71,4.104,.172,8.19,'#9f2b23')
                if not OLD and i in (3,5,7,10) and s==0:
                    g.box(-length*.5+.455,-.79,5.79,.212,1.592,2.656,BLUE)
                    g.box(-length*.5+.451,-1.658,5.79,.198,.125,2.657,PAPER)
                if i==3 and s==0:
                    for j in range(3):
                        g.box(1.43*j,-.545,8.2,1.365,1.17,6.627,'#487991')
                        for k in range(4):
                            g.box(1.43*j,-1.131,5.15+1.93*k,1.446,.089,.117,PAPER)

def outlet(g,w,stage):
    x=-.173*w
    g.box(x,-.354,6.05,.651*w,.79,12.1,'#bb2023')
    g.text('京东奥莱',x,-.769,8.03,w*.523,3.15,PAPER)
    g.box(x,-1.65,4.33,.67*w,3.34,.941,RED)
    g.text('京东奥莱',x,-3.333,4.295,3.22,.702,PAPER)
    g.box(x,-.762,1.923,.57*w,.13,3.88,GLASS)
    for j in range(11):
        g.box(x+.057*w*(j-5),-.852,1.91,.097,.103,3.85,INK)
    for j in range(3):
        g.box(x,-1.113-j*.414,.088*(3-j),.58*w,.891,.171,STONE)
    hx=.326*w
    g.box(hx,-.424,6.03,.344*w,.973,12.08,'#27353b')
    for j in range(31):
        g.box(hx+w*.011*(j-15),-.941,8.22,.095,.182,7.56,'#909996')
    g.text('HLA',hx,-1.05,8.27,5.328,2.16,PAPER)
    g.box(hx,-1.32,3.705,.346*w,1.501,1.519,'#0e4786')
    g.text('HLA 海澜之家',hx,-2.089,3.699,.294*w,.96,PAPER)
    g.box(hx,-.963,1.443,.328*w,.135,2.89,GLASS)
    for j in range(6):
        g.box(hx+w*.065*(j-2.5),-1.073,1.443,.078,.135,2.89,INK)

def silver(g,w,stage):
    # J34 dark overhanging corner. The red-column jewellery frontage is separate.
    g.box(0,-.291,6.092,w,.653,12.234,'#392f29')
    g.box(0,-.721,1.712,w-.46,.298,3.19,'#4a433d')
    g.box(0,-1.013,4.264,w+.946,2.12,1.722,'#2c241f')
    g.text('老凤祥银楼',0,-2.088,4.294,9.72,1.338,GOLD)
    for k in range(2):
        g.box(0,-2.086,3.466+1.593*k,w+.864,.054,.065,GOLD)
    for j in range(10):
        g.box((j-4.5)*(w-.478)/10,-.916,1.801,.106,.132,3.147,'#bf9960')
    g.box(0,-.919,2.672,w-.447,.091,.08,'#b08e57')
    g.box(0,-.761,8.588,w-.632,.343,6.723,'#505759')
    for j in range(int(w/.369)):
        g.box(.32-w*.5+j*.369,-1.023,8.52,.107,.189,6.665,CORNICE)
    for j in range(5):
        g.box(0,-1.098,5.342+j*1.642,w-.372,.288,.168,CORNICE)
    g.box(0,-.873,12.184,w+1.71,1.95,.341,INK)

def overhead(g,p,q):
    """Glass parapets, central frame, cylindrical columns, two cross-alley bridges."""
    dx,dy=q[0]-p[0],q[1]-p[1]
    w=hypot(dx,dy)
    with g.at((p[0]+q[0])/2,(p[1]+q[1])/2,0,atan2(dy,dx)):
        g.box(0,0,4.214,w,3.21,.29,INK)
        g.box(0,0,4.387,w,3.19,.143,PAPER)
        for s in (-1,1):
            g.box(0,s*1.451,4.98,w,.068,1.074,TEAL)
            g.box(0,s*1.451,5.534,w,.106,.105,INK)
            for j in range(1,int(w)):
                g.box(j-w*.5,s*1.451,4.979,.053,.108,1.086,GREY)
            for x in (-w/3,w/3):
                g.cyl(x,s*1.15,2.073,.114,4.15,'#96928b',9)
                g.cyl(x,s*1.15,.18,.164,.353,STONE,10)
        g.box(0,0,7.807,w,3.334,.094,TEAL)
        for j in range(5):
            for sign in (-1,1):
                g.box(j*w/4-w/2,sign*1.457,6.053,.092,.113,3.539,INK)
            g.box(j*w/4-w/2,0,7.85,.122,3.41,.124,INK)

def bowed(g):
    # J6: broad, airy second floor gallery with curved glass handrail.
    def pt(j):
        t=j/16
        return ((t-.5)*28,-2.4-3.64*sin(t*pi))
    for i in range(16):
        x,y=pt(i)
        u,v=pt(i+1)
        for z,c in [(4.293,PAPER),(4.055,GREY),(7.66,TEAL)]:
            g.face([(x,y,z),(u,v,z),(u,0,z),(x,0,z)],c)
        run(g,(x,y),(u,v),.119,4.176,.252,GREY)
        run(g,(x,y),(u,v),.07,4.834,1.076,'#89afbb')
        run(g,(x,y),(u,v),.107,5.39,.114,INK)
        run(g,(x,y),(u,v),.117,7.62,.13,PAPER)
        g.box(x,y,4.836,.046,.092,1.123,INK)
    for j in range(0,17,2):
        x,y=pt(j)
        g.box(x,y+.827,3.827,.327,.371,7.661,PAPER)
        g.box(x,y/2,7.697,.091,-y,.096,INK)
        if j%4==0:
            lantern(g,x,y+.34,3.75)

def bend(g):
    # J18/J20: curved ochre ribs, hanging blue sign and two bands of slit windows.
    def pt(i,r):
        a=(i/22-.5)*pi*.703
        return r*sin(a),r*cos(a)
    for i in range(22):
        p,q=pt(i,5.83),pt(i+1,5.83)
        run(g,p,q,.105,8.07,7.764,'#c99141')
        run(g,p,q,.089,1.524,3.02,'#334751')
        run(g,p,q,.154,3.57,1.13,INK)
        run(g,p,q,.145,11.938,.215,'#6e5942')
        if i not in (9,10,11,12):
            a=pt(i+.348,5.903)
            b=pt(i+.708,5.903)
            for z in (5.897,9.782):
                run(g,a,b,.063,z,2.813,'#48392c')
        run(g,pt(i,5.954),pt(i+.045,5.954),.065,8.07,7.714,'#ccaa60')
    g.box(0,5.913,7.899,2.205,.156,2.14,'#715632')
    g.box(0,6.009,7.899,1.947,.124,1.873,'#b98e4b')
    if OLD:return
    with g.at(.12,6.04,0,pi):
        g.text('Choulala',0,0,3.585,4.612,.673,PAPER)
    with g.at(5.37,3.707,0,pi):
        g.box(0,0,7.726,1.801,1.836,9.421,BLUE)
        for j,c in enumerate('澄江福地商业街'):
            g.text(c,0,-.953,11.44-1.24*j,1.163,1.178,'#ee5d42')
        g.box(2.181,-.07,8.4,1.98,.147,1.953,PAPER)
        g.box(2.181,-.188,9.043,1.979,.075,.572,BLUE)
        g.text('澄江福地',2.181,-.243,9.031,1.82,.408,PAPER)
        g.text('2',2.181,-.204,8.114,.991,1.152,RED)

def mall_entry(g):
    # The underground area is represented only by its above-grade throat.
    for x in (-2.41,2.41):
        g.box(x,0,2.419,.624,.772,4.843,GREY if OLD else '#205f86')
        g.box(x,-.397,2.419,.105,.04,4.71,TEAL)
        g.box(x,3.01,.573,.312,6.348,1.118,GREY)
    g.box(0,0,4.264,5.513,1.054,1.596,BLUE)
    g.box(0,-.536,4.264,5.304,.062,1.376,'#142637')
    g.text('时尚莱迪' if OLD else '聚汇莱迪',0,-.579,4.223,4.211,1.007,'#f9a444')
    g.box(0,2.891,.029,4.512,6.249,.059,INK)
    for j in range(8):
        for x in (-1.114,1.114):
            g.box(x,.276*j,.303-j*.037,1.492,.268,.07,GREY)
            g.box(x,.276*j-.123,.331-j*.037,1.492,.034,.024,GOLD)
    for x in (-1.98,0,1.98):
        g.box(x,.58,.652,.115,2.711,.843,TEAL)
        g.beam((x,-.822,1.116),(x,1.871,1.042),.066,INK,8)
        g.beam((x,1.871,1.042),(x,3.719,.063),.066,INK,8)
        g.beam((x,1.871,.86),(x,3.37,.063),.08,TEAL,8)

def fittings(g,stage):
    with g.at(281,-11.1,0,-.27):
        bowed(g)
    with g.at(346,-24.7,0,-1.724):
        bend(g)
    overhead(g,(237,21),(257,23))
    overhead(g,(296,50),(298,61.2))
    with g.at(251,-5,0,.334):
        mall_entry(g)
    with g.at(297,9,0,-.077):
        for x in (-1,1):
            g.box(1.37*x,0,3.98,.165,2.631,7.96,PAPER)
            g.box(0,1.29*x,3.98,2.63,.144,7.96,GLASS)
        g.box(0,0,7.942,3.18,3.044,.217,INK)
        for z in (0.224,3.963,7.814):
            g.box(0,0,z,2.834,2.748,.144,GREY)
    if not OLD:
        # Narrow retail canopy beside the goldsmith and perpendicular illuminated signs.
        with g.at(339,-64,0,1.43):
            for x in (-8,8):
                g.cyl(x,-2.07,1.96,.096,3.922,INK)
                g.box(x,-1.022,3.893,.086,2.219,.086,INK)
            g.box(0,-1.019,3.99,16.941,2.283,.12,TEAL)
            for x in range(-7,8,3):
                lantern(g,x,-2.01,3.618)
            for j in (-1,1):
                g.box(j*7.96,-2.333,4.937,.412,1.93,3.711,INK)
                g.box(j*7.96,-3.31,4.937,.188,.087,3.22,GLOW)
    if stage<3:return
    # Ceramic pots and bamboo groves beside the stone-lined approach.
    rnd=Random(17)
    for x,y in ((198,-9),(200,-8),(189,-21),(186,-21),(172,-15),(177,-14),(187,-5),(213,-13),(250,18)):
        g.cyl(x,y,.271,.43,.537,'#736457',10,.632)
        for _ in range(9):
            u,v=rnd.uniform(-.35,.35),rnd.uniform(-.35,.35)
            h=rnd.uniform(1.69,4.515)
            g.beam((x+u,y+v,.523),(x+u*1.7,y+v*1.7,h),.02,'#7f8b44',5)
            for j in range(4):
                a=rnd.random()*tau
                b,c=x+u*1.7,y+v*1.7
                z=h-j*.186
                g.face([(b,c,z),(b+.287*cos(a+.22),c+.287*sin(a+.22),z+.163),
                        (b+.66*cos(a),c+.66*sin(a),z+.322),(b+.271*cos(a-.24),c+.271*sin(a-.24),z+.13)],'#598041')
    if not OLD:
        # S-E33, S-E34 pastel storefront, striped upper sign, roller shutters.
        with g.at(236,34,0,.25):
            for j in range(4):
                with g.at((j-1.5)*2.863,0):
                    g.box(0,0,.292,2.672,.88,.542,STONE)
                    for k in range(4):
                        with g.at((k-1.5)*.624,0,.521):
                            trees.bush(g,17*j+k,.531)
        with g.at(258,54,0,-1.34):
            g.box(0,-7.297,2.013,11.341,1.001,4.012,'#da91a3')
            for j in (-1,1):
                g.box(2.71*j,-7.846,1.438,4.81,.114,2.861,'#d2c9b6')
                for k in range(13):
                    g.box(2.71*j,-7.926,.109+.21*k,4.79,.054,.022,GREY)
            for j in range(23):
                g.box((j-11)*.494,-7.837,5.81,.493,.381,3.914,
                      ('#e6a651','#78acb4','#d7829a','#e8cc69','#798282')[j%5])
            g.box(0,-8.182,5.763,8.054,.326,1.84,'#71384f')
            g.text('卡奇游乐园',0,-8.365,5.763,6.37,1.207,PAPER)
    for j,(x,y,a) in enumerate([(205,-14,.15),(174,-8,.04),(228,-22,.29),(246,-11,-1.47),
             (231,34,0),(254,7,.18),(283,19,-1.2),(315,3,2.2),(328,-26,2.75),(206,-29,.16),
             (343,28,.25),(302,-26,1.41),(328,-63,2.86),(248,25,1.29),(237,-51,.381)]):
        with g.at(x,y,0,a):
            life.person(g,230+j)
            if j%3==0:
                with g.at(1.042,.16):
                    life.person(g,423+j)
    if not OLD:
        for i in range(5):
            with g.at(338+1.09*i,42+i*.26,0,1.97):life.bike(g,6+i)

def landscape(g,stage):
    # Paving starts just north of the 35 m public promenade.
    land=region().difference(LineString([(135.71,-49.43),(350.8,-120.45)]).buffer(17.49))
    g.paving(land,-.003,'#beb6aa')
    if stage<1:return
    for p,q in [((230,-57),(243,-27)),((240,-27),(325,-48)),((247,-13),(255,30)),
                ((259,16),(330,4)),((259,32),(337,48)),((327,-44),(335,23)),
                ((206,-17),(206,8)),((294,7),(323,-24))]:
        dx,dy=q[0]-p[0],q[1]-p[1]
        w=hypot(dx,dy)
        with g.at((p[0]+q[0])/2,(p[1]+q[1])/2,0,atan2(dy,dx)):
            for s in (-1,1):
                g.box(0,s*2.11,.005,w,.217,.009,'#905447')
                g.box(0,s*1.81,.006,w,.069,.011,'#77675e')
            for j in range(1,int(w/2)):
                g.box(-w/2+2*j,0,.008,.024,3.585,.004,'#a29c94')
    if stage<2:return
    for j,(x,y,h) in enumerate(((183,-9,6.5),(204,2,7.23),(203,-19,6.32),
        (230,-36,6.85),(224,30,7.2),(263,-20,4.8),(318,-5,6.3),(321,-17,6.05),
        (285,12,6.41),(285,69,5.76),(340,33,6.55),(348,38,5.2),(240,81,6.4),
        (320,-58,5.55),(278,-51,5.79),(213,27,7.0),(227,-4,6.1))):
        if any(envelope(r).distance(box(x-1,y-1,x+1,y+1))<1.47 for r in COURTS+EDGE):continue
        with g.at(x,y):
            g.cyl(0,0,.212,1.354,.442,'#786b5c',12)
            g.cyl(0,0,.449,1.406,.086,'#9a765b',12)
            g.cyl(0,0,.481,1.104,.071,'#5e6c43',12)
            trees.tree(g,2000+j,h)
    if not OLD:
        # S-E34. Slatted teardrop bench, in the open gap west of the approach.
        for x,y,a in [(231,-46,1.207),(242,-54,1.207),(312,-9,-1.701),(238,32,.229)]:
            with g.at(x,y,0,a):
                g.box(0,0,.206,3.763,.764,.396,INK)
                xy=[(-.78,.334),(-.816,.428),(-.683,.506),(-.285,.5),(-.155,.59),
                    (-.075,.908),(0,.945),(.075,.908),(.155,.59),(.285,.5),(.683,.506),(.816,.428),(.78,.334)]
                for p,q in zip(xy,xy[1:]):
                    g.face([(-2,*p),(2,*p),(2,*q),(-2,*q)],'#986241')
                    for j in (-2,2):
                        g.beam((j,*p),(j,*q),.044,INK,5)
                for j in range(31):
                    g.box(.129*j-1.941,0,.507,.111,1.416,.039,'#b47b59')
    for x,y in [(201,-18),(178,-10),(222,-29),(313,-16),(243,34),(318,8),(282,62),(351,33)]:
        with g.at(x,y):
            life.lamp(g,classic=True)

def build(g,stage):
    g.group('F00 · 福地商业街铺装与绿荫')
    landscape(g,stage)
    for i,r in enumerate(COURTS+EDGE):
        g.group(('F01 · 福地十二栋 · 模型编号 ' if i<12 else 'F02 · 外沿商铺 · 模型编号 ')+str(i+1))
        commercial(g,i,r,stage)
    g.group('F03 · 广济古泉 · 石井与汲水群像 · 位置推定')
    with g.at(*SPRING):
        if stage>=2: spring(g,stage)
        else: g.cyl(0,0,.11,2.471,.22,STONE,8)
    if stage>=2:
        g.group('F04 · 福地内街连廊与转角街牌')
        fittings(g,stage)
    return dict(reference_year=2017 if OLD else 2025,courts=len(COURTS),perimeter=len(EDGE),court_footprint_m2=round(sum(r[2]*r[3] for r in COURTS)),
                gross_above_ground_proxy_m2=round(sum(r[2]*r[3]*r[5] for r in COURTS)),spring_estimate_xy=SPRING)

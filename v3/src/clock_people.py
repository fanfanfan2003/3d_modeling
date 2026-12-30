"""Silver corner of the People's Department Store. Angles on the south-east ellipse
are in degrees. 'v' denotes the original oblique observations, not a construction grid.
"""
from clock_shared import *
from clock_shop import door, shell_window

ALLOY=('metal:#abb3bf','metal:#aab1bd','metal:#a3aeb8','metal:#a4aebc',
       'metal:#b0b7bf','metal:#adb5bc','metal:#acb4be')
BLUEGRAY=['metal:#739399','metal:#7e9a9f','metal:#778e99']
SHADOW='metal:#555962'
OLDGLASS='metal:#41717b'
GROUNDFLOOR=.217
SCREEN_BOTTOM=3.825
SCREEN_TOP=14.341
FRONT=28.5
EYE=46.01
WING=35.903

def curve(t,out=0):
    a=radians(t)
    return (-41.4+(25.4+out)*sin(a),65-(19.18+out)*cos(a))

def angle(t):
    a=radians(t)
    return atan2(19.18*sin(a),25.4*cos(a))

def axis():
    return (*curve(FRONT),angle(FRONT))

def back(x):
    # The curved lower roof behind the left observation tower, seen above S1 exit 1.
    y=42.20+(x+54.4)**2*.02142
    return (x,y)

def ridge(g,start,end,z0,z1,out0,out1,c,n=48):
    # Elliptical curved facade courses with fully joined edges, including end cuts.
    pts=[(*curve(start+(end-start)*i/n,out),z)
         for i in range(n+1) for out,z in [(out1,z0),(out0,z0),(out0,z1),(out1,z1)]]
    faces=[(4*i+j,4*i+(j+1)%4,4*i+(j+1)%4+4,4*i+j+4) for i in range(n) for j in range(4)]
    faces.extend([(3,2,1,0),tuple(range(4*n,4*n+4))])
    g.geom(pts,faces,c)

def satin(g,ta,tb,z0,z1,n,m,out=0):
    """Pressure-equalised panel joints. Separate face, edge fold and dark backing."""
    ridge(g,ta,tb,z0,z1,out-.278,out-.128,SHADOW,n)
    for i in range(n):
        p=curve(ta+(tb-ta)*i/n,out);q=curve(ta+(tb-ta)*(i+1)/n,out)
        with frame(g,p,q) as w:
            for j in range(m):
                dz=(z1-z0)/m
                zz=z0+dz*(j+.5)
                col=ALLOY[(i*23+j*3+i*j*5)%len(ALLOY)]
                g.box(0,.061,zz,w-.022,.146,dz-.03,col)
    ridge(g,ta,tb,z1-.058,z1+.111,out-.312,out+.092,SHADOW,max(3,n))

def lift(g,t0,t1,old):
    """Vertically articulated observation bay with a visible ochre car."""
    t=(t0+t1)*.5
    top=36.34
    cap=46.204
    dim=dist(curve(t0),curve(t1))
    with g.at(*curve(t),0,angle(t)):
        w=dim*.936
        g.box(0,.23,25.482,w+.128,.512,21.974,'metal:#414d55')
        for s in (-1,1):
            u=w*.381*s
            g.box(u,.006,25.482,.13,.119,22.447,STEEL)
            g.box(u-.174*s,-.049,25.482,.047,.033,22.447,BLACK)
        for k in range(12):
            g.box(0,-.084,14.598+k*1.988,w-.183,.148,.118,BLACKAL)
        # A single suspended car is visible beyond the glazing in both photos.
        z=32.317 if t<25 else 24.171
        g.box(0,-.411,z,w*.601,.711,2.903,'metal:#ba965d')
        g.box(0,-.786,z,w*.528,.067,2.267,'metal:#625f52')
        for h in (-1,1):
            g.box(0,-.822,z+h*1.23,w*.535,.07,.109,BRASS)
            g.box(0,-.834,z+h*.874,w*.529,.081,.242,'metal:#e3c68a')
            g.box(0,-.859,z+h*.684,w*.491,.065,.063,WHITE)
        for u in (-.16,0,.16):
            g.cyl(u,-.593,(top+z+1.43)/2,.023,top-z-1.43,GASKET,6)
        shape=[(-dim/2,0),(-w*.306,-1.079),(w*.306,-1.079),(dim/2,0)]
        for i,(p,q) in enumerate(zip(shape,shape[1:])):
            with frame(g,p,q) as l:
                y=-.032
                panels(g,0,-.073,(top+cap)/2,l,cap-top,2 if i==1 else 1,4,
                       ALLOY,SHADOW,t=.107,gap=.026)
                g.box(0,.017,cap+.076,l+.111,.332,.152,SHADOW)
                for k in range(10):
                    dz=(top-SCREEN_TOP)/10
                    h=SCREEN_TOP+(k+.5)*dz
                    g.box(0,.011,h,l-.027,.028,dz-.032,
                          'smoked:#60818d' if not old else 'smoked:#638f94')
                for j in range(11):
                    dz=(top-SCREEN_TOP)/10
                    h=SCREEN_TOP+j*dz
                    g.box(0,-.008,h,l+.071,.157,.072,AL)
                    g.box(0,-.077,h-.046,l,.022,.025,GASKET)
        for x,y in shape:
            g.box(x,y,25.666,.143,.159,22.726,AL)
            g.box(x-.012,y-.092,25.666,.036,.039,22.726,STEEL)
            g.box(x,y,41.595,.04,.071,9.17,SHADOW)
        g.box(0,-.472,cap+.036,w*.73,1.124,.092,SILL)
        for z in (top,14.387):
            g.box(0,-.464,z,w*.72,1.124,.09,SHADOW)

def logo(g):
    # Round bronze badge reduced to its visible principal rings.
    disc(g,0,0,0,1.907,.259,'metal:#56302c',48)
    disc(g,0,-.144,0,1.778,.07,'metal:#783c38',48)
    ring_xz(g,0,-.196,0,1.661,1.726,.074,'bronze:#985a4d',48)
    for i in (0,1):
        x=(-1 if i==0 else 1)*.377
        z=.432 if i==0 else -.432
        ring_xz(g,x,-.269,z,.353,.682,.127,'metal:#d5c4aa',32,
                -.02+i*pi,pi*1.34+i*pi)
        disc(g,x,-.362,z,.239,.078,'metal:#d3b495',20)
    span(g,(-.921,.071),(.912,-.03),-.322,.159,.078,'metal:#e2d5b4')

def tower(g,old):
    g.group('C3 · 人民商场 · 银色转角与竖缝'+(' · 跨期推定' if old else ''))
    ridge(g,0,66,SCREEN_TOP,45.856,-2.258,-2.141,'metal:#626975',32)
    # Left and right glazing are divided into two angled returns and one main face.
    for low,high,n,h in [(0,4.423,2,46.085),(4.423,7.916,1,45.781),
                         (17.945,22.137,2,45.993),(22.137,32.145,3,46.149),
                         (32.145,45.971,4,46.149),(45.971,50.828,2,45.928),
                         (62.231,66,1,45.806)]:
        satin(g,low,high,SCREEN_TOP,h,n,14,-.15)
    for theta in (4.423,32.145,45.971,66.0):
        with g.at(*curve(theta),0,angle(theta)):
            g.box(0,.1,30.197,.241,.227,31.666,'metal:#d2d4da')
            g.box(.113,-.018,30.197,.04,.108,31.666,STEEL)
    lift(g,7.916,17.945,old)
    lift(g,50.828,62.231,old)
    # Cutaway walls, parapets and the narrow antenna behind the caps.
    arc=[curve(t,-.42) for t in range(0,67,3)]
    slab(g,arc+[(-28.4,65.409),(-42.872,58.09)],45.801,.338,SHADOW)
    slab(g,arc+[(-28.4,65.409),(-42.872,58.09)],45.64,9.731,SHADOW)
    # Full-height side returns keep the upper volume closed from the street.
    for p,q in [(( -28.4,65.409),(-42.872,58.09)),((-42.872,58.09),curve(0,-.42)),
                (curve(66,-.42),(-28.4,65.409))]:
        with frame(g,p,q) as w:
            panels(g,0,.042,40.748,w,9.903,ceil(w/1.8),5,ALLOY,t=.081)
    for x,y,z in [(-35.566,49.318,48.59),(-20.719,56.374,47.248)]:
        g.cyl(x,y,(45.772+z)/2,.033,z-45.772,STEEL,8)
        g.cyl(x,y,45.925,.141,.394,STEEL)
    with g.at(-39.08,45.73):
        g.beam((0,0,46.023),(-.752,-.12,46.653),.036,STEEL)
        disc(g,-.722,-.153,46.347,.094,.221,INK,14)
    g.group('C3 · 人民商场 · 圆徽与竖排金字')
    t=36.1
    with g.at(*curve(t,.055),0,angle(t)):
        with g.at(0,-.174,43.076):logo(g)
        for i,(w,h,z,ch) in enumerate([(2.143,2.375,36.48,'人'),(2.026,2.353,31.26,'民'),
                                          (2.23,2.437,24.921,'商'),(2.213,2.238,19.682,'場')]):
            for s in (-1,1):
                for u in (-1,1):
                    disc(g,s*.412,-.106,z+u*.474,.046,.618,BLACKAL,8)
            lettering_layers(g,ch,0,-.143,z,w*.916,h*.882,
                             [(.062,.161,'metal:#261e16'),(.0,.053,'bronze:#be934c')],shear=.128)
        # Seal/inscription seen at the lower edge. Fine text remains illegible.
        g.box(-.408,-.135,16.659,.332,.215,.392,BRASS)
        for j in range(6):
            span(g,(.09*sin(j),16.899-.109*j),(.299,16.768-.097*j),-.218,.042,.074,BRASS)
        g.box(.131,-.221,16.488,.064,.075,.968,BRASS)
    g.group('C3 · 人民商场 · 观光梯顶与设备 · 推定')
    hvac(g,-34.689,55.692,45.805,2)

def marquee(g,old):
    # Rows of framed perforated panels flank the principal band of gold blades.
    g.group('C3 · 人民商场 · 服饰卖场金色外遮阳' if not old else
            'C3 · 人民商场 · 2017 对照铝带 · 假设')
    dark='metal:#211d1e' if not old else 'metal:#4a585c'
    trim_color='metal:#dcb143' if not old else 'metal:#9caaac'
    side_color='metal:#976217' if not old else 'metal:#7a8c8d'
    light_color='metal:#ffdc63' if not old else 'metal:#d6d9d6'
    low,hi=SCREEN_BOTTOM,SCREEN_TOP
    ridge(g,0,69.68,low,hi,-.342,1.318,dark)
    ridge(g,0,69.68,low-.099,low+.058,-.193,1.78,side_color)
    ridge(g,0,69.68,hi-.081,hi+.084,-.103,1.819,trim_color)
    # One structural rib every 315 mm, with a narrow, lighter folded leading edge.
    for k in range(96):
        t=k*69.68/95
        with g.at(*curve(t,1.658),0,angle(t)):
            z=(hi+low)/2
            g.box(0,.025,z,.048,.526,hi-low-3.418,
                  'metal:#785122' if not old else side_color)
            g.box(0,-.291,z,.06,.059,hi-low-3.371,light_color)
            for s in (-1,1):
                g.box(0,.052,z+s*3.299,.121,.674,.112,trim_color)
    for i in range(20):
        a=69.68*i/20;b=69.68*(i+1)/20
        with frame(g,curve(a,1.969),curve(b,1.969)) as w:
            for z in (low+.454,low+1.357,hi-.454,hi-1.357):
                g.box(0,.132,z,w,.216,.892,side_color)
                trim(g,0,-.059,z,w-.019,.889,.066,.199,trim_color)
                trim(g,0,-.117,z,w-.205,.732,.027,.063,light_color)
                if not old:
                    # The original does show a square wire lattice on the upper and lower rails.
                    n=max(9,round((w-.193)/.08))
                    for k in range(n):
                        g.box((w-.229)*((k+.5)/n-.5),-.096,z,.015,.028,.677,trim_color)
                    for k in range(8):
                        g.box(0,-.111,z+(k-3.5)*.078,w-.197,.022,.018,light_color)
    if old:return
    g.group('C3 · 人民商场 · 酒红色灯箱字')
    for k,ch in enumerate('服饰大卖场'):
        # Red faces, light trim and a deep shadowed return. Each unit turns with the arc.
        t=19.369+k*9.095
        with g.at(*curve(t,2.136),0,angle(t)):
            for x in (-.68,.68):
                for z in (8.56,9.838):
                    disc(g,x,.056,z,.062,.578,BLACKAL,8)
            lettering_layers(g,ch,0,.044,8.79,2.114,2.302,
                             [(.134,.158,'metal:#261715'),(.061,.079,'metal:#fbeeda'),
                              (.0,.126,'metal:#82132b')],serif=False)


def shell(g,old):
    g.group('C3 · 人民商场 · 沿街两翼与后楼 · 推定')
    # A short setback keeps the back wall clear of the Overture context to the north.
    wing=[back(-61.92+20.52*i/12) for i in range(13)]
    corner=[curve(i*2) for i in range(46)]
    rear=[(-16.4,91.21),(-62.1,92.778)]
    plan=wing+corner[1:]+rear
    slab(g,plan,GROUNDFLOOR,.342,GREY)
    slab(g,plan,4.05,.329,SIGNBASE)
    slab(g,wing+[curve(i*2,-.527 if i<=33 else 0) for i in range(1,46)]+rear,WING,.442,'granite:#94928b')
    slab(g,[(x+.144,y+.983) for x,y in wing]+[curve(i*2,-1.219) for i in range(1,46)]+rear,
         WING-.455,31.36,'metal:#545760')
    for i,(p,q) in enumerate(zip(wing,wing[1:])):
        with frame(g,p,q) as w:
            g.box(0,.293,19.7,w+.124,.561,31.36,SHADOW)
            g.box(0,.391,1.908,w+.126,.189,3.697,'granite:#454041')
            curtain(g,0,.093,1.987,w-.03,3.332,2,1,[DGLASS,'metal:#1e3437'],STEEL)
            g.box(0,-.079,3.921,w+.179,.593,.166,AL)
            if old:
                curtain(g,0,-.029,5.392,w,2.398,1,1,BLUEGRAY,AL)
            else:
                g.box(0,-.107,5.349,w-.016,.197,2.838,'metal:#a3bcb9')
            g.box(0,-.117,6.982,w+.088,.318,.241,STEEL)
            if i in (0,11):
                panels(g,0,-.117,18.5,w,22.753,1,11,ALLOY)
            else:
                curtain(g,0,-.047,18.479,w,22.803,1,7,BLUEGRAY,STEEL)
            g.box(0,-.054,30.139,w+.083,.326,.322,STEEL)
            curtain(g,0,-.167,31.552,w,2.539,1,1,['metal:#93a7a8','metal:#9ca9af'],AL)
            for t in range(3):
                g.box((t-1)*w/3,-.115,33.175,w/3-.071,.202,.562,'metal:#59696a')
            g.box(0,-.073,34.298,w-.018,.442,1.601,
                  ['metal:#719097','metal:#769199','metal:#7a9aa0'][i%3])
            g.box(0,-.116,35.244,w,.482,.318,AL)
            g.box(0,.104,35.538,w+.062,.242,.244,'metal:#688182')
            g.box(0,0,35.869,w+.137,.653,.199,AL)
    for j,(p,q) in enumerate([(corner[-1],rear[0]),(rear[0],rear[1]),(rear[1],wing[0])]):
        with frame(g,p,q) as width:
            n=ceil(width/4.43)
            for k in range(n):
                x=width*((k+.5)/n-.5)
                w=width/n
                for i in range(7):
                    z=2.48+i*4.831
                    g.box(x,.139,z,w,.269,4.817,'metal:#b1b9bd')
                    curtain(g,x,-.166,z+.355,w-.582,2.44,3,1,BLUEGRAY,STEEL)
                g.box(x,.028,34.781,w,.456,1.96,AL)
            g.box(0,-.213,35.833,width+.378,.771,.262,AL)
    for i in range(33,45):
        with frame(g,corner[i],corner[i+1]) as w:
            g.box(0,.12,19.674,w+.063,.36,31.554,SHADOW)
            for k in range(8):
                z=5.986+k*3.969
                curtain(g,0,-.091,z,w,2.921,1,2,BLUEGRAY,STEEL)
                g.box(0,-.023,z+1.979,w,.155,1.061,AL)
    # Weathered railing and sparse plants at the upper edge visible from S1.
    g.group('C3 · 人民商场 · 屋面栏杆和藤蔓')
    rng=Random(345)
    for p,q in zip(wing,wing[1:]):
        with frame(g,p,q,WING) as w:
            for z in (.104,.763,1.141):
                g.box(0,.276,z,w+.067,.063,.068,'metal:#62473e')
            for k in range(6):
                x=w*(k/6-.5)
                g.cyl(x,.276,.553,.025,1.128,'metal:#614538',6)
            g.box(0,.648,.279,w-.089,.576,.547,'ceramic:#7c4e39')
            for i in range(2):
                x=rng.uniform(-.778,.778);h=rng.uniform(.77,1.611)
                g.cyl(x,.677,(h+.442)*.5,.022,h-.43,'bark:#574936',6)
                g.ball(x,.657,h,.347,.303,rng.uniform(.271,.539),'leaf:#445533',6)
            for i in range(4):
                x=rng.uniform(-.749,.749);h=rng.uniform(.637,1.008)
                g.beam((x,.379,.839),(x+.062,.034,h*.5),.01,'bark:#46362b',5)
                for k in range(3):
                    g.ball(x+.045*(k%2),.005,.944-k*h*.226,.076,.052,.128,'leaf:#463a2a',5)
    g.box(-48.04,73.411,WING+.983,17.865,8.902,1.966,SILL)
    g.box(-48.04,73.411,WING+2.012,18.088,9.245,.217,GREY)
    for i in range(3):
        hvac(g,-49.733,81.429+3.827*i,WING,3)
        hvac(g,-31.362,72.052+4.211*i,WING,4)
    for y in [68.941,77.883]:
        for x in (-54.764,-50.311,-45.858,-41.405):
            g.box(x,y,WING+1.312,4.319,.26,1.14,GASKET)
            for k in range(8):
                g.box(x,y-.116,WING+.874+.124*k,4.319,.26,.057,STEEL)

SIGNBASE='granite:#56534e'

def billboards(g,old):
    # Walls under the exit 1 sign and at the east end seen in exit 3.
    g.group('C3 · 人民商场 · 两翼广告画面 · 示意')
    if old:return
    for i in range(1,12):
        with frame(g,back(-61.92+20.52*i/12),back(-61.92+20.52*(i+1)/12)) as w:
            g.box(0,-.291,18.518,w+.121,.23,23.225,'metal:#563337')
            g.box(0,-.424,18.518,w+.054,.021,22.971,'paper:#b1343e')
            g.box(0,-.442,10.867,w+.033,.031,6.714,'paper:#862634')
            g.box(0,-.473,12.027,w+.036,.031,.089,'paper:#d9a46a')
            g.box(0,-.327,30.134,w+.136,.551,.412,AL)
            for k in (-1,1):
                h=1.491+((i*773+k)%15)/3
                g.box(k*w/4,-.469,12.077+h/2,w*.482,.044,h,'paper:#a32c37')
                for j in range(4):
                    g.box(k*w/4,-.498,12.11+h*(j+.5)/4,w*.392,.016,.092,'paper:#c65a54')
    for text,x,z,w,h in [('JIANGYIN',-56.215,29.124,4.485,.291),
                         ('高品质  全现房  三盘联动',-56.125,28.561,7.103,.448)]:
        a=atan2(.04284*(x+54.4),1)
        with g.at(*back(x),0,a):
            g.text(text,0,-.551,z,w,h,'paper:#faf0d7')
    with g.at(-15.774,72.866,0,pi/2):
        g.box(0,0,17.001,18.662,.817,21.092,SHADOW)
        g.box(0,-.454,17.001,18.411,.128,20.788,'paper:#2e344b')
        trim(g,0,-.52,17.001,18.537,20.951,.166,.142,STEEL)
        for j in range(13):
            x=(j-6)*1.34
            h=1.272+4.871*(.5+.5*sin(17*j))
            g.box(x,-.57,7.224+h/2,1.279,.022,h,'paper:#42567d')
            for i in range(4):
                g.box(x,-.584,7.393+h*(i+.5)/4,.944,.012,.047,'paper:#8facd1')
        for j in range(3):
            g.box(0,-.532,18.931-j*.682,11.172-j,.016,.041,'paper:#dddcbc')
        g.text('江  阴',0,-.541,22.78,6.335,2.383,'paper:#e2d8c4')


def frontage(g,old):
    g.group('C3 · 人民商场 · 入口钢门与街面')
    # Forecourt is an annular apron between the storefront and the sidewalk.
    pts=[curve(k*2) for k in range(33)]+[curve(k*2,6.112) for k in reversed(range(33))]
    slab(g,pts,.04,.169,'granite:#998f80')
    for i in range(32):
        for j in range(6):
            d=.114+j*.983
            g.face([(*curve(i*2+.013,d+.96),.044),(*curve((i+1)*2-.013,d+.96),.044),
                    (*curve((i+1)*2-.013,d),.044),(*curve(i*2+.013,d),.044)],
                    'granite:#b1a99d' if j!=4 else 'granite:#8e887d')
    ridge(g,0,66,.039,.126,-.18,1.441,GREY)
    ridge(g,0,66,.126,.213,-.18,1.116,'granite:#b9b1a6')
    ridge(g,0,66,.208,.217,-.18,.894,GREY)
    for out in (1.322,1.405,1.079,1.022):
        z=.129 if out>1.2 else .217
        ridge(g,0,66,z-.009,z+.003,out-.027,out,GROUT)
    with g.at(*curve(FRONT),GROUNDFLOOR,angle(FRONT)):
        # Open four-panel doors. The area immediately inside the glass is clad in stone.
        door(g,5.68,3.452,BLACKAL,'' if old else '卖场入口')
        g.box(0,-.133,.007,3.492,.786,.014,'fabric:#63373a')
        if not old:
            g.box(0,-.201,3.148,4.982,.138,.648,'metal:#dfb73b')
            g.text('卖场入口',0,-.286,3.152,3.673,.548,'metal:#28334a')
        for side in (-1,1):
            panels(g,side*2.977,-.203,1.658,.361,3.322,1,6,
                   ('granite:#837c73','granite:#877d74'),t=.211)
            g.box(side*2.977,-.071,3.401,.449,.591,.237,SILL)
            g.box(side*2.977,-.117,.106,.443,.579,.202,SILL)
            g.box(side*2.921,-.227,1.643,.033,.089,3.241,STEEL)
    entry=[(0,6),(6,12),(12,20.792),(36.226,44.2),(44.2,52.2),(52.2,59.6),
           (59.6,66),(66,74),(74,82),(82,90)]
    for i,(a,b) in enumerate(entry):
        with frame(g,curve(a),curve(b),GROUNDFLOOR) as w:
            shell_window(g,w-.428,3.457,2,False)
            for side in (-1,1):
                panels(g,side*(w/2-.094),-.151,1.718,.229,3.443,1,6,
                       ('granite:#74706a','granite:#777671'),t=.16)
            if i in (0,1,7,8,9):
                g.box(0,.374,1.722,w,.193,3.441,INK)
            if i==3 and not old:
                # X1 shows a white notice just right of the yellow entrance sign.
                g.box(-.939,-.106,1.759,.634,.046,1.071,'paper:#dddede')
                g.text('停业',-.939,-.135,2.005,.544,.378,INK)
                g.text('调整',-.939,-.135,1.564,.544,.378,INK)
            if i==2 and not old:
                # The type and discount are legible. The person in the ad is omitted.
                g.box(0,-.103,1.748,w-.383,.105,3.287,'paper:#af282f')
                g.text('全场',-.456,-.178,2.75,1.283,.438,'paper:#f8ede2')
                disc(g,-.576,-.172,1.986,.457,.067,'paper:#efbc37',24)
                g.text('1',-.576,-.211,1.994,.587,.744,'paper:#b4282f')
                g.text('折',-.576,-.197,1.162,.461,.47,'paper:#eee6d2')
                g.box(0,-.189,.441,w-.417,.086,.448,'paper:#f1c542')
                g.box(.626,-.204,1.691,.541,.101,1.764,'paper:#2d3039')
                for side in (-1,1):
                    span(g,(.626+side*.201,2.571),(.626,2.08),-.288,.076,.029,
                         'paper:#e3dace')
                g.box(.626,-.31,2.207,.089,.023,.534,'paper:#8c2531')

def jacket(g,rng,c,detail=True):
    # Three-part tailored outline. Local view faces a garment on its hanger.
    short=rng.uniform(.578,.772)
    for s in (-1,1):
        g.beam((0,0,0),(.201*s,0,-.1),.008,WOOD,6)
        g.beam((.198*s,0,-.1),(.212*s,0,-.123),.008,WOOD,6)
    g.beam((-.218,0,-.119),(.218,0,-.119),.007,WOOD,6)
    g.beam((0,0,0),(0,0,.059),.006,STEEL,6)
    # Closed elliptical cross-sections avoid flat cutouts.
    def section(x,z,w,d):
        return [(x+w*cos(i*pi/4),d*sin(i*pi/4),z) for i in range(8)]
    loft(g,[section(0,-short,.206,.052),section(0,-short*.66,.177,.048),
            section(0,-.193,.201,.068),section(0,-.097,.191,.051),section(0,-.036,.078,.039)],c)
    for s in (-1,1):
        loft(g,[section(.26*s,-.643,.038,.031),section(.231*s,-.366,.048,.036),
                section(.188*s,-.143,.063,.052),section(.18*s,-.093,.039,.041)],c)
        if detail:
            span(g,(.062*s,-.026),(.009*s,-.137),-.047,.038,.038,c)
            span(g,(.065*s,-.389),(.146*s,-.377),-.049,.019,.016,c)
    if detail:
        for j in range(4):
            disc(g,.014,-.073,-.174-j*.107,.009,.008,'plastic:#eee2ca',6)
        g.box(-.079,-.069,-.156,.051,.014,.069,'paper:#ebd8b3')

def rack(g,x,y,angle,rng):
    with g.at(x,y,0,angle):
        for s in (-1,1):
            g.box(s*1.032,0,.049,.074,.622,.071,BLACKAL)
            g.box(s*1.032,0,.758,.062,.047,1.39,BLACKAL)
            for k in (-1,1):
                g.beam((s*1.032-.029,k*.249,.028),(s*1.032+.029,k*.249,.028),.028,BLACK,8)
        g.beam((-1.071,0,1.45),(1.071,0,1.45),.019,STEEL,12)
        for j in range(11):
            c=rng.choice(['fabric:#5b6472','fabric:#403537','fabric:#a37857',
                          'fabric:#a8a091','fabric:#8e3b3c','fabric:#243c45'])
            with g.at((j-5)*.166,0,1.393,1.265):
                jacket(g,rng,c,j in (0,1,9,10))

def clothing(g,old):
    g.group('C3 · 人民商场 · 一层服饰区 · 假设')
    rng=Random(971)
    x,y,a=axis()
    with g.at(x,y,GROUNDFLOOR,a):
        for s in (-1,1):
            g.box(s*8.73,8.083,1.775,.204,13.94,3.497,ECRU)
            g.box(s*8.61,8.606,.095,.097,12.846,.166,BLACKAL)
            g.box(s*8.668,8.634,1.914,.119,12.663,2.666,'wood_z:#936b53')
            for i in range(6):
                g.box(s*8.449,3.191+i*1.976,1.681,.304,.126,3.128,BLACKAL)
            for i in range(5):
                h=.68+i*.439
                g.box(s*8.277,8.122,h,.696,10.027,.048,WOOD)
                g.box(s*8.031,8.122,h-.036,.046,10.017,.014,GLOW)
                for j in range(12):
                    for k in range(rng.randint(2,4)):
                        g.box(s*8.204,3.618+j*.806,h+.058+.071*k,.323,.481,.071,
                              rng.choice(['fabric:#4b3640','fabric:#48516b','fabric:#c2b9a8']))
            for i in range(3):
                rack(g,s*3.238,4.728+i*2.648,-s*.071,rng)
                rack(g,s*6.273,5.285+i*2.666,s*1.393,rng)
            with g.at(s*4.848,1.552):
                g.box(0,.178,.139,2.638,.798,.278,WOOD)
                g.box(0,.178,.293,2.673,.843,.043,BRASS)
                for j in (-1,0,1):
                    g.cyl(j*.78,.217,1.046,.018,1.482,STEEL,8)
                    g.cyl(j*.78,.217,.319,.227,.085,BLACKAL,10)
                    with g.at(j*.78,.217,1.903):
                        jacket(g,rng,['fabric:#6c3b43','fabric:#c3a080','fabric:#3f4e5f'][j],True)
        g.box(0,14.65,1.78,17.444,.202,3.56,'wood_z:#624934')
        for i in range(14):
            for j in range(11):
                g.box((i-6.5)*1.238,1.328+1.254*j,.008,1.234,1.25,.016,
                      'marble:#e0dbd2' if i%3 else 'marble:#ddd6ca')
        for i in range(6):
            x=(i-2.5)*2.865
            g.box(x,8.996,3.374,2.842,13.677,.241,ECRU)
            for j in range(9):
                g.box(x,3.025+j*1.448,3.208,.173,1.282,.093,LIGHT)
        for i in (-1,0,1):
            for y in (3.121,8.34,12.112):
                g.area(5.342*i,y,3.032,4.416,3.417,146,3890)
        g.box(0,12.307,.511,3.919,1.061,.952,WOOD)
        bevel(g,0,12.307,1.033,4.016,1.168,.096,'marble:#f7f4e7',.022)
        g.box(0,11.762,.871,3.843,.024,.029,GLOW)
        g.text('人民商场',0,14.52,2.264,3.445,.752,BRASS)
        for s in (-1,1):
            g.box(s*.842,12.404,1.193,.089,.148,.228,SILL)
            bevel(g,s*.842,12.404,1.389,.561,.119,.373,BLACK,.013)
            g.box(s*.842,12.467,1.389,.537,.013,.342,'screen:#65848c')
GLOW='screen:#f9db94'

def people(g,year):
    old=year=='2017'
    shell(g,old)
    lower_wing(g,old)
    tower(g,old)
    marquee(g,old)
    billboards(g,old)
    frontage(g,old)
    clothing(g,old)


def lower_wing(g,old):
    # The upper storey ends abruptly at the left of X1. The step down to the blue
    # board is observable; its relation to the shop property remains unconfirmed.
    g.group('C3 · 人民商场西邻 · 低层背景 · 推定')
    plan=[(-92.62,49.7),(-62.87,44.467),(-63.242,90.392),(-89.72,90.451)]
    slab(g,plan,16.456,16.537,'stone:#9f988b')
    for i,(p,q) in enumerate(zip(plan,plan[1:]+plan[:1])):
        with frame(g,p,q) as w:
            n=ceil(w/3.896)
            for k in range(n):
                x=w*((k+.5)/n-.5)
                for j in range(4):
                    curtain(g,x,-.19,2.136+j*4.023,w/n-.217,2.614,3,1,BLUEGRAY)
            g.box(0,-.294,16.341,w+.714,.785,.32,LITE)
            g.box(0,-.331,5.294,w+.216,.657,.524,'metal:#834f3a')
            if i or old:continue
            with g.at(w*.171,-.647,0):
                g.box(0,0,12.439,17.816,.412,8.405,AL)
                g.box(0,-.241,12.439,17.394,.086,8.008,'paper:#8fc5d7')
                g.box(0,-.305,9.857,17.397,.028,2.623,'paper:#aec7c8')
                g.text('发展中医事业   守护人民健康',0,-.334,14.407,13.369,.761,'paper:#eef2ee')
                for k,(x,h) in enumerate([(-4.821,2.471),(-1.783,3.469),(1.372,4.61),(4.143,3.351)]):
                    g.box(x,-.334,9.056+h/2,3.106,.027,h,'paper:#a2b4b8')
                    for j in range(round(h/.334)):
                        g.box(x,-.364,9.111+j*.314,2.993,.026,.153,'paper:#4b7689')
                for k in [-1,1]:g.box(k*8.676,-.244,12.489,.111,.164,8.353,STEEL)
                g.box(0,-.256,16.633,17.414,.216,.146,STEEL)
                for k in range(7):
                    g.box((k-3)*2.791,.753,17.023,.11,.116,1.327,SILL)
                g.box(0,.753,17.605,16.919,.131,.093,SILL)

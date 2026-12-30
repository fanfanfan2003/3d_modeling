"""Instrument gate. P02 P05 P06 P26, with G17 for the exposed truss."""
from park_tools import *

EDGE=3.93
PITCH=23.04/88
COLUMNS=(2.425,6.970,11.26)
# The shallow curve changes slope between the three longitudinal purlins.
def roof_z(d):
    return 5.99-.804*d+.055*d*d


def _tile_end(g,x):
    """A ring-patterned cap alternating with a pale, pointed drip tile."""
    p=[(-.083,0),(-.064,.029),(-.032,.048),(0,.054),(.032,.048),(.064,.029),(.083,0),
       (.063,-.029),(.03,-.014),(0,-.009),(-.03,-.014),(-.063,-.029)]
    prism(g,[(x+u,3.782+v) for u,v in p],-3.932,.026,'tile:#585553')
    for i in range(-1,2):
        xx=x+.037*i
        zz=3.803-.012*abs(i)
        outline=[(xx+.013*u,-3.9465,zz+.013*v) for u,v in ring(8)]
        strip(g,outline+outline[:1],.0019,'tile:#736f69',4)
    if x>11.5:
        return
    x+=PITCH/2
    p=[(-.086,.002),(-.035,-.011),(0,-.014),(.035,-.011),(.086,.002),
       (.079,-.035),(.061,-.069),(.034,-.091),(0,-.124),(-.034,-.091),(-.061,-.069),(-.079,-.035)]
    prism(g,[(x+u,3.764+v) for u,v in p],-3.93,.037,'ceramic:#afa498')
    # Raised centre and scalloped border.
    pts=[(x+u*.87,-3.949,3.758+v*.87) for u,v in p]
    strip(g,pts+[pts[0]],.0037,'ceramic:#c9bfb3',4)
    for dz,w in ((3.727,.077),(3.706,.052),(3.684,.033)):
        g.box(x,-3.951,dz,w,.005,.007,'ceramic:#c6b8a9')
    g.box(x,-3.952,3.704,.008,.005,.058,'ceramic:#d2c5b6')


def _half_roof(g,seed):
    rng=Random(seed)
    # Parallel rafters and boards below the concave roof surface.
    for j in range(9):
        a=EDGE*j/9
        b=EDGE*(j+1)/9
        z0,z1=roof_z(a),roof_z(b)
        prism(g,[(-a,z0),(-b,z1),(-b,z1+.073),(-a,z0+.073)],
              0,23.006,'tile:#61554a' if j%3 else 'tile:#564d45',0)
    for i in range(-44,45):
        x=i*PITCH
        pts=[(x,-u,roof_z(u)-.034) for u in (0,.805,1.58,2.31,3.15,3.872)]
        strip(g,pts,.044,'wood_y:#563028' if i%4 else 'wood_y:#603a2d',8)
    g.box(0,-3.857,3.645,22.99,.09,.161,D)
    g.box(0,-3.906,3.693,23,.014,.036,W)
    for i in range(13):
        x=(i-6)*1.78
        g.box(x,-3.91,3.616,.031,.008,.02,'metal:#493b35')
    g.beam((-11.44,-3.15,3.78),(11.44,-3.15,3.78),.122,W,16)
    g.beam((-11.39,-1.58,4.678),(11.39,-1.58,4.678),.116,W,16)
    for x in (-11.5,11.5):
        strip(g,[(x,-t*EDGE/16,roof_z(t*EDGE/16)+.049) for t in range(17)],.074,T,8)

    # 88 circumferential profiles across the pitch, stepped overlaps down the slope.
    profile=[(0,.078),(.029,.074),(.056,.061),(.078,.04),
             (.072,.019),(.093,.007),(.13091,0),(.169,.007),(.19,.019),
             (.184,.04),(.206,.061),(.233,.074),(PITCH,.078)]
    n=len(profile)
    cols=[T,'tile:#2c2928','tile:#34302e','tile:#363333','tile:#323031','tile:#302e30']
    for i in range(88):
        x=(i-44)*PITCH
        for j in range(24):
            a=EDGE*j/24
            b=EDGE*(j+1)/24
            pts=[(x+u,-t,roof_z(t)+.077+v+delta)
                 for t,delta in ((a,0),(b,.014),(b,-.003)) for u,v in profile]
            faces=[(k,k+n,k+n+1,k+1) for k in range(2*n-1) if k!=n-1]
            g.geom(pts,faces,rng.choice(cols))
    for i in range(89):
        _tile_end(g,(i-44)*PITCH)


def roof(g):
    g.group('P3 · 仪门 · 瓦作与屋脊')
    for s in (0,1):
        with g.at(0,0,0,pi*s):
            _half_roof(g,s+71)
    g.beam((-11.47,0,5.815),(11.47,0,5.815),.128,W,20)
    g.box(0,0,6.155,23.06,.405,.34,T)
    g.beam((-11.55,0,6.335),(11.55,0,6.335),.176,'tile:#4c4a4b',20)
    g.box(0,0,6.492,23.105,.356,.068,'tile:#343539')
    g.box(0,0,6.541,23.15,.292,.046,'tile:#515057')
    for i in range(2):
        with g.at(0,0,0,i*pi):
            pts=[(10.61,6.54),(11.47,6.54),(11.43,6.72),(11.53,6.76),(11.32,6.84),
                 (11.49,7.137),(11.394,7.05),(11.265,6.867),(11.07,6.64),(10.97,6.578)]
            prism(g,pts,0,.19,'tile:#3b3a3f')
            for s in (-1,1):
                swirl(g,11.26,s*.102,6.67,.113,'tile:#615e5a',.02)
                strip(g,[(10.43,s*.09,6.55),(10.93,s*.09,6.611),(11.19,s*.09,6.82),
                         (11.39,s*.09,7.03)],.025,T,7)


def _arm(g,x,z,span,d,depth,c):
    # A three-lobed upturned bracket carved out of a single beam.
    half=span/2
    p=[(half,0),(.96*half,-.022),(.88*half,-.036),(.82*half,-.036),
       (.79*half,-.058),(.69*half,-.067),(.61*half,-.068),(.58*half,-.084)]
    poly=[(x+u,z+v) for u,v in p]+[(x-u,z+v) for u,v in reversed(p)]
    prism(g,poly,d,depth,c)


def bracket(g,x,y,post):
    """Outward-facing stack, with socket blocks, shoulder tenons and exposed pins."""
    with g.at(x,y):
        _arm(g,0,3.434,.499,.001,.122,W)
        _arm(g,0,3.565,.727,.001,.107,W)
        for s in (-1,1):
            for xx,z in ((.174,3.459),(.262,3.594)):
                bevel(g,xx*s,0,z,.115,.128,.055,'wood_z:#553126',.007)
                g.box(xx*s,0,z+.029,.119,.131,.012,D)
        if post:
            with g.at(0,-.132,0,pi*.5):
                _arm(g,0,3.594,.887,0,.107,Y)
                bevel(g,-.318,0,3.623,.116,.132,.046,Z)
                bevel(g,-.318,0,3.665,.166,.143,.043,Y)
            g.box(0,-.33,3.682,.092,.64,.069,Y)
            g.box(0,-.655,3.683,.082,.027,.051,Z)
        g.box(0,0,3.474,.09,.11,.126,Z)
        g.beam((-.075,-.035,3.43),(.075,-.035,3.43),.009,'wood:#9f693d',8)


def _truss(g,s):
    x=2.295*s
    # Long and short chords, centre post, a pair of tapered supports.
    g.beam((x,-3.14,3.756),(x,3.14,3.756),.11,Y,18)
    g.beam((x,-1.796,4.652),(x,1.796,4.652),.074,Y,16)
    g.cyl(x,0,2.94,.11,5.88,Z,18,.091)
    for side in (-1,1):
        y=1.58*side
        g.cyl(x,y,4.21,.099,.817,Z,16,.065)
        g.cyl(x,y,3.895,.107,.042,W,14,.098)
        g.box(x,y,3.765,.234,.139,.11,Z)
        g.beam((x-.126,y,3.756),(x+.126,y,3.756),.018,'wood:#7d4831',10)
        # Narrow, irregular wiring visible along the upper edge of the timber.
        strip(g,[(x-s*.046,y*j/4,3.862+.005*sin(j)) for j in range(9)],.007,INK,6)
        g.box(x,y,4.685,.22,.134,.097,Y)
        g.cyl(x,y,4.774,.085,.068,Z,14)
    g.box(x,0,3.748,.261,.214,.142,W)
    g.box(x,0,4.66,.24,.14,.11,W)


def _wall(g,s):
    # Plaster behind the open truss. Keep upper and lower wall seams readable.
    for y in (-1.58,1.58):
        g.box(2.43*s,y,1.376,.27,3.157,2.752,'plaster:#fffdfa')
        g.box(2.431*s,y,3.236,.263,3.157,.96,'plaster:#e6e1da')
    pts=[(-3.15,3.716),(3.15,3.716)]+[
        (t*.315,roof_z(abs(t)*.315)-.01) for t in range(10,-11,-1)]
    prism(g,pts,s*2.435,.266,C,0)
    for z,d,h in ((.15,6.27,.30),(.362,6.31,.146)):
        g.box(11.337*s,0,z,.326,d,h,'plaster:#605d61')
    g.box(11.347*s,0,2.035,.306,6.30,3.2,C)
    pts=[(-3.15,3.635),(3.15,3.635)]+[
        (t*.315,roof_z(abs(t)*.315)+.041) for t in range(10,-11,-1)]
    prism(g,pts,s*11.347,.306,C,0)
    for w in (-1,1):
        for z,dep,h in ((3.375,.073,.077),(3.486,.1,.044),(3.563,.13,.110),(3.698,.196,.160)):
            g.box(11.347*s,(3.15+dep*.5)*w,z,.326,dep,h,C)
        g.box(s*11.347,w*3.411,3.827,.334,.624,.087,C)
        g.box(s*11.347,w*3.39,3.767,.337,.546,.060,'plaster:#dbd5cc')


def structure(g):
    g.group('P3 · 仪门 · 粉墙与梁架')
    for s in (-1,1):
        _wall(g,s)
        _truss(g,s)
    for j in range(2):
        with g.at(0,0,0,j*pi):
            # Rear eaves retain the green backing and amber vertical strips in G19.
            g.box(0,-3.15,3.226,22.36,.16,.252,'wood:#251718')
            g.box(0,-3.15,3.344,22.37,.185,.035,W)
            g.box(0,-3.15,3.116,22.37,.168,.036,W)
            g.box(0,-3.15,3.637,22.53,.134,.077,D)
            for s in (-1,1):
                for i,x in enumerate(COLUMNS):
                    q=s*x
                    lathe(g,q,-3.15,[(.147,0),(.17,.035),(.177,.076),(.17,.118),(.146,.149)],
                          'granite:#b7a18a')
                    g.cyl(q,-3.15,1.777,.131,3.267,Z,24,.12)
                    g.cyl(q,-3.15,3.283,.137,.068,W,24)
                    bracket(g,q,-3.15,True)
                    if i<2:
                        k=COLUMNS[i+1]-x
                        center=s*(x+k*.5)
                        g.box(center,-3.088,3.487,k-.136,.029,.276,'wood:#ada873')
                        for r in range(1,6):
                            for shift in (-.045,.045):
                                g.box(s*(x+k*r/6)+shift,-3.114,3.496,.036,.023,.258,'wood_z:#b28239')
                        for r in range(1,6):
                            bracket(g,s*(x+k*r/6),-3.15,False)
                for r in range(1,3):
                    bracket(g,s*2.425*r/3,-3.15,False)
            bracket(g,0,-3.15,False)
            strip(g,[(-4.18,-3.26,3.35),(-2.56,-3.26,3.35),(-2.397,-3.297,3.34),
                     (-2.31,-3.282,3.26),(-2.3,-3.254,3.103)],.008,INK,6)
    for s in (-1,1):
        for x in (s*6.97,s*11.21):
            g.cyl(x,0,2.975,.108,5.95,Z,16)
        # White paint bands at the outer edges of the passage.
        for i in range(13):
            z=.018+i*.002
            g.box(2.292*s,-2.8+i*.411,z,.003,.12,z,'plaster:#bbb6aa')

def _couplet(g,s):
    # Precisely wrap the painted panel and raised text around the entrance column.
    r=.149
    x=2.425*s
    arc=[(r*sin(.938*(i-10)/10),-r*cos(.938*(i-10)/10)) for i in range(21)]
    arc+=list(reversed([(.883*u,.883*v) for u,v in arc]))
    pts=[(x+u,-3.15+v,z) for z in (.14,2.78) for u,v in arc]
    n=len(arc)
    faces=[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
    for j in range(20):
        faces.extend([(j,n-1-j,n-2-j,j+1),(j+n,j+n+1,2*n-2-j,2*n-1-j)])
    g.geom(pts,faces,'wood_z:#358572')
    text='踐歷東南吳會多秀民允矣地靈人傑' if s>0 else '遠瞻西北奎芒接斗極卓然雲漢天章'
    for i,ch in enumerate(text):
        lettering(g,ch,x,-3.302,2.60-i*.163,.136,.154,'wood_z:#f7eac6',
                  shear=.086,surface=lambda u:r-sqrt(r*r-u*u))
    rng=Random(63)
    for i in range(20):
        z=2.505-i*.048
        for k in range(4):
            x0=.087+rng.uniform(-.004,.004)
            g.box(x+x0*s,-3.274,z-k*.009,.012+rng.uniform(0,.01),.003,.005,
                  'wood:#ebdaac',rng.uniform(-.05,.05))
    g.box(x+.089*s,-3.273,1.524,.024,.005,.028,'wood:#903622')
    for i in range(12):
        x0=rng.uniform(-.092,.092)
        h=rng.uniform(.009,.077)
        g.box(x+x0,-3.151-sqrt(r*r-x0*x0),.14+h*.5,.003,.002,h,'wood_z:#6b5740')


def _board(g,x,y,z,w,h,thick,lean,c):
    profile=[(y+u-lean*dz,z+dz) for u,dz in [(0,-h/2),(thick,-h/2),(thick,h/2),(0,h/2)]]
    prism(g,profile,x,w,c,0)


def _sign(g):
    H=.84
    z=3.31
    y=-3.49
    lean=.32
    _board(g,0,y,z,.64,H,.057,lean,'wood_z:#193b31')
    _board(g,0,y-.004,z,.623,H-.018,.003,lean,'wood_z:#253b32')
    def pt(a,b,d=.012):
        return a,y-lean*b-d,z+b
    for s in (-1,1):
        g.box(s*.22,-3.262,2.871,.046,.21,.048,W)
        g.beam((s*.225,-3.62,3.652),(s*.225,-3.15,3.798),.019,B)
        strip(g,[pt(.314*s,-.408),pt(.314*s,.408)],.004,GOLD)
        strip(g,[pt(-.314,s*.41),pt(.314,s*.41)],.004,GOLD)
        # Continuous cloud-scroll frame, worked in sign coordinates.
        for axis in range(2):
            n=12 if axis else 8
            for i in range(n):
                pts=[]
                span=.067
                a=(i-(n-1)/2)*span
                for j in range(15):
                    t=tau*j/14
                    u=span*(.432+.083*cos(4*t))*cos(t)
                    v=.0246*sin(t)*(1+.225*cos(4*t))
                    du=a+u
                    pts.append(pt(s*(.273+v),du) if axis else pt(du,s*(.372+v)))
                strip(g,pts,.0056,GOLD,5)
                if i%2==0:
                    a+=.012
                    strip(g,[pt(s*.267,a),pt(s*.281,a)] if axis else [pt(a,s*.365),pt(a,s*.381)],.005,GOLD)
    for k,t in enumerate('儀門'):
        a,b,c=pt(0,.169-.338*k)
        lettering(g,t,a,b,c,.347,.34,'bronze:#f3c76f',.008,lean,shear=.064)


def _tablets(g):
    # Body copy is a fresh caption, since only the subject is legible in the images.
    for s in (-1,1):
        with g.at(2.295*s,-1.50,1.875,-s*pi/2):
            bevel(g,0,-.026,0,1.52,.053,.86,'wood:#32251f',.008)
            g.box(0,-.055,0,1.47,.007,.815,'metal:#302c28')
            trim(g,0,-.063,0,1.49,.834,.013,.012,'bronze:#826648')
            trim(g,0,-.063,0,1.433,.78,.003,.008,'bronze:#ab9566')
            if s==1:
                g.text('江苏学政节署仪门',0,-.063,.28,.529,.057,'paper:#edd69c')
                rows=['仪门位于江阴中山公园南部。明、清两代，',
                      '江苏学政驻节江阴。沿南北方向依次布置',
                      '门、院、大堂和后部厅堂。今存的仪门为',
                      '清代建筑，面阔五间。明间为入园通道，',
                      '两侧为次间和稍间。檐下悬挂仪门竖匾，',
                      '明间两侧可见木构梁架。向北可至大堂',
                      '遗址，了解江阴的学政文化。']
            else:
                g.text('A Brief Introduction to Yimen',0,-.063,.28,.946,.044,'paper:#ead6af')
                rows=['Yimen is the ceremonial gate of the former',
                      'Jiangsu provincial education office. Jiangyin',
                      'was the seat of the education commissioner',
                      'during the Ming and Qing dynasties. This',
                      'surviving gate dates from the Qing dynasty.',
                      'Its central passage leads north through the',
                      'park towards the site of the main hall.']
            for k,line in enumerate(rows):
                wid=len(line)*(.0316 if s<0 else .059)
                g.text(line,-.622+wid*.5,-.062,.163-k*.073,wid,.032 if s<0 else .041,'paper:#d7c6ac')
            for x in (-.723,.723):
                for z in (-.391,.391):
                    g.beam((x,-.060,z),(x,-.069,z),.007,B)


def _lantern(g):
    profile=[(.067,-.165),(.124,-.152),(.207,-.131),(.252,-.083),(.275,-.026),
             (.275,.028),(.256,.086),(.21,.134),(.131,.16),(.062,.167)]
    profile=[(r*1.116,z*1.25) for r,z in profile]
    lathe(g,0,0,profile,'fabric:#e02814',32)
    for u,v in ring(16):
        strip(g,[(u*(r+.0015),v*(r+.0015),z) for r,z in profile],.0039,'fabric:#ed5431',5)
    for s in (-1,1):
        g.cyl(0,0,.223*s,.087,.036,B,24)
        g.cyl(0,0,.233*s,.095,.012,GOLD,24)
    for u,v in ring(23):
        g.cyl(.069*u,.069*v,-.321,.007,.174,'fabric:#edb42c',6)
    g.cyl(0,0,.257,.006,.086,B,8)


def signs(g,year):
    g.group('P3 · 仪门 · 柱联与竖匾')
    _sign(g)
    for s in (-1,1):
        _couplet(g,s)
    g.group('P3 · 仪门 · 通道说明牌 · 新撰释文')
    _tablets(g)
    if year!='2017':
        g.group('P3 · 仪门 · P26 临时栏带')
        for j in range(4):
            along=-2.66+1.791*j
            lathe(g,1.99,along,[(.14,0),(.14,.023),(.091,.044),(.032,.049),(.024,.102),
                                (.024,.88),(.038,.896),(.038,.955),(.03,.964)],'steel:#acaba3',18)
            if j<3:
                for z in (.572,.92):
                    g.box(1.99,along+.8955,z,.007,1.775,.035,'fabric:#983e30')
        g.group('P3 · 仪门 · P26 节日悬灯 · 九月未证 · 光顺')
        for x in (-1.54,1.355):
            with g.at(x,-3.864,3.293):
                _lantern(g)

def _lattice(g,w,z0,z1):
    h=z1-z0
    z=(z0+z1)/2
    for s in (-1,1):
        g.box(s*(w/2-.022),0,z,.044,.066,h,Z)
    for pos,t in ((z0+.111,.222),(z1-.068,.136)):
        g.box(0,0,pos,w-.088,.041,t,W)
        for s in (-1,1):
            trim(g,0,s*.025,pos,w-.123,t-.028,.008,.017,'wood:#704535')
    for pos in (z0+.218,z1-.136):
        g.box(0,0,pos,w-.083,.063,.031,D)
    for j in range(1,9):
        x=(j/9-.5)*(w-.089)
        g.box(x,0,z+.04,.016,.028,h-.365,Z)
    for q in (-1,0,1):
        for shift in (-.051,0,.051):
            g.box(0,.008,z+.04+q*(h/2-.302)+shift,w-.089,.019,.012,D)
    for t in (z0+.27,z1-.2):
        g.cyl(-w*.5,0,t,.013,.084,B,9)


def _glass_leaf(g,side,w):
    # Hinge is the local origin. The eastern leaf pivots inward.
    g.box(side*w*.5,0,1.488,w-.009,.012,2.406,GLASS)
    for z in (.291,2.676):
        g.box(side*w*.5,0,z,w,.030,.028,'steel:#908b7a')
        g.box(side*.098,0,z,.185,.047,.069,'steel:#928872')
    for s in (-1,1):
        x=side*(w-.116)
        g.cyl(x,s*.069,1.438,.016,.548,'steel:#c3a671',14)
        for z in (1.218,1.658):
            g.beam((x,0,z),(x,s*.069,z),.011,'steel:#c3a671',10)
            g.beam((x,0,z),(x,s*.019,z),.022,B,12)
        for z in (1.192,1.681):
            g.cyl(x,s*.069,z,.018,.026,B,12)
    for j in range(4):
        g.box(side*w*(j+.5)/4,-.007,1.039,w*.224,.001,.016,'paper:#cac9bb')


def _outer_bay(g,s,front):
    x=s*9.085
    g.box(x,-3.105,.509,4.219,.25,1.018,'plaster:#5f575e')
    g.box(x,-3.155,1.027,4.205,.39,.081,'granite:#baaa98')
    g.box(x,-3.105,1.071,4.181,.21,.05,W)
    g.box(x,-3.121,2.071,4.15,.012,1.954,GLASS)
    # Two pairs of working wooden shutters either side of a glass centre.
    for j in range(5):
        g.box(x+(j-2)*1.01,-3.099,2.081,.046,.075,2.016,Z)
    for a in (-1,1):
        if front:
            angle=.697 if s>0 else .467
            for j in range(2):
                lng=.548
                center=x+a*(1.89-lng*cos(angle)*(j+.5))
                with g.at(center,-3.205-lng*sin(angle)*.5,0,a*angle*(-1)**j):
                    _lattice(g,lng,1.101,3.032)
        else:
            for j in range(3):
                with g.at(x+a*(j+.5)*.674,-3.195):
                    _lattice(g,.672,1.101,3.033)
    g.box(x,-3.096,3.053,4.22,.162,.094,W)


def _entry_bay(g,s):
    x=s*4.695
    bevel(g,x,-3.32,.056,4.264,.618,.112,'granite:#c6b399',.008)
    bevel(g,x,-3.165,.16,4.259,.304,.099,W,.005)
    g.box(x,-3.14,.237,4.257,.302,.078,D)
    for i in range(4):
        g.box(s*(2.636+1.372*i),-3.303,.203,.06,.072,.188,W)
    g.box(s*3.675,-3.117,1.626,2.02,.012,2.704,GLASS)
    for y in (-3.132,-3.102):
        trim(g,s*3.677,y,1.638,2.058,2.738,.037,.031,'metal:#937859')
    for i in (2.627,4.729,6.837):
        g.box(s*i,-3.114,1.663,.112,.176,2.793,Z)
        g.box(s*i,-3.204,1.65,.089,.013,2.746,'wood_z:#644135')
    g.box(x,-3.131,3.012,4.28,.155,.195,W)
    g.box(s*5.789,-3.118,2.814,2.033,.14,.218,D)
    trim(g,s*5.79,-3.199,2.813,1.952,.18,.016,.017,'wood:#86573c')
    with g.at(s*4.799,-3.135):
        _glass_leaf(g,s,.977)
    with g.at(s*6.775,-3.135,0,-s*1.464):
        _glass_leaf(g,-s,.979)
    # Concealed door closer, faceted pivot and jamb hardware.
    g.box(s*6.591,-3.005,2.73,.284,.056,.064,INK)
    g.beam((s*6.598,-3.004,2.71),(s*6.735,-2.849,2.68),.011,INK)
    for z in (.28,2.66):
        g.cyl(s*6.762,-3.14,z,.038,.074,'steel:#9f845e')


def _eastern_sign(g,old):
    # P06: a pitched board over one bay and a horizontal illuminated strip.
    y=-3.482
    z=3.333
    k=.435
    _board(g,4.706,y,z,4.321,.671,.084,k,'wood:#573a2e' if old else 'wood:#472916')
    sign='易居房产' if old else '艺风书房'
    if not old:
        for s in (-1,1):
            _board(g,4.706+s*2.082,y-.004,z,.012,.616,.007,k,B)
            _board(g,4.706,y-.005-k*s*.291,z+s*.291,4.152,.013,.008,k,B)
        # Small cabinet hardware and pivot clips.
        for x in (2.642,6.781):
            for dz in (-.246,.246):
                g.beam((x,y-k*dz,z+dz),(x,y-k*dz-.027,z+dz),.012,B)
    lettering(g,sign,4.706,y-.002,z,3.349 if old else 2.98,.470 if old else .441,
              'bronze:#e4ae49' if old else 'bronze:#ffd486',.052,k)
    if old:
        bevel(g,9.091,-3.271,3.286,4.127,.125,.496,'metal:#312725')
        g.box(9.091,-3.34,3.28,4.01,.014,.388,'metal:#191d24')
        lettering(g,'实践的新篇章！5.招聘房',9.091,-3.351,3.278,3.84,.298,
                  'screen:#abc9eb',0,0,False)
        for j in range(1,17):
            g.box(9.091,-3.352,3.092+j*.021,3.998,.001,.0025,'metal:#28272c')
    else:
        # Do not claim an observed exterior graphic for the reading room.
        g.box(9.082,-3.238,3.174,4.128,.033,.161,'wood:#603e2b')


def _west_sign(g):
    # Unreadable blue-white west sign in P06. Retain brightness and outline only.
    _board(g,-8.983,-3.422,3.324,3.981,.509,.079,.448,'metal:#302a28')
    for s in (-1,1):
        x=-8.985+s*1.026
        _board(g,x,-3.431,3.32,1.653,.035,.008,.448,'screen:#a8b6d8')
        _board(g,-8.985+s*1.854,-3.431,3.32,.016,.372,.008,.448,'screen:#a8b6d8')
    _board(g,-8.985,-3.432,3.32,.246,.24,.008,.448,'screen:#9eaeda')


def _listings(g):
    # Front-lit holder tracks and graphic listing cards. No invented personal details.
    for xx,rows in ((3.675,4),(9.117,3)):
        for i in (-1,1):
            x=xx+.349*i
            for q in (-1,1):
                g.cyl(x+.268*q,-3.041,1.641,.002,.451*rows+.227,'steel:#c2c3ad',5)
            for j in range(rows):
                z=2.279-j*.446
                g.box(x,-3.062,z,.528,.008,.354,'plastic:#d1b076')
                g.box(x,-3.067,z,.503,.002,.335,'paper:#faedc1')
                g.box(x,-3.07,z+.126,.443,.002,.029,'paper:#d2a453')
                for u in (-1,1):
                    g.box(x+.258*u,-3.057,z,.041,.029,.022,B)
                g.box(x-.118,-3.071,z-.041,.179,.003,.181,'paper:#677881')
                for k in range(3):
                    h=.077+.013*((k+j+i)%5)
                    g.box(x-.176+k*.057,-3.073,z-.109+h/2,.046,.001,h,'paper:#ece1cd')
                for k in range(4):
                    w=.142+((k+j)%3)*.027
                    g.box(x+.02+w*.5,-3.072,z+.021-k*.036,w,.001,.009,
                          'paper:#91673e' if k==0 else 'paper:#ab9472')


def _wall_labels(g):
    # Small blue monitoring sign and turquoise leaflet on the end return in P06.
    g.box(11.349,-3.157,2.294,.235,.013,.639,'plastic:#439aa8')
    for j in (-1,1):
        for k in (0,1):
            g.box(11.35+.052*j,-3.166,2.156+k*.202,.087,.004,.171,'paper:#dddacb')
    g.box(11.349,-3.168,2.535,.18,.006,.022,'paper:#f3c773')
    with g.at(11.501,-2.813,2.493,pi/2):
        bevel(g,0,0,0,.639,.026,.28,'metal:#1f4074')
        trim(g,0,-.014,0,.609,.255,.007,.003,'paper:#ecf1ff')
        g.text('监控区域',.087,-.017,0,.359,.08,'paper:#e6ebf6')
        prism(g,[(-.272,-.002),(-.14,.07),(-.128,.031),(-.254,-.038)],-.017,.004,'paper:#f6f5ef')
        g.box(-.194,-.017,-.053,.013,.005,.072,'paper:#f1ede7')
        g.box(-.16,-.017,-.082,.072,.005,.011,'paper:#f1ede7')


def storefront(g,year):
    old=year=='2017'
    g.group('P3 · 仪门 · 外墙木窗与临街双门')
    for s in (1,-1):
        _entry_bay(g,s)
        _outer_bay(g,s,True)
    _wall_labels(g)
    if old:
        _listings(g)
    g.group('P3 · 西翼 · 店招轮廓 · 未辨字')
    _west_sign(g)
    g.group('P3 · 东翼 · 易居房产门头' if old else 'P3 · 东翼 · 书房门头 · 假设')
    _eastern_sign(g,old)
    g.group('P3 · 仪门 · 北向窗墙 · 推断')
    with g.at(0,0,0,pi):
        for s in (-1,1):
            _outer_bay(g,s,False)
            g.box(s*4.701,-3.09,1.54,4.303,.217,3.08,C)
            for offset in (-.78,.78):
                g.box(s*4.711+offset,-3.215,1.774,1.219,.048,1.484,D)
                trim(g,s*4.711+offset,-3.253,1.774,1.193,1.46,.051,.053,Z)
                g.box(s*4.711+offset,-3.248,1.774,1.102,.029,1.351,'wood:#8b7262')
                for i in (-2,-1,0,1,2):
                    g.box(s*4.711+offset+i*.19,-3.27,1.774,.023,.025,1.36,W)
                for z in (1.153,1.21,1.73,1.812,2.322,2.386):
                    g.box(s*4.711+offset,-3.268,z,1.097,.019,.013,D)


def monument(g):
    g.group('P3 · 仪门 · 绿字文保碑')
    txt=['江阴市文物保护单位','江苏学政节署仪门','时代  清代',
         '江阴市人民政府一九九二年九月公布','江阴市人民政府二〇〇八年八月立']
    with g.at(10.92,-4.218):
        for z,w,d,h,c in [(.056,1.55,.716,.112,'#bc9e81'),(.297,1.37,.542,.37,'#c5a98a'),
                          (.519,1.526,.71,.074,'#c9ac8b'),(.984,1.314,.257,.854,'#c2a07c')]:
            bevel(g,0,0,z,w,d,h,'granite:'+c,.012)
        for j,(z,w,h) in enumerate([(1.258,.895,.083),(1.056,1.107,.114),(.867,.338,.059),
                                    (.777,.834,.045),(.696,.813,.046)]):
            lettering(g,txt[j],0,-.1297,z,w,h,'paint:#13805f',bold=j==1)
        g.box(-.039,-.13,.87,.005,.002,.006,'paint:#13805f')
        g.box(-.039,-.13,.855,.005,.002,.006,'paint:#13805f')


def gate(g,year):
    structure(g)
    roof(g)
    signs(g,year)
    storefront(g,year)
    monument(g)

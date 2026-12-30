"""Street furniture. Faces and sections have metric clearance, not painted strips."""
from math import sin,cos,pi,tau,hypot,atan2
from random import Random
from park_tools import lathe,loft,bevel
from mall_layout import wells,xy,LEVEL,CAMPHOR,SEATS

BLACK='metal:#222927'
BRACE='metal:#343737'
FOOT='metal:#3a3e3c'
NUT='steel:#948978'
SOIL='soil:#524331'
LEAVES=['leaf:#364d16','leaf:#365022','leaf:#728333','leaf:#506b23','leaf:#607e37']
WALNUT=['#8c5137','#87462a','#a15d37','#975738','#96512f','#8e5131','#804026','#945136']
CEDAR=['#9f6747','#a36945','#a46846','#9b5a36','#955430','#925735','#b66f49']


def fastener(g,x,y,z,rnd):
    # Recessed steel heads and a screwdriver slot. The darker well is 0.8 mm deep.
    g.cyl(x,y,z+.00024,.0073,.00057,'metal:#4e3830',10)
    g.cyl(x,y,z+.00082,.0058,.0011,NUT,10,.0051)
    g.box(x,y,z+.00142,.007,.00124,.00037,'metal:#44362f',rnd.uniform(0,pi))


def miter(g, half, distance, width, z, depth, c):
    # Cut at 45 degrees so neighbouring boards meet at the corner without overlaps.
    rows = []
    for bevel,h in ((.0029,z-depth),(0,z-depth+.0035),(0,z-.0045),(.0038,z)):
        inside = distance-width*.5+bevel
        outside = distance+width*.5-bevel
        row = []
        for r,sign in ((outside,-1),(outside,1),(inside,1),(inside,-1)):
            end = r-(distance-half)-bevel
            row.append((sign*end,-r,h))
        rows.append(row)
    loft(g,rows,c)


def tuft(g,x,y,z,rnd,r=.114,lighter=False):
    for _ in range(6):
        a=rnd.uniform(0,tau)
        f=rnd.uniform(.37,1.)*r
        u,v=f*cos(a),f*sin(a)
        w=rnd.uniform(.0041,.014)
        p=x+u*.135,y+v*.135,z
        h=rnd.uniform(.49,1.38)*r
        q=x+u*.358,y+v*.358,z+h*.786
        e=x+u,y+v,z+h*rnd.uniform(.42,1.11)
        side=(-sin(a)*w,cos(a)*w)
        g.geom([p,(q[0]-side[0],q[1]-side[1],q[2]),e,
                  (q[0]+side[0],q[1]+side[1],q[2]),(q[0],q[1],q[2]+.014)],
                [(0,1,4),(1,2,4),(2,3,4),(0,4,3)],rnd.choice(LEAVES[2:] if lighter else LEAVES))


def leg(g,x,y,height,rnd):
    # Folded steel angle, cross-member, bent footplate and two anchors.
    w=.063
    g.box(x,y,.009,.153,.364,.018,FOOT)
    for i in (-1,1):
        for j in (-1,1):
            g.cyl(x+.054*i,y+.153*j,.021,.011,.007,'metal:#292920',10)
            g.cyl(x+.054*i,y+.153*j,.028,.0085,.009,NUT,6)
        g.box(x,y+.117*i,height*.487,w,.046,height*.95,BLACK)
        g.box(x,y+.117*i,.049,w+.008,.055,.047,FOOT)
        g.beam((x,y+.11*i,height*.567),(x,y+.192*i,height-.029),.0131,BRACE,6)
    g.box(x,y,height-.024,.085,.421,.048,BLACK)


def tree_square(g,rnd,r,year,detail,index):
    old=year=='2017'
    g.group('M3 · 树池 · 洗石围边与栽植')
    w=r-.258
    g.box(0,0,.076,2*w,2*w,.148,SOIL)
    for k in range(4):
        with g.at(0,0,0,k*pi/2):
            color = 'granite:'+rnd.choice(['#726557','#817566','#766d61','#726657'])
            miter(g,w-.046,w-.04,.077,.221,.219,color)
            # Weathered top coping, separate joint.
            miter(g,w-.039,w-.035,.094,.235,.014,'granite:#9b8874')
            for j in range(5):
                g.box(((j+.5)/5-.5)*2*(w-.08),-w+.004,.179,.008,.005,.032,'stone:#5f5343')
    # Soft growth, darker soil around the stem. No opaque green cuboid.
    for i in range(210 if detail else 76):
        u,v=rnd.uniform(-w+.112,w-.112),rnd.uniform(-w+.112,w-.112)
        if hypot(u,v)>.307:
            tuft(g,u,v,.148,rnd,rnd.uniform(.077,.184),i%9==0)
    if old and not index in ('44','68','387','16080','16081','16082'):
        return
    g.group('M3 · 树池 · 双角钢框和膨胀螺栓')
    for i in range(4):
        with g.at(0,0,0,i*pi*.5):
            for j in (-1,1):
                g.box(0,-r+j*.146,.315,r*2-.41,.055,.105,BLACK)
                g.box(0,-r+j*.146,.372,r*2-.41,.035,.011,FOOT)
            for x in (-r+.387,r-.387):
                leg(g,x,-r,.406,rnd)
            if r>1.8:
                leg(g,0,-r,.406,rnd)
    g.group('M3 · 树池 · 拼角木板与沉头钉')
    for i in range(4):
        with g.at(0,0,0,i*pi*.5):
            spec = ('wood_s' if i%2==0 else 'wood_t')+':'
            for j in range(6):
                y = r+(j-2.5)*.08
                miter(g,y-.0048,y,.072,.455,.049,spec+rnd.choice(WALNUT))
                for sign in (-1,1):
                    u=sign*(r-.386)
                    if detail:
                        fastener(g,u,-y,.455,rnd)
                    else:
                        g.cyl(u,-y,.4557,.0062,.0012,NUT,8)
                if detail:
                    # Slim longitudinal checks. Each one follows a single board.
                    for k in range(rnd.randrange(0,4)):
                        x=rnd.uniform(-y+.144,y-.144)
                        yy=-y+rnd.uniform(-.023,.023)
                        l=rnd.uniform(.019,.148)
                        g.face([(x-.014,yy+.0004,.45516),(x,yy-.00126,.45516),
                                (x+l,yy+.002,.45516),(x,yy+.0009,.45516)],spec+'#663822')


def circular(g,year):
    old=year=='2017'
    rand=Random(9273)
    g.group('M3 · 西口 · 香樟围池')
    lathe(g,0,0,[(2.685,-.004),(2.664,.052),(2.654,.288),(2.677,.33),(2.677,.363),
                  (2.555,.363),(2.51,.343)],'granite:#79695a',96)
    g.cyl(0,0,.356,2.54,.026,SOIL,96)
    for k in range(360):
        a=k*PHI
        r=rand.uniform(.72,2.49)
        tuft(g,r*cos(a),r*sin(a),.361,rand,.141)
    sectors=40
    delta=tau/sectors
    for i in range(sectors):
        if not old and i%10 in (0,1):
            continue
        with g.at(0,0,0,i*delta):
            g.group('M3 · 西口 · 香樟围凳')
            for k in range(6):
                mid=2.952+(k-2.5)*.08
                inside=mid-.036
                outside=mid+.036
                a=delta/2-.00151
                rows=[]
                for bevelled,z in ((.002,.403),(0,.41),(0,.451),(.003,.455)):
                    rows.append([(r*sin(t),-r*cos(t),z) for t,r in
                                  ((-a,outside-bevelled),(a,outside-bevelled),
                                   (a,inside+bevelled),(-a,inside+bevelled))])
                loft(g,rows,'wood:'+rand.choice(CEDAR if old else WALNUT))
                for sign in (-1,1):
                    g.cyl(.176*sign,-mid,.4553,.0067,.0013,NUT,8)
            for r in (2.837,3.086):
                g.box(0,-r,.361,.449,.048,.078,BLACK)
            leg(g,.163,-2.944,.403,rand)


PHI=pi*(3.-5.**.5)


def wave(g,rnd,span=2.49,top=1.017):
    # Hollow, bent rib section. Arc length is re-sampled so the wood gaps stay equal
    # from the seat deck, across the back, and down the opposite side.
    from scipy.interpolate import PchipInterpolator
    import numpy as np
    half=np.array([[-.674,.274],[-.687,.362],[-.658,.419],[-.549,.447],[-.367,.441],
                   [-.274,.455],[-.199,.504],[-.147,.612],[-.136,.746],[-.149,.881],
                   [-.126,.954],[-.067,1.001],[0,1.017]])
    points=np.vstack([half,half[-2::-1]*(-1,1)])
    points[:,1]*=top/1.017
    dist=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(points,axis=0),axis=1))]
    curve=PchipInterpolator(dist,points,axis=0)
    t=np.linspace(0,dist[-1],41)
    rail=curve(t)
    delta=curve.derivative()(t)
    normals=np.stack([-delta[:,1],delta[:,0]],axis=1)
    normals/=np.linalg.norm(normals,axis=1,keepdims=True)
    supporting=np.array([-span*.5+.118,span*.5-.118])
    for i,(pos,dv,n) in enumerate(zip(rail,delta,normals)):
        theta=atan2(dv[1],dv[0])
        y,z=pos
        # Rotate a chamfered extrusion around its horizontal axis.
        w=.5*dist[-1]/40.-.00386
        v=dv/np.linalg.norm(dv)
        profile=[(-w+.004,-.018),(w-.004,-.018),(w,-.014),(w,.014),
                 (w-.004,.018),(-w+.004,.018),(-w,.014),(-w,-.014)]
        edges = [[(x,*(pos+a*v+b*n)) for a,b in profile] for x in (-span*.5,span*.5)]
        loft(g,edges,'wood_s:'+rnd.choice(CEDAR))
        for x in supporting:
            u=pos+n*.018
            g.beam((x,*u),(x,*(u+.0018*n)),.0061,NUT,8)
    off=rail-normals*.035
    for x in supporting:
        for p,q in zip(off,off[1:]):
            g.beam((x,*p),(x,*q),.021,BLACK,8)
        for i in (-1,1):
            g.box(x,i*.328,.213,.068,.075,.354,BRACE)
            g.box(x,i*.328,.029,.131,.151,.058,BLACK)
            g.beam((x,i*.334,.189),(x,i*.531,.391),.024,BLACK,9)
        g.box(x,0,.323,.061,1.167,.075,BLACK)
    for y in (-.405,.405):
        g.box(0,y,.334,span-.16,.054,.073,BLACK)


def seats(g,year):
    for i,(x,y,a,r,key,h) in enumerate(wells(year)):
        with g.at(x,y,LEVEL,a):
            tree_square(g,Random(1001+i),r,year,x<202,key)
    with g.at(*CAMPHOR,LEVEL):
        circular(g,year)
    if year=='2025':
        g.group('M3 · 双面木条凳 · 水滴状空心靠背')
        for i,d in enumerate(SEATS):
            x,y,a=xy(d)
            with g.at(x,y,LEVEL,a):
                wave(g,Random(511+i))

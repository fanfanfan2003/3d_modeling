"""Granite portal and the paved approach. Coordinates relative to the stone gate."""
from park_tools import *

SAND='granite:#887364'
RUST='granite:#856f5f'
LIGHT='granite:#a89887'
PAVER=['stone:#bdb8ac','stone:#b9b3a8','stone:#b8b6ae','stone:#c3bdb2','stone:#c1bbb0']
DARK=['stone:#77746f','stone:#77726b','stone:#89847d','stone:#666360','stone:#706b63']
RED=['brick:#ae735c','brick:#af705e','brick:#b3745f','brick:#b37e68','brick:#985d4d','brick:#9e6354']
GREEN='metal:#214c3e'


def _clip(poly,axis,c,sgn):
    out=[]
    if not poly:
        return out
    b=poly[-1]
    for a in poly:
        if (a[axis]-c)*(b[axis]-c)<0:
            t=(c-b[axis])/(a[axis]-b[axis])
            out.append(tuple(u+t*(v-u) for u,v in zip(b,a)))
        if sgn*(a[axis]-c)>=0:
            out.append(a)
        b=a
    return out


def _tile(g,pts,z,c):
    if len(pts)<3:
        return
    # Chamfered boundary over the common bedding surface.
    x=sum(p[0] for p in pts)/len(pts)
    y=sum(p[1] for p in pts)/len(pts)
    pts2=[]
    for a,b in pts:
        r=max(.005,hypot(a-x,b-y))
        pts2.append((a+(x-a)*.003/r,b+(y-b)*.003/r,z))
    n=len(pts)
    g.geom([(a,b,z-.004) for a,b in pts]+pts2,
           [(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]+[range(n,2*n)],c)


def _grid(g,rng,x0,x1,y0,y1,n,m,z,colors=PAVER):
    w=(x1-x0)/n
    h=(y1-y0)/m
    for i in range(n):
        for j in range(m):
            x=x0+i*w+.002
            y=y0+j*h+.002
            _tile(g,[(x,y),(x+w-.004,y),(x+w-.004,y+h-.004),(x,y+h-.004)],
                  z+rng.uniform(-.0004,.0004),rng.choice(colors))


def _diagonal(g,rng,x0,x1,y0,y1,z):
    # Two opposing 45-degree courses, each trimmed against the central straight slabs.
    c=sqrt(.5)
    for i in range(-3,4+int((x1-x0+y1-y0)/.8485)):
        for j in range(-4-int((x1-x0)/.4242),5+int((y1-y0)/.4242)):
            x=x0+.3+(i+.5*(j%2))*.6*c-j*.30*c
            y=y0+(i+.5*(j%2))*.60*c+j*.30*c
            if not x0-.34<x<x1+.34 or not y0-.34<y<y1+.34:
                continue
            pts=[(x+c*(u-v),y+c*(u+v)) for u,v in
                 [(-.297,-.147),(.297,-.147),(.297,.147),(-.297,.147)]]
            for axis,k,s in [(0,x0,1),(0,x1,-1),(1,y0,1),(1,y1,-1)]:
                pts=_clip(pts,axis,k,s)
            if x1<0:
                pts=[(x0+x1-u,v) for u,v in pts[::-1]]
            _tile(g,pts,z,rng.choice(PAVER))


def _herringbone(g,x0,x1,y0,y1,z,rng):
    for i in range(-1,round((x1-x0)*10)+1):
        for j in range(-1,round((y1-y0)*10)+1):
            mode=(i-j)%4
            if mode not in (0,3):
                continue
            a=max(x0,x0+.1*i)+.002
            b=min(x1,x0+.1*i+(.20 if mode==0 else .10))-.002
            p=max(y0,y0+.1*j)+.002
            q=min(y1,y0+.1*j+(.10 if mode==0 else .20))-.002
            if q<=p or b<=a:
                continue
            _tile(g,[(a,p),(b,p),(b,q),(a,q)],z+rng.uniform(-.00055,.00055),rng.choice(RED))


def _steps(g,w,dz,n,depth):
    for j in range(n):
        z=dz*(n-j)/n
        for i in range(6):
            bevel(g,w*((i+.5)/6-.5),-depth*(j+.5),z/2,w/6-.003,depth-.001,z,
                  'granite:#b2ab9e' if i%2 else 'granite:#aca597',.007)
            for p in (.032,.044,.056):
                g.box(w*((i+.5)/6-.5),-depth*(j+1)+p,z+.0004,w/6-.024,.003,.001,
                      'granite:#756e66')
    for s in (-1,1):
        prism(g,[(0,dz),(-depth*n,.035),(-depth*n,0),(0,0)],(w/2+.154)*s,.305,LIGHT,0)


def paving(g,D,H):
    g.group('P3 · 南广场 · 台阶和石板铺地')
    rng=Random(610)
    y=D-12.18
    k=D-6.18
    end=D+4.13
    g.box(0,(end-.85)*.5,(H-.005)/2,20.98,end+.85,H-.005,'stone:#514b43')
    _grid(g,rng,-10.49,10.49,-.85,y,21,max(3,round(y+.85)),H,DARK)
    _grid(g,rng,-.49,.49,y,end,1,16,H)
    _grid(g,rng,-7.53,7.53,-6.22,-2.056,14,4,.011,['stone:#837e77','stone:#8a847b','stone:#877f74'])
    g.box(0,-4.128,.003,15.061,4.162,.007,'stone:#676057')
    with g.at(0,-.85):
        _steps(g,5.68,H,3,.402)
    with g.at(0,end,0,pi):
        _steps(g,17.981,H,3,.453)
    for sign in (-1,1):
        g.box(sign*13.493,(D-.99),(H-.004)/2,6.01,10.24,H-.004,'stone:#817768')
        _grid(g,rng,*sorted([sign*u for u in (3.62,10.49)]),k,end,8,13,H)
        _grid(g,rng,*sorted([sign*u for u in (10.49,16.498)]),D-6.11,end,8,13,H)
        _grid(g,rng,*sorted([sign*u for u in (3.37,3.62)]),y,k,1,7,H)
        if sign<0:
            _grid(g,rng,-10.49,-10.16,y,k,1,7,H)
        _grid(g,rng,*sorted([sign*u for u in (3.62,10.16)]),y,y+.16,7,1,H)
        _grid(g,rng,*sorted([sign*u for u in (3.62,10.16)]),k-.16,k,7,1,H)
        x=sign*10.493
        height=D-5.26 if sign<0 else y+.85
        for j in range(3):
            top=H*(3-j)/3
            g.box(x+sign*(.188+.376*j),height/2-.85,top/2,.376,height,top,LIGHT)
        g.box(sign*7.969,-1.385,.004,4.936,1.068,.009,'stone:#89847b')
        _grid(g,rng,*sorted([sign*u for u in (3.147,5.499)]),-2.055,-.85,2,1,.011)
        _grid(g,rng,*sorted([sign*u for u in (5.5,10.436)]),-1.919,-.85,5,1,.013)
        for along in (D-10.94,D-5.244):
            lampbase(g,sign*5.728,along,H)
        for along in [D+6.33+i*3.184 for i in range(11)]:
            if 38.6<along<55.9:
                bevel(g,sign*14.1,along,.016,3.071,2.787,.031,'stone:#a39e92')
    # P06 shows the red path continuing laterally to the photographer's feet.
    # P06 excludes the former V2 proxy tree at district coordinates (73, 3).
    g.box(16.453,(y+k+.07)/2,(H-.004)/2,11.919,k+.07-y,H-.004,'stone:#796855')
    g.box(19.454,D-.99,(H-.004)/2,5.907,10.24,H-.004,'stone:#786756')
    _grid(g,rng,10.16,22.412,y,y+.16,12,1,H)
    _grid(g,rng,10.16,22.412,k-.16,k,12,1,H)
    _grid(g,rng,16.498,22.412,k,end,6,13,H)
    for j in range(3):
        lower=H*(3-j)/3
        bevel(g,15.009,y-.166-j*.334,lower/2,9.012,.333,lower,G)
        bevel(g,22.581+.336*j,(end+y)/2,lower/2,.334,end-y,lower,G)
    for along in (-11.1,-8.62,-6.12,-1.08,1.47,3.97):
        lampbase(g,0,D+along,H)
    for s in (-1,1):
        _diagonal(g,rng,*sorted([s*u for u in (.49,3.37)]),y,end,H)
        _grid(g,rng,*sorted([s*u for u in (3.37,3.62)]),k,end,1,11,H)
    g.group('P3 · 南广场 · 红砖人字拼')
    for s in (-1,1):
        _herringbone(g,*sorted([s*u for u in (3.62,10.16 if s<0 else 22.412)]),y+.16,k-.16,H,rng)
    g.group('P3 · 南广场 · 园内通道')
    # Narrow board outlines indicate the former gates only, never a standing reconstruction.
    for loc,w,d,z in ((1.889,5.04,1.631,H),(46.,6.,2.85,.019)):
        for sign in (-1,1):
            g.box(0,loc+sign*d/2,z+.003,w,.068,.005,'granite:#8c8074')
            g.box(sign*w/2,loc,z+.003,.068,d,.005,'granite:#8c8074')
    y0=end+1.36
    g.box(0,(y0+55)*.5,.005,6.453,55-y0,.009,'stone:#686258')
    _grid(g,rng,-.49,.49,y0,55,1,round(55-y0),.014)
    for s in (-1,1):
        _diagonal(g,rng,*sorted([s*u for u in (.49,3.22)]),y0,55,.014)
    for i in range(int((55-y0)/3.9)):
        lampbase(g,0,y0+2+3.9*i,.014)

def _rock(g,x,y,z,w,d,h,seed):
    """Chipped face set off against a precisely set, polished margin."""
    rng=Random(seed)
    g.box(x,y,z,w,d-.016,h,'granite:#806652')
    m=max(3,int(w*15))
    n=max(4,int(h*14))
    for s in (-1,1):
        row=[]
        for i in range(n+1):
            prev,row=row,[]
            for j in range(m+1):
                u=(j+rng.uniform(-.35,.35)*(j not in (0,m)))/m
                v=(i+rng.uniform(-.32,.32)*(i not in (0,n)))/n
                amp=rng.uniform(.004,.051) if 0<i<n and 0<j<m else -.005
                row.append((x+w*(u-.5),y+s*(d/2+amp),z+h*(v-.5)))
                if i and j:
                    a,b,c,e=prev[j-1],prev[j],row[j],row[j-1]
                    color=rng.choice(['granite:#846959','granite:#8b7062','granite:#7b6255'])
                    g.face([a,b,c] if s<0 else [a,c,b],color)
                    g.face([c,e,a] if s<0 else [c,a,e],color)


def _slot_cap(g):
    # The crossed web remains visible inside both open bands.
    for z in (6.908,7.189):
        bevel(g,0,0,z,.31,.943,.172,SAND)
        bevel(g,0,0,z,.94,.311,.17,SAND)
        bevel(g,0,0,z+.139,.953,.956,.131,SAND,.006)


def _rough_cast(g,sections,c,seed=41,n=14,rough=.019):
    # Cross-sections are given as x,y,z and two semi-axes.
    rng=Random(seed)
    rings=[]
    for x,y,z,u,v in sections:
        pts=[]
        for a,b in ring(n):
            m=rng.uniform(1-rough,1+rough)
            pts.append((x+a*u*m,y+b*v*m,z))
        rings.append(pts)
    loft(g,rings,c)


def _lion(g,s):
    dark='stone:#533617'
    body='stone:#654329'
    hair='stone:#86633a'
    bevel(g,0,0,.085,.911,1.432,.166,body,.024)
    _rough_cast(g,[(0,.217,.16,.416,.453),(0,.21,.265,.431,.412),
                   (0,.249,.518,.404,.415),(0,.11,.895,.397,.453),
                   (0,-.096,1.131,.421,.451),(0,-.182,1.362,.399,.432),
                   (0,-.196,1.562,.365,.373),(0,-.189,1.73,.328,.347)],body)
    for j in (-1,1):
        _rough_cast(g,[(.287*j,.313,.162,.165,.329),(.294*j,.305,.238,.181,.334),
                       (.307*j,.293,.411,.157,.297),(.305*j,.198,.665,.144,.236),
                       (.304*j,.117,.779,.106,.127)],body,seed=42+j)
        _rough_cast(g,[(.31*j,-.527,.159,.113,.157),(.311*j,-.52,.251,.123,.162),
                       (.329*j,-.476,.421,.103,.127),(.334*j,-.463,.649,.102,.123),
                       (.302*j,-.438,.861,.129,.148),(.298*j,-.379,.947,.15,.154),
                       (.268*j,-.316,1.248,.133,.165)],body,seed=36+j)
        for i in range(3):
            g.ball(.299*j+(i-1)*.067,-.64,.217,.044,.061,.064,hair,8)
        with g.at(.43*j,-.466,.606,j*pi/2):
            for i in range(3):
                swirl(g,-.033,-.012,-.26+i*.153,.079,hair,.015,mirror=j)
        with g.at(.450*j,.195,.49,j*pi/2):
            swirl(g,.027,-.018,.016,.166,hair,.014)
    # Collar, rosettes, tassels and a hanging carved bell.
    for j in range(17):
        a=(j-8)*.171
        x=.398*sin(a)
        y=-.176-.422*cos(a)
        z=1.44-.306*cos(a)
        g.ball(x,y,z,.058,.047,.062,hair,9)
        g.ball(x,y-.013,z-.129,.041,.055,.043,hair,8)
    g.ball(0,-.611,1.096,.12,.066,.113,hair,10)
    g.beam((0,-.659,1.113),(0,-.659,.942),.041,dark)
    g.cyl(0,-.656,.941,.076,.041,hair,12,.048)
    swirl(g,0,-.671,1.1,.081,dark,.01)
    with g.at(-s*.061,-.201,1.792,-s*.538):
        _rough_cast(g,[(0,.022,-.347,.267,.286),(0,0,-.203,.362,.352),
                       (0,.028,-.074,.416,.397),(0,.018,.114,.422,.378),
                       (0,.055,.253,.361,.318),(0,.071,.356,.288,.246),
                       (0,.072,.398,.155,.166)],body)
        # Mane follows a tilted arch behind the brow.
        for i in range(13):
            a=(i-6)*.339
            xx=.389*sin(a)
            zz=.356*cos(a)+.009
            g.ball(xx,.066,zz,.106,.186,.116,body,10)
            g.ball(xx,-.072,zz,.094,.098,.093,hair,9)
            swirl(g,xx,-.159,zz,.072,dark,.01,1 if i%2 else -1)
        g.ball(0,-.36,-.143,.263,.17,.073,hair,12)
        g.ball(0,-.385,-.085,.279,.153,.049,'stone:#4d3828',14)
        g.ball(0,-.376,-.02,.27,.184,.073,body,12)
        g.ball(0,-.492,.031,.121,.09,.064,hair,12)
        for t in (-1,1):
            g.ball(t*.323,-.047,.207,.116,.089,.129,hair,10)
            g.ball(t*.316,-.128,.224,.067,.018,.067,dark,8)
            g.ball(t*.21,-.269,.115,.112,.086,.081,dark,12)
            g.ball(t*.204,-.34,.121,.075,.059,.063,hair,11)
            g.ball(t*.193,-.396,.123,.029,.016,.029,dark,10)
            g.ball(t*.196,-.383,-.025,.138,.079,.1,hair,10)
            strip(g,[(t*.075,-.382,.151),(t*.182,-.37,.219),
                     (t*.252,-.329,.219),(t*.327,-.242,.159)],.033,hair,8)
            g.ball(t*.052,-.566,.05,.026,.012,.016,dark,8)
            g.cyl(t*.154,-.487,-.078,.017,.087,hair,8,.031)
            for i in range(3):
                yy=-.432-i*.021
                strip(g,[(t*.087,yy-.079,.032-i*.013),(t*.197,yy,-.011-i*.021),
                         (t*.29,-.376,.059-i*.028),(t*.351,-.246,.013-i*.034)],.011,hair,7)
            for i in range(2):
                with g.at(t*.346,.002,-.103-i*.083,t*1.223):
                    swirl(g,.082,-.045,0,.119,hair,.016)
    strip(g,[(0,.52,.497),(0,.66,.819),(.134,.6,.966),(.223,.459,1.044)],.076,body)
    g.ball(.213,.444,1.019,.091,.101,.173,hair,11)


def portal(g,H):
    g.group('P3 · 天开文运 · 毛面单跨石坊')
    # The projecting beam pieces are separate from the piers. Polished fascia in the middle.
    bevel(g,0,0,5.532,4.332,.749,.992,SAND,.014)
    for s in (-1,1):
        x=s*3.547
        bevel(g,x,0,H+.169,1.522,1.613,.338,LIGHT,.013)
        _rock(g,x,0,(2.212+H+.338)/2,1.24,1.32,2.212-H-.338,s*56)
        bevel(g,x,0,4.502,1.008,.992,4.58,SAND,.014)
        bevel(g,x,0,6.767,.964,.969,.144,SAND,.009)
        with g.at(x,0):
            _slot_cap(g)
        for j in (-1,1):
            q=2.603 if j<0 else 4.476
            _rock(g,s*q,0,5.534,.882,.819,.993,27*s+j)
            bevel(g,x+j*.399,-.539,4.388,.102,.124,4.356,SAND,.005)
        g.box(x,-.553,6.494,.894,.152,.139,SAND)
        trim(g,x,-.504,4.363,.732,4.223,.026,.044,'granite:#946e51')
        g.box(x,-.5,4.364,.69,.01,4.182,'granite:#866e5c')
        # Only the portion readable in P09 is lettered.
        a='文章有神浩氣貫大江' if s>0 else '風雨不動'
        for i,ch in enumerate(a):
            lettering(g,ch,x,-.508,6.135-i*.369,.298,.286,'bronze:#d39a40',.009,shear=.04)
        for i in range(len(a),11):
            for j in (-1,1):
                g.box(x+j*.053,-.512,6.135-i*.369,j*.014+.031,.009,.106+j*.035,GOLD,j*.31)
        g.box(x-.196*s,-.515,4.219,.056,.017,.072,'granite:#954d39')
    for s in (-1,1):
        with g.at(0,0,0,0 if s<0 else pi):
            trim(g,0,-.398,5.535,4.319,.936,.076,.067,LIGHT)
            trim(g,0,-.405,5.535,4.153,.767,.013,.072,'granite:#a17e62')
            if s<0:
                lettering(g,'運文開天',0,-.384,5.533,3.59,.642,'bronze:#ce9443',.028,shear=.066)
    g.group('P3 · 天开文运 · 双狮 · 圆雕')
    for s in (-1,1):
        x=s*4.635
        y=-2.869
        bevel(g,x,y,.167,1.208,1.588,.334,'granite:#999083',.008)
        bevel(g,x,y,.352,1.227,1.606,.039,LIGHT,.008)
        with g.at(x,y,.37):
            _lion(g,s)
        lampbase(g,x,y-1.386,.011)

def _ground_curl(g,x,y,z,r=.071):
    pts=[]
    for i in range(12):
        a=i*.651
        b=(1-i/13)*r
        pts.append((x+b*cos(a),y+b*sin(a),z))
    strip(g,pts,.009,'bronze:#ab875b',4)


def relief(g):
    g.group('P3 · 南广场 · 东钟西鼓地面浮雕')
    dark='bronze:#564739'
    high='bronze:#ad895e'
    for s in (-1,1):
        with g.at(s*22,2):
            g.box(0,0,.024,3.512,3.512,.046,'stone:#948b81')
            bevel(g,0,0,.069,3.065,3.065,.044,'bronze:#7c6950')
            for j in range(4):
                with g.at(0,0,0,j*pi/2):
                    for y in (-1.464,-1.257):
                        g.box(0,y,.095,2.51,.012,.019,high)
                    g.cyl(-1.353,-1.353,.096,.134,.012,high,12)
                    g.cyl(-1.353,-1.353,.105,.102,.011,dark,12)
                    _ground_curl(g,-1.353,-1.353,.112)
                    for i in range(6):
                        x=-1.135+i*.387
                        _ground_curl(g,x,-1.337,.107,.087)
                        g.beam((x+.044,-1.422,.108),(x+.231,-1.312,.108),.014,high,5)
            if s>0:
                # The east marker in G03 has the flared mouth and an arched suspension.
                rows=[(-.787,.604),(-.723,.568),(-.531,.489),(-.222,.464),
                      (.279,.427),(.469,.375),(.554,.286),(.703,.129)]
                row=[]
                for j,(y,w) in enumerate(rows):
                    old,row=row,[]
                    for i in range(17):
                        t=(i-8)/8
                        v=y+.036*cos(pi*t*2) if j<2 else y
                        row.append((t*w,v,.132+.031*(1-t*t)))
                        if j and i:
                            g.face([old[i-1],old[i],row[i],row[i-1]],dark)
                    strip(g,row,.008 if j else .015,high,5)
                    if j==0:
                        for a,b in zip(row,row[1:]):
                            g.face([(*a[:2],.086),(*b[:2],.086),b,a],dark)
                    else:
                        for k in (0,-1):
                            a,b=old[k],row[k]
                            g.face([(*a[:2],.086),(*b[:2],.086),b,a],dark)
                g.cyl(0,.76,.117,.106,.047,dark,12)
                g.cyl(0,.76,.144,.062,.011,high,12)
                for i in range(9):
                    _ground_curl(g,(i-4)*.092,-.382,.168,.033)
                for sign in (-1,1):
                    for i in range(3):
                        g.box(.221*sign,.071+i*.047,.166,.25,.018,.016,high)
            else:
                g.cyl(0,0,.131,.762,.08,dark,24)
                g.cyl(0,0,.186,.634,.03,high,24)
                g.cyl(0,0,.204,.601,.011,dark,24)
                for a,b in ring(23):
                    g.cyl(.693*a,.693*b,.188,.027,.026,high,7)
            for i in (-1,1):
                for j in range(3):
                    for k in range(13):
                        x=i*(.825+j*.117)
                        y=(k-6)*.137
                        g.box(x,y,.101,.065,.043,.012,dark)
                        g.box(x-.016*i,y+.028,.101,.021,.048,.015,dark)
                        g.box(x+.035*i,y-.015,.101,.014,.06,.015,dark)
            fs,_=_letter_ground('鐘' if s>0 else '鼓')
            for tri in fs:
                g.face([(-.897+(i/1000-.5)*.212,1.03+(j/1000-.38)*.221,.103) for i,j in tri],dark)


def _letter_ground(ch):
    from park_tools import _letter
    return _letter(ch,True)

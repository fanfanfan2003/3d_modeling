"""Replaceable furniture study. Only use and window evidence is documented."""
from park_tools import *

FF=.27
OAK='wood:#aa7448'
LIGHT='wood:#c89159'
NUT='wood:#67412a'
JUTE='fabric:#b99563'
BROWN='leather:#684935'
MOSS='fabric:#567467'
PAPER='paper:#f5eedc'
DARK='metal:#343635'
WAX='plastic:#ece7d6'
SCREEN='screen:#72abc0'
SKIN='wood_z:#935c36'
SLATE='stone:#655959'


def plant(g,x,y,z,r=.18,seed=33):
    rng=Random(seed)
    with g.at(x,y,z):
        lathe(g,0,0,[(r*.69,0),(r*.77,.047),(r,1.56*r),(r*1.01,1.66*r),
                     (.85*r,1.70*r)],'ceramic:#d8cfb9',20)
        g.cyl(0,0,1.697*r,.83*r,.012,'soil:#594130',18)
        for j in range(24):
            a=j*2.399
            w=r*rng.uniform(.13,.43)
            h=r*rng.uniform(1.3,3.4)
            d=r*rng.uniform(1,2.04)
            rise=rng.uniform(.33,.83)
            with g.at(0,0,0,a):
                g.beam((0,0,1.68*r),(.39*d,0,1.68*r+h*.72),.02*r,'bark:#625c27',5)
                c=rng.choice(['leaf:#42844a','leaf:#567032','leaf:#7c9247','leaf:#4d7234'])
                pts=[]
                for q,width,stretch in [(.39,0,.72),(.56,.85,.94),(.709,1,1),
                                        (.921,.64,.97-.24*rise),(1,0,rise)]:
                    for s in (-1,0,1):
                        pts.append((q*d,s*w*width,1.68*r+h*stretch-abs(s)*.068*r*width))
                fs=[(i,i+3,i+4,i+1) for i in range(12) if i%3<2]
                g.geom(pts,fs,c)


def chair(g,x,y,angle,style='office'):
    # A seated person faces local +Y.
    with g.at(x,y,0,angle):
        desk=style=='office'
        meeting=style=='meeting'
        cloth='fabric:#455256' if desk else ('leather:#774934' if meeting else MOSS)
        for s in (-1,1):
            for t in (-1,1):
                p=(s*.18,t*.17,.411)
                if not desk:
                    g.beam((s*.22,t*.204,.023),p,.019 if meeting else .023,INK if meeting else OAK,10)
                    g.cyl(s*.22,t*.204,.014,.018,.027,'rubber:#444543',8)
            if not desk:
                g.beam((s*.183,-.18,.356),(s*.193,-.252,.828),.019,INK if meeting else OAK)
            if desk or meeting:
                g.box(s*.232,-.031,.517,.025,.059,.205,DARK)
                bevel(g,s*.232,-.019,.626,.06,.366,.034,cloth)
        if desk:
            lathe(g,0,0,[(.035,.05),(.045,.122),(.035,.221),(.029,.317),(.064,.379)],DARK,10)
            for a,b in ring(5):
                g.beam((0,0,.119),(a*.253,b*.253,.063),.022,'metal:#85837b',7)
                g.beam((a*.251-b*.026,b*.251+a*.026,.031),(a*.251+b*.026,b*.251-a*.026,.031),
                       .031,'rubber:#222825',9)
            g.beam((0,-.092,.366),(0,-.25,.793),.04,DARK,10)
        bevel(g,0,0,.395,.455,.43,.044,DARK if desk or meeting else OAK,.008)
        bevel(g,0,0,.44,.453,.438,.068,cloth,.016)
        if desk:
            for j in range(7):
                g.box(0,-.262,.707+j*.028,.352,.007,.008,'fabric:#1e2629')
        bevel(g,0,-.224,.728,.444,.063,.293 if desk else .18,cloth,.013)
        if not desk:
            g.beam((-.213,-.234,.821),(.213,-.234,.821),.025,DARK if meeting else OAK)


def _book(g,x,y,z,w,h,t,angle,cover):
    with g.at(x,y,z,angle):
        g.box(0,0,t/2,w-.011,h-.005,t-.005,PAPER)
        for dz in (.001,t-.001):
            g.box(0,0,dz,w,h,.002,cover)
        g.box(-w/2,0,t/2,.004,h,t,cover)
        g.box(-w*.215,0,t+.0007,.011,h*.93,.001,'paper:#d6af65')
        g.box(.003,h*.12,t+.0007,.58*w,.014,.001,'paper:#f2d49a')


def _cup(g,x,y,z):
    lathe(g,x,y,[(.033,z),(.038,z+.007),(.039,z+.089),(.037,z+.094),
                 (.034,z+.094),(.031,z+.075)],'ceramic:#e5ded3',14)
    g.cyl(x,y,z+.078,.033,.003,'ceramic:#874a2e',14)
    strip(g,[(x+.032+.025*cos(-pi/2+pi*i/6),y,z+.051+.027*sin(-pi/2+pi*i/6))
             for i in range(7)],.005,'ceramic:#f2eee3',6)


def _computer(g,x,y,z):
    with g.at(x,y,z):
        bevel(g,0,0,.009,.202,.153,.018,DARK)
        g.box(0,.03,.108,.047,.028,.196,INK)
        bevel(g,0,0,.285,.54,.049,.329,'plastic:#27282a')
        g.box(0,-.026,.289,.512,.006,.288,'screen:#d4e6eb')
        g.box(0,-.03,.411,.504,.002,.03,'screen:#32558a')
        g.box(-.193,-.03,.272,.109,.002,.245,'screen:#90a9bf')
        for j in range(9):
            w=.213+(j*7%4)*.032
            g.box(-.113+w/2,-.031,.37-j*.023,w,.001,.006,'screen:#5e8393')
        g.box(.228,-.026,.133,.01,.004,.004,'screen:#7ccb63')
        for j in range(4):
            g.box(0,.026,.391+j*.004,.295,.003,.0016,'rubber:#121417')
        bevel(g,-.006,-.224,.013,.391,.134,.023,'plastic:#33363b')
        for i in range(16):
            for j in range(5):
                if j or i<4 or i>10:
                    g.box((i-7.5)*.023-.006,-.272+.024*j,.028,.02,.02,.006,'plastic:#52565a')
        g.box(-.017,-.272,.028,.155,.02,.006,'plastic:#56575c')
        g.ball(.25,-.201,.018,.032,.056,.02,INK,12)
        g.box(.25,-.232,.038,.004,.011,.005,'plastic:#aaa7a0')
        strip(g,[(.254,-.147,.011),(.241,-.057,.011),(.166,.004,.009),(.16,.121,.012),(.059,.073,.011)],.003,INK)


def _desk(g):
    bevel(g,0,0,.719,1.51,.732,.046,'wood:#a7774d')
    for s in (-1,1):
        g.box(s*.695,0,.356,.042,.671,.698,NUT)
        g.box(s*.697,0,.053,.049,.672,.103,SLATE)
    g.box(0,-.265,.508,1.389,.027,.341,OAK)
    g.box(0,-.278,.606,1.361,.026,.021,'metal:#ba935f')
    g.box(.482,0,.352,.374,.517,.643,OAK)
    for i in range(3):
        z=.154+i*.204
        bevel(g,.482,.285,z,.374,.029,.196,NUT)
        g.box(.482,.309,z+.047,.156,.027,.012,'metal:#afa69c')
    with g.at(-.07,0,.742,pi):
        _computer(g,0,0,0)
    for i in range(4):
        _book(g,.469,.053,.742+i*.026,.221,.294,.026,.025*i,'paper:#426574')
    _cup(g,-.538,.16,.742)
    g.box(-.483,-.291,.801,.254,.026,.118,'paper:#d1a865')
    g.text('房产咨询',-.483,-.305,.81,.193,.033,'plastic:#552817')


def _frame(g,x,y,z,w,h,title):
    # Inferred floor-plan pictogram. No invented floor areas or rental prices.
    g.box(x,y,z,w,.024,h,'paper:#eee0c7')
    trim(g,x,y-.016,z,w,h,.026,.027,NUT)
    g.text(title,x,y-.016,z+h*.369,.64*w,.083,'paper:#593f30')
    trim(g,x,y-.016,z-.043,.72*w,.546*h,.016,.002,'paper:#797462')
    for dx,dz,a,b in ((-.071,.022,.018,.402),(.086,.036,.33,.013),(.192,-.053,.015,.174),
                      (-.167,-.119,.171,.015),(.118,.137,.012,.176)):
        g.box(x+dx*w,y-.016,z+dz*h-.035,a*w,.003,b*h,'paper:#93806e')


def _cupboard(g,length,n,high=.856):
    g.box(0,0,high*.5,length,.383,high-.062,NUT)
    g.box(0,0,.053,length-.095,.324,.106,D)
    bevel(g,0,0,high,length+.013,.416,.047,OAK)
    for k in range(n):
        x=((k+.5)/n-.5)*length
        g.box(x,-.205,high*.501,length/n-.006,.026,high-.082,OAK)
        g.box(x,-.223,high*.812,.114,.013,.011,'bronze:#bf9962')


def _sofa(g,x,y):
    with g.at(x,y):
        for s in (-1,1):
            for t in (-1,1):
                g.cyl(s*.966,t*.31,.063,.029,.126,B,10)
            bevel(g,s*1.067,0,.426,.145,.79,.437,BROWN,.04)
            bevel(g,s*.493,.073,.391,.973,.62,.179,'leather:#85583a',.056)
            bevel(g,s*.493,-.305,.59,.973,.167,.507,'leather:#916244',.048)
        bevel(g,0,0,.203,2.189,.764,.198,BROWN,.058)
        for i in range(8):
            g.beam(((i-3.5)*.236,-.217,.637),((i-3.5)*.236,-.207,.637),.019,BROWN,8)


def office(g):
    for i in (-1,1):
        y=1.017*i
        with g.at(4.186,y):
            _desk(g)
        chair(g,4.07,y+.693,pi,'office')
        chair(g,4.08,y-.687,0,'meeting')
    bevel(g,8.55,.618,.724,1.704,.928,.058,'wood:#865239')
    for i in (-1,1):
        for j in (-1,1):
            g.box(8.55+.713*i,.618+j*.328,.346,.069,.069,.693,Z)
            chair(g,8.55+.458*i,.618+j*.869,pi if j>0 else 0,'meeting')
            _cup(g,8.55+i*.571,.618+j*.307,.753)
    for j in range(3):
        _book(g,8.58,.62,.754+.018*j,.237,.307,.018,.045*j,'paper:#ad3423')
    _sofa(g,8.911,-2.318)
    with g.at(10.934,.357,0,-pi/2):
        _cupboard(g,4.422,8)
        _frame(g,-1.377,.138,1.697,1.29,1.07,'户型示意')
        _frame(g,.614,.138,1.697,1.29,1.07,'户型示意')
        plant(g,1.702,0,.879,.124)
    with g.at(6.815,2.723):
        _cupboard(g,7.678,14)
        bevel(g,-2.114,.196,1.769,3.801,.067,1.365,'wood:#723d27')
        g.box(-2.114,.157,1.694,3.765,.006,.914,'paper:#e6ddc6')
        lettering(g,'易居房产',-2.114,.158,2.293,1.66,.196,'bronze:#e0b064',.015)
        for i in range(11):
            for j in range(3):
                x=-3.773+i*.333
                z=1.378+j*.312
                g.box(x,.149,z,.273,.005,.263,'paper:#f8f4e2')
                g.box(x,.145,z+.09,.238,.002,.022,'paper:#924931')
                for k in range(4):
                    g.box(x,.144,z+.042-k*.037,.185+(k*j+i)%3*.025,.002,.008,'paper:#655e54')
        for x in (.41,.912,1.48):
            for i in range(9):
                a=x+i*.039
                g.box(a,0,1.025,.036,.249,.294,'plastic:#4a6172')
                g.box(a,-.126,1.076,.028,.004,.129,'paper:#dfdfce')
                g.beam((a,-.128,.944),(a,-.134,.944),.01,INK,6)
    plant(g,10.882,-2.487,0,.211)
    plant(g,2.971,-2.241,0,.181)

def _pile(g,width,base,rng,front=-.136):
    """One shelf. A folded cover and recessed page edge, backing foil and shelf slip."""
    lighter=['paper:#e8dcc8','paper:#e8ba85','paper:#d8a667','paper:#ece7d7',
             'paper:#9fb3b2','paper:#ceb58d','paper:#e3d3ae','paper:#c5cfc9']
    darker=['paper:#8c3732','paper:#434c63','paper:#3d5951','paper:#225467',
            'paper:#93652c','paper:#214042','paper:#98614c','paper:#692c2d']
    x=-width*.5+.018
    stop=width*.5-rng.uniform(.003,.093)
    n=0
    while x+.033<stop:
        if not n:
            c=rng.choice(lighter+darker)
            ink='paper:#625243' if c in lighter else 'paper:#e4ca95'
            h,d,w=rng.uniform(.204,.279),rng.uniform(.158,.204),rng.uniform(.018,.054)
            yd=front+rng.uniform(-.014,.029)
            n=rng.choice([1,1,2,3,4,6])
            lines=rng.choice([1,2,3])
        n-=1
        a=min(w,stop-x)
        y=yd+rng.uniform(-.008,.008)
        g.box(x+a/2,y+d/2,base+h/2,a-.001,d,h,c)
        g.face([(x+.002,y+.004,base+h+.0005),(x+a-.002,y+.004,base+h+.0005),
                (x+a-.002,y+d-.002,base+h+.0005),(x+.002,y+d-.002,base+h+.0005)],PAPER)
        for i in range(lines):
            dz=base+h-.027-i*.009
            g.face([(x+.003,y-.0008,dz),(x+a-.003,y-.0008,dz),
                    (x+a-.003,y-.0008,dz+.004),(x+.003,y-.0008,dz+.004)],ink)
        z=base+.018
        g.face([(x+.002,y-.001,z),(x+a-.002,y-.001,z),
                (x+a-.002,y-.001,z+.022),(x+.002,y-.001,z+.022)],'paper:#f2eddf')
        x+=a


def _shelves(g,length,n,rows,rng,double=False):
    # Front faces local -Y.
    step=.326
    h=.145+step*rows
    d=.286
    w=length/n
    g.box(0,0,.066,length-.072,(2*d if double else d)-.041,.129,NUT)
    g.box(0,0 if double else .13,h*.5,length-.028,.021,h-.025,'wood:#885c36')
    for i in range(n+1):
        g.box((i-n/2)*w,0,h*.5,.031,d*2 if double else d,h,SKIN)
    for j in range(rows+1):
        z=.128+step*j
        g.box(0,0,z,length+.039,d*2+.014 if double else d+.014,.025,OAK)
        for s in (-1,1) if double else (-1,):
            g.box(0,s*(d+.012 if double else d*.5+.012),z,length+.039,.013,.023,LIGHT)
    if rows>=5:
        g.box(0,0,h+.066,length+.092,d+.048,.119,OAK)
        bevel(g,0,0,h+.149,length+.135,d+.079,.048,LIGHT)
        g.box(0,-d*.5-.027,h+.017,length,.008,.011,B)
    for i in range(n):
        center=(i+.5-n/2)*w
        for j in range(rows):
            z=.141+step*j
            with g.at(center,0):
                _pile(g,w-.034,z,rng,-d+.025 if double else -.112)
            if double:
                with g.at(center,0,0,pi):
                    _pile(g,w-.034,z,rng,-d+.025)


def _rfid(g):
    # IR window and tempered acrylic gate leaves, each face has a reader.
    for x in (5.287,6.389):
        with g.at(x,-1.898):
            bevel(g,0,0,.039,.163,.723,.075,'steel:#909693')
            bevel(g,0,0,.601,.051,.579,1.12,'glass:#c0e8eb',.009)
            for s in (-1,1):
                bevel(g,0,s*.301,.64,.087,.078,1.178,'metal:#abaeab',.011)
                g.box(0,s*.344,1.12,.05,.008,.126,'plastic:#313d41')
                g.box(0,s*.349,1.141,.036,.005,.018,'screen:#5ec8ab')
            bevel(g,0,0,1.235,.09,.692,.079,'metal:#40555a',.013)
            g.box(0,0,1.276,.071,.343,.008,'screen:#b0e9d1')
    with g.at(3.715,-2.052,0,3.02):
        bevel(g,0,0,.043,.802,.529,.078,'steel:#888b87')
        bevel(g,0,.049,.641,.674,.382,1.135,WAX,.035)
        g.box(0,-.145,.482,.594,.023,.562,'wood:#a2683c')
        for j in range(10):
            g.box(0,-.158,.297+j*.014,.32,.005,.005,'metal:#363b3b')
        bevel(g,0,-.061,.974,.744,.592,.068,WAX,.018)
        g.box(0,-.17,1.013,.653,.322,.014,'plastic:#505e5d')
        g.box(0,-.26,1.024,.187,.009,.011,'screen:#81e2b7')
        bevel(g,0,.024,1.337,.714,.146,.567,INK,.025)
        g.box(0,-.055,1.345,.643,.015,.408,'screen:#c1e6e7')
        g.box(0,-.068,1.517,.644,.015,.068,'screen:#2e6876')
        g.text('艺风书房',0,-.077,1.517,.196,.038,'screen:#f6f5ee')
        for k,txt in enumerate(['借书','还书','办证']):
            dx=(k-1)*.192
            bevel(g,dx,-.067,1.307,.165,.013,.189,'screen:#45777a')
            g.text(txt,dx,-.078,1.309,.109,.051,'screen:#eff7e9')
            g.box(dx,-.076,1.241,.067,.006,.004,'screen:#eadb95')
        g.cyl(0,.071,1.625,.018,.03,INK,10)
        g.beam((0,-.05,1.583),(0,-.06,1.583),.013,'glass:#405167',12)
        g.box(.188,-.158,.772,.126,.025,.033,'plastic:#282c2c')


def _table(g):
    x=8.584
    for s in (-1,1):
        for t in (-1,1):
            g.box(x+s*.481,t*1.387,.36,.076,.076,.711,OAK)
        g.box(x+s*.491,0,.668,.072,3.012,.108,'wood_y:#7b4e2d')
        g.box(x,s*1.396,.189,.993,.068,.072,NUT)
        g.box(x,s*1.409,.681,.994,.072,.093,OAK)
    bevel(g,x,0,.727,1.215,3.521,.066,'wood_y:#ba8857')
    for j in (-1,0,1):
        bevel(g,x,1.312*j,.766,.111,.173,.013,'bronze:#7b6542')
        for i in (-1,1):
            g.box(x+.019*i,j*1.312,.775,.008,.067,.004,INK)
    for i in range(4):
        for s in (-1,1):
            chair(g,x+s*1.108,(i-1.5)*.902,s*pi*.5,'library')
            if not (i+s)%2:
                _book(g,x+s*.336,(i-1.5)*.893,.76,.171,.24,.032,
                      s*(pi*.5-.153),'paper:#b35d42' if i%3 else 'paper:#225369')
    # Open reference book with a real gutter and curved outer leaves.
    for s in (-1,1):
        with g.at(x-.347,-1.361,.762,-pi*.5):
            g.box(.084*s,0,.005,.167,.224,.01,'paper:#8b5c46')
            for j in range(4):
                v0=j/4
                v1=v0+.25
                h=lambda t:.021+.013*sin(t*pi)-.003*t
                for t in (.0,.004,.008):
                    pts=[(s*.163*a,.108*b,h(a)-t) for a,b in ((v0,-1),(v1,-1),(v1,1),(v0,1))]
                    g.face(pts if s==1 else pts[::-1],PAPER)
                for k in range(15):
                    v=-.086+k*.012
                    p=[(s*.163*a,v+b,h(a)+.0007) for a,b in ((v0,0),(v1,0),(v1,.0018),(v0,.0018))]
                    g.face(p if s==1 else p[::-1],'paper:#947f60')
    for y in (-.865,.865):
        g.cyl(x,y,2.769,.093,.054,INK,18)
        g.cyl(x,y,2.493,.006,.52,INK,8)
        lathe(g,x,y,[(.212,2.171),(.207,2.207),(.161,2.226),(.062,2.266),
                     (.042,2.301),(.024,2.316)],'metal:#486954',24)
        g.cyl(x,y,2.159,.187,.021,'light:#ffdaa1',24)
        g.area(x,y,2.122,.402,.402,16,3320)


def reading(g):
    rng=Random(773)
    for x,dy,angle,w,n in [(4.815,2.789,0,3.978,5),(2.745,.585,pi*.5,4.191,5),
                             (10.988,.215,-pi*.5,5.061,6)]:
        with g.at(x,dy,0,angle):
            _shelves(g,w,n,6,rng)
    for y in (-.498,1.073):
        with g.at(4.238,y):
            _shelves(g,1.447,2,4,rng,True)
    for y,title in ((-.498,'人文'),(1.073,'历史')):
        with g.at(4.988,y,0,pi*.5):
            bevel(g,0,0,1.222,.271,.026,.139,'wood:#593721')
            g.text(title,0,-.015,1.221,.151,.064,'bronze:#e8c28c')
    with g.at(8.893,2.691):
        _cupboard(g,3.541,8,.434)
        for i in range(4):
            bevel(g,(i-1.5)*.821,0,.482,.8,.45,.062,MOSS,.021)
        plant(g,1.683,0,.462,.122)
    _rfid(g)
    _table(g)
    plant(g,10.25,-2.391,0,.22,53)
    plant(g,3.153,2.044,0,.135,35)


def _fitout(g,s,old):
    """Finished floor at local 0, high wall windows just under the ceiling."""
    x=6.88*s
    g.box(x,0,-FF*.514,8.626,6.072,FF*.947,'stone:#9d8a79')
    low=old or s<0
    nx,ny=(12,9) if low else (7,32)
    step_x=8.624/nx
    step_y=6.066/ny
    cols=['marble:#d7c9b3','marble:#ccc1ad','marble:#ccbead'] if low else [
        'wood:#bf9365','wood:#b9875d','wood:#b88862','wood:#b98a5f','wood:#c79561']
    rng=Random(s*890)
    for j in range(ny):
        delta=0 if low else (.35 if j%2 else .68)
        for i in range(nx+1):
            u=max(0,i-delta)
            v=min(nx,i+1-delta)
            if v==u:
                continue
            g.box(x+((u+v-nx)*.5)*step_x,(j+.5-ny/2)*step_y,-.01,
                  (v-u)*step_x-.003,step_y-.003,.02,rng.choice(cols))
    for j in (-1,1):
        g.box(x+j*4.281,0,.057,.044,5.938,.114,'wood_y:#744d31')
        g.box(x,j*2.973,2.781,8.618,.118,.134,'wood:#70452e')
        g.box(x+j*4.27,0,2.764,.094,5.961,.113,'wood_y:#70452e')
    g.box(x,0,2.898,8.627,6.071,.13,'plaster:#faf1df')
    # Ceiling coffer and visible downlight rings.
    for i in (-1,1):
        for j in (-1,0,1):
            x0=x+j*2.346
            y0=i*1.682
            g.cyl(x0,y0,2.825,.104,.017,'metal:#a59c88',16)
            g.cyl(x0,y0,2.813,.084,.012,'light:#ffe0c8',16)
            if s>0:
                g.area(x0,y0,2.776,.632,.632,26 if old else 24,4140 if old else 3800)
            elif not j:
                g.area(x0,y0,2.741,4.72,1.449,32,3800)
    if not low:
        for y in (-2.31,2.31):
            g.box(x,y,2.801,8.561,.076,.067,OAK)
            g.box(x,y-.081,2.819,8.463,.022,.027,'light:#ffe4b2')
        for i in range(15):
            g.box(x+(i-7)*.542,0,2.812,.042,4.56,.043,'wood_y:#af865c')
    for j in range(2):
        xx=x-2.193+j*4.293
        g.box(xx,0,2.811,.492,.391,.024,'plastic:#dcd8cd')
        for k in range(13):
            g.box(xx,(k-6)*.024,2.789,.429,.008,.021,'metal:#83796d')
    # A thin threshold leading into the back windows.
    for j in (-1,1):
        g.box(s*9.084,j*2.97,.767,4.068,.103,.038,NUT)


def rooms(g,year):
    old=year=='2017'
    g.group('P3 · 东翼 · 地坪与照明 · 假设')
    with g.at(0,0,FF):
        _fitout(g,1,old)
        if old:
            g.group('P3 · 东翼 · 易居内装 · 假设')
            office(g)
        else:
            g.group('P3 · 东翼 · 书房内装 · 假设')
            reading(g)
        g.group('P3 · 西翼 · 无字商铺 · 假设')
        _fitout(g,-1,True)
        for y in (-.646,1.137):
            with g.at(-7.19,y):
                _cupboard(g,3.418,5)
                g.box(0,0,1.155,3.363,.383,.56,GLASS)
                for i in range(7):
                    g.box((i-3)*.453,0,.953,.321,.216,.134,'paper:#d2bb93')
                    g.box((i-3)*.453,0,1.036,.343,.23,.039,'paper:#997453')
        with g.at(-5.045,2.653):
            _cupboard(g,3.992,6)
            plant(g,-1.516,0,.886,.122)
        plant(g,-10.275,-2.315,0,.206)

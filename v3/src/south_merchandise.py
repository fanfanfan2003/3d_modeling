"""Unverified, removable display furniture for the south frontage. SI metres."""
from math import cos, sin, pi, tau
from fudi_forms import bevel, strip, oval, polyline, lathe
from fudi_fixtures import STEEL, VELVET, DARK, PALE, WOOD, CHAR, LIGHT, WALNUT, ICE

GOLD = 'bronze_polished:#e5b455'
BRASS = 'bronze:#ac8554'
RUBY = 'ceramic:#a22d29'
JADE = 'ceramic:#238875'
PEARL = 'ceramic:#f0e4c8'
STONE = 'marble:#e4d9c3'
WINE = 'fabric:#7b2020'


def pendant(g,velvet,k):
    """Rest the chain on the actual contour of each flared velvet form."""
    scale=(.93,.86,1.12,.98,.89)[k%5]
    profile=[(0,.105,.065,.0),(.013,.112,.065,.0),(.039,.088,.051,.010),
             (.071,.096,.058,.017),(.123,.127,.072,.020),(.179,.157,.083,.028),
             (.198,.154,.084,.031),(.216,.132,.077,.037),(.238,.082,.066,.049),
             (.252,.063,.061,.054),(.307,.053,.053,.059),(.318,.052,.051,.061),
             (.323,.048,.047,.061)]
    rows=[[(scale*w*cos(i*tau/32),scale*(dy+d*sin(i*tau/32)),scale*z+.007)
           for i in range(32)] for z,w,d,dy in profile]
    strip(g,rows,velvet,caps=True)
    g.cyl(0,0,.0035,.108*scale,.007,BRASS,32)
    def surface(h,a):
        for p,q in zip(profile,profile[1:]):
            if p[0]<=h<=q[0]:
                f=(h-p[0])/(q[0]-p[0])
                w,d,dy=[u*(1-f)+v*f for u,v in zip(p[1:],q[1:])]
                return (scale*(w+.003)*sin(a),scale*(dy-(d+.003)*cos(a)),scale*h+.007)
        raise ValueError(h)
    low=(.134,.148,.122)[k%3]
    pts=[]
    for i in range(-22,23):
        a=pi*i/22
        h=low+(.268-low)*(1-cos(a))**.75/(2**.75)
        h+=.046*sin(a)**2
        pts.append(surface(h,a))
    polyline(g,pts,.0023,GOLD,6)
    if k%3==1:
        for i in range(14,32,2):
            oval(g,*pts[i],.004,.004,.004,PEARL,8,4)
    x,y,z=pts[22]
    g.beam((0,y,z),(0,y-.006,z-.015),.0025,GOLD,8)
    for i in range(6 if k%2 else 10):
        n=6 if k%2 else 10
        a=i*tau/n
        oval(g,.012*cos(a),y-.007,z-.023+.012*sin(a),.0044,.003,.0044,GOLD,7,4)
    g.beam((0,y-.003,z-.023),(0,y-.009,z-.023),.0104,GOLD,16)
    oval(g,0,y-.011,z-.023,.0088,.004,.0092,(JADE,RUBY,PEARL)[k%3],10,5)


def leaf_pot(g,x,y,h,rng,modern):
    """A floor urn with individually folded lanceolate leaves, no plant assets."""
    with g.at(x,y,.008):
        pot='ceramic:#8c9990' if modern else 'ceramic:#bc7756'
        lathe(g,0,0,0,[(0,.171),(.032,.174),(.342,.243),(.358,.248),
                        (.376,.239),(.376,.223),(.322,.212)],pot,24,False)
        g.cyl(0,0,.329,.216,.026,'soil:#45352a',24)
        for n in range(27):
            a=n*2.4
            r=rng.uniform(.27,.5)
            dz=rng.uniform(h*.28,h)
            with g.at(.075*cos(a),.075*sin(a),.343,a):
                g.beam((0,0,0),(r*.37,0,dz*.64),.005,'leaf:#446036',5)
                rows=[]
                for j in range(8):
                    t=j/7
                    x=r*(.37+t*.629)
                    z=dz*(.64+.26*sin(pi*t*.84)+.044*t)
                    b=.001+.048*sin(pi*t)**.77
                    rows.append([(x,-b,z+.34*b),(x,0,z),(x,b,z+.41*b)])
                strip(g,rows,rng.choice(('leaf:#416241','leaf:#2b582e','leaf:#688348')),False)


def basket(g,colour):
    """Paper carrier, folded side gussets and a pair of loop handles."""
    g.box(0,0,.123,.272,.119,.241,colour)
    for s in (-1,1):
        g.box(s*.133,0,.122,.009,.094,.233,'paper:#b0926b')
        pts=[(.063*cos(i*pi/10),s*.056,.229+.093*sin(i*pi/10)) for i in range(11)]
        polyline(g,pts,.0035,WALNUT,5)
    g.box(0,0,.243,.256,.099,.003,'paper:#725138')


def frame(g,x,y,z,w,h,colour):
    g.box(x,y,z,w,.041,h,BRASS)
    g.box(x,y-.023,z,w-.064,.019,h-.068,colour)


def relief(g,x,y,z,r,mat):
    # A stepped cloud and petal motif on the display board. No shop identity.
    with g.at(x,y,z):
        for n in range(2):
            rad=r*(1-.066*n)
            path=[(rad*sin(i*tau/60),-.029,rad*cos(i*tau/60)) for i in range(61)]
            polyline(g,path,.009,mat,6)
        for j in range(8):
            a=j*pi/4
            path=[]
            for k in range(17):
                t=k*tau/16
                u=r*(.42-.353*cos(t))
                v=r*.154*sin(t)
                path.append((u*cos(a)+v*sin(a),-.046,u*sin(a)-v*cos(a)))
            polyline(g,path,.008,mat,6)
        g.beam((0,-.061,0),(0,-.015,0),.06,mat,20)


def jewelry_trim(g,w,d,rng,modern):
    colour='fabric:#772622' if modern else 'wood_z:#67392d'
    edge=d-.38
    frame(g,0,edge,1.979,2.734,2.324,colour)
    relief(g,0,edge-.019,2.116,.591,GOLD)
    for s in (-1,1):
        x=s*(w/2-1.808)
        for i in range(12):
            g.box(s*(1.581+.084*i),edge,1.645,.034,.074,3.179,BRASS if i%4==0 else WALNUT)
        frame(g,s*(w/2-1.063),edge,1.561,1.094,2.642,'mirror:#bbc4be')
        leaf_pot(g,s*(w/2-1.176),d-1.42,1.759,rng,modern)
        with g.at(x,.506):
            # One back panel at each display, set in the cabinet, not the glass.
            frame(g,0,.33,1.585,2.407,1.681,colour if s>0 else 'fabric:#c7af85')
            for j in (-1,1):
                for i in range(6):
                    g.box(j*(1.13-.033*i),.288,1.564,.014,.038,1.537-.079*i,GOLD)
            relief(g,0,.271,1.918,.324,GOLD if s>0 else WINE)
            bevel(g,0,.167,2.431,2.428,.388,.055,.01,BRASS)
            g.box(0,.003,2.398,2.23,.026,.011,LIGHT)
            g.box(0,-.334,.113,2.437,.022,.047,BRASS)
            for j in range(17):
                g.box((j-8)*.138,-.337,.391,.036,.019,.472,'wood_z:#84573a')
            for j in range(5):
                xx=(j-2)*.414
                z=1.059-.078*abs(j-2)
                bevel(g,xx,-.182,z+.025,.111,.034,.049,.003,BRASS)
                g.box(xx,-.201,z+.026,.105,.003,.043,'paper:#f0ebdf')
                # A colour chip on the product card, no invented prices.
                g.beam((xx-.034,-.202,z+.026),(xx-.034,-.204,z+.026),.009,
                       (JADE,RUBY,PEARL)[j%3],12)
                for i in range(11):
                    g.box(xx-.013+i*.0047,-.203,z+.026,.0016+.0006*(i%3),.001,.015,'paint:#5d4a35')
            for j in range(2):
                xx=(-1 if j==0 else 1)*1.114
                for level in range(2-j):
                    bevel(g,xx,.03,.812+level*.107,.161,.164,.102,.012,WINE)
                    g.box(xx,.032,.831+level*.107,.163,.166,.006,GOLD)
        # Custom consultation seats stay on the shop side of the aisle.
        for j in range(2):
            with g.at(s*(w*.5-2.453),3.46+j*2.498):
                lathe(g,0,0,0,[(0,.222),(.027,.222),(.046,.203),(.056,.063),
                                (.341,.049),(.359,.17)],BRASS,20)
                lathe(g,0,0,.358,[(0,.211),(.021,.224),(.106,.224),
                                  (.127,.213),(.133,.19)],colour,24)
        for j in range(4):
            # A backing independent of the jewellery, nothing projected from a photo.
            with g.at(s*(w/2-.129),2.082+j*1.856,a=-s*pi/2):
                frame(g,0,-.093,2.076,1.31,.889,colour if j%2 else STONE)
                for q in range(6):
                    g.box((q-2.5)*.173,-.13,2.076,.031,.029,.317+.31*cos((q-2.5)*.67),BRASS)
    for x in (-.367,-.044):
        with g.at(x,d-2.095,1.003,-.184):
            basket(g,'paper:#9c4436')

def furniture(g,kind,w,d,rng,modern):
    if kind=='jewel':
        jewelry_trim(g,w,d,rng,modern)
        return
    for s in (-1,1):
        if kind=='cafe':
            wood='wood_z:#855537' if modern else 'wood_z:#694635'
            # Top-lit relief panels are hypothetical. No borrowed brands or posters.
            with g.at(s*(w*.5-.04),3.615,a=-s*pi/2):
                g.box(0,0,.561,6.996,.062,1.106,wood)
                g.box(0,-.045,1.118,7.007,.09,.061,BRASS)
                for i in range(49):
                    g.box((i-24)*.142,-.042,.561,.029,.024,.956,WOOD)
                for j in range(3):
                    x=(j-1)*1.903
                    frame(g,x,-.054,2.068,1.398,1.34,'paper:#cfc495' if j%2 else 'paint:#3f635c')
                    for k in range(35):
                        dx=(k-17)*.036
                        z=1.91+.111*cos(6*dx+j)+.083*sin(12*dx)
                        g.box(x+dx,-.096,z,.031,.016,.306+.11*sin(9*dx),BRASS)
                    g.beam((x-.391,-.097,2.376),(x-.391,-.113,2.376),.143,'paint:#da9b4f',24)
                    bevel(g,x,-.128,2.756,1.454,.316,.063,.01,wood)
                    g.box(x,-.238,2.719,1.353,.038,.016,LIGHT)
            leaf_pot(g,s*(w/2-.736),.676,1.453,rng,modern)
            for j in range(3):
                with g.at(s*(w/2-1.808),1.436+j*1.966,.808):
                    # A small tray, turned cups and a ceramic bud vase.
                    bevel(g,0,-.211,.014,.414,.205,.026,.011,WALNUT)
                    for x in (-.101,.085):
                        lathe(g,x,-.218,.028,[(0,.033),(.013,.033),(.082,.044),
                              (.087,.042),(.083,.039),(.014,.031)],ICE,16,False)
                        g.cyl(x,-.218,.095,.038,.004,'ceramic:#885631',16)
                    for k in range(3):
                        tip=(.043*cos(tau*k/3),.052*sin(tau*k/3),.286+.031*k)
                        g.beam((0,0,.161),tip,.003,'leaf:#365932',5)
                        oval(g,*tip,.024,.024,.019,('paper:#e9b667',PALE,RUBY)[k],8,4)
        elif kind=='shoe':
            # Secondary shoe rack by the glass below the pendant track.
            x=s*(w/2-1.767)
            with g.at(x,.541):
                for i in range(3):
                    g.box((i-1)*.476,0,.17+.07*i,.444,.559,.319+.14*i,WALNUT)
                    g.box((i-1)*.476,0,.346+.14*i,.459,.571,.039,STONE)
                    from fudi_fixtures import shoe
                    with g.at((i-1)*.476,0,.366+.14*i,1.18):
                        shoe(g,('leather:#773620','leather:#223240','leather:#d3b483')[i],i)
                for i in range(2):
                    g.box((i-.5)*1.502,.33,1.061,.046,.036,2.119,BRASS)
                frame(g,0,.344,1.732,1.481,.841,'fabric:#22333a')
                for i in range(8):
                    g.box((i-3.5)*.144,.286,1.713,.043,.019,.456+.116*sin(i*1.416),BRASS)
            frame(g,s*(w/2-1.033),d-.213,1.392,1.298,2.359,'mirror:#c9c9bb')
        else:
            x=s*(w/2-2.164)
            with g.at(x,.62,a=.08*s):
                bevel(g,0,0,.38,.662,.577,.754,.011,'wood_z:#946d4e')
                for j in range(2):
                    with g.at((j-.5)*.268,.054*j,.757,.174-.346*j):
                        basket(g,('paper:#ac804c','paper:#eee2ce')[j])


def condenser(g,x,z,new):
    """L-brackets against a band, fan behind its wire grille. Origin at the wall."""
    body='paint:#d0d1c9' if new else 'paint:#bcb6a8'
    with g.at(x,0,z):
        for t in (-.342,.342):
            g.box(t,-.335,-.312,.054,.557,.052,CHAR)
            g.box(t,-.054,-.385,.06,.215,.343,CHAR)
            g.beam((t,-.128,-.547),(t,-.512,-.308),.023,CHAR,6)
        bevel(g,0,-.372,0,.906,.347,.584,.022,body)
        g.beam((-.113,-.547,0),(-.113,-.555,0),.236,CHAR,28)
        for i in range(5):
            a=tau*i/5
            g.beam((-.113,-.565,0),(-.113+.181*cos(a),-.565,.181*sin(a)),.028,STEEL,6)
        for i in range(13):
            y=(i-6)*.033
            span=2*(.23**2-y**2)**.5
            g.box(-.113,-.599,y,span,.012,.011,body)
            g.box(-.113+y,-.599,0,.009,.011,span,body)
        g.beam((-.113,-.613,0),(-.113,-.601,0),.057,body,20)
        g.box(.244,-.55,.133,.161,.016,.066,'paint:#426276')
        for i in range(7):
            g.box(.235,-.549,-.005-.022*i,.162,.011,.009,'metal:#868b87')
        polyline(g,[(.38,-.331,-.227),(.489,-.253,-.321),(.605,-.246,-.288),
                    (.627,.054,-.153)],.027,'rubber:#bfb9a7',8)

def vitrine(g,x,y,z,i,k,side,fine):
    """Padded stands, 18–21 mm ring apertures, narrow open bangles and pendants."""
    t=(i+2*k+side+1)%3
    colour=(WINE,DARK,'fabric:#c8a984')[t]
    with g.at(x,y,z,a=side*(.09+.058*k)):
        bevel(g,0,0,.013,.162,.102,.025,.006,colour)
        if fine:
            from fudi_fixtures import ring
            for j in (-1,1):
                bevel(g,j*.038,0,.036,.054,.078,.029,.009,colour)
                ring(g,j*.038,-.009,.055,.011+.0005*i,GOLD)
                oval(g,j*.038,-.011,.071,.0041,.003,.0039,(RUBY,JADE,PEARL)[k],8,4)
        elif t==1:
            for j in range(2):
                with g.at((j-.5)*.073,0,.025):
                    g.cyl(0,0,.019,.01,.038,BRASS,10,.006)
                    g.cyl(0,0,.039,.015,.005,GOLD,12)
                    oval(g,0,0,.047,.009,.009,.011,(JADE,RUBY)[j],9,4)
        else:
            # Hollow continuously turned cross-section. Never cap across the hole.
            r=.034+.002*k
            profile=[(.025,r-.002),(.025,r),(.027,r+.002),(.032,r+.0025),
                     (.037,r+.002),(.039,r),(.039,r-.002),(.037,r-.003),
                     (.027,r-.003),(.025,r-.002)]
            lathe(g,0,0,0,profile,GOLD,18,False)
            for j in range(8):
                a=tau*j/8
                g.beam(((r+.001)*cos(a),(r+.001)*sin(a),.032),
                       ((r+.0039)*cos(a),(r+.0039)*sin(a),.032),
                       .0028,JADE if t else WINE,6)
        # Shielded strip on the pad. No price, date or inventory number.
        g.box(.061,-.047,.029,.029,.013,.012,'paper:#eee0c7')


def specials(g,x,y,z,i):
    """Unpriced category boards suggested by the model programme only."""
    titles=('茶','乳','果')
    colour=('paint:#355344','paint:#815f46','paint:#9a4832')[i]
    with g.at(x,y,z):
        g.box(0,0,0,1.227,.031,.862,colour)
        g.text(titles[i],-.291,-.021,.019,.316,.342,'opal:#fee9b5')
        g.box(0,-.022,0,.009,.011,.664,BRASS)
        for j in range(2):
            u=.176+j*.214
            g.box(u,-.025,-.079,.139,.012,.194,'paint:#e0c59a')
            g.box(u,-.034,.026,.165,.011,.034,PALE)
            g.box(u-.031,-.023,.106,.015,.013,.156,PALE)
            g.beam((u+.03,-.037,-.095),(u+.03,-.05,-.095),.039,colour,16)
            g.box(u,-.031,-.232,.17,.01,.01,BRASS)
    # Separately dimensioned tin shelves and a rail for service utensils.
    with g.at(x,y-.057,0):
        g.box(0,.006,1.48,1.272,.269,.052,WALNUT)
        g.box(0,-.057,1.446,1.178,.024,.019,LIGHT)
        for j in range(7):
            u=(j-3)*.163
            g.cyl(u,0,1.628,.063,.236,colour if j%2 else ICE,14)
            g.cyl(u,0,1.748,.066,.031,BRASS,14)
            g.box(u,-.063,1.64,.068,.005,.097,'paper:#e8cd9d')

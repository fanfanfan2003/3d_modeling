"""W background near the well. Wing widths and distance follow the photographic projection."""
from math import sin,cos,pi,tau
from random import Random
from fudi_forms import lathe, oval, prism, polyline, lettering
from fudi_glazing import bay, BLACK, CLEAR, STEEL

LED='light:#fff2ca'
CREAM='plaster:#edeae3'
WALL='brick:#798189'
GOLD='metal:#bb9856'


def lantern(g,x,y,z,s=1.):
    lathe(g,x,y,z,[(-.219*s,.079*s),(-.181*s,.152*s),(-.1*s,.213*s),(0,.236*s),
                   (.107*s,.211*s),(.188*s,.145*s),(.22*s,.075*s)],'fabric:#dc221b',16)
    for k in (-1,1):g.cyl(x,y,z+.222*s*k,.081*s,.037*s,GOLD,10)
    # Seam ribs, separate caps and short bundled tassel. W shows the
    # lanterns hanging from the existing wires, not glowing in daylight.
    for i in range(12):
        angle=i*tau/12
        polyline(g,[(x+s*r*cos(angle),y+s*r*sin(angle),z+s*h) for h,r in
                    [(-.212,.088),(-.181,.155),(-.1,.216),(0,.239),
                     (.107,.214),(.188,.148),(.214,.083)]],
                 .0045*s,'fabric:#ad211d',5)
    g.cyl(x,y,z-.277*s,.025*s,.085*s,'fabric:#dab351',8,.017*s)
    for j in range(6):
        a=j*tau/6
        g.beam((x,y,z-.303*s),(x+.029*s*cos(a),y+.029*s*sin(a),z-.406*s),
               .007*s,'fabric:#c83423',5)


def cycad(g,rnd):
    lathe(g,0,0,0,[(.0,.291),(.039,.31),(.058,.292),(.469,.351),(.484,.382),
                  (.528,.385),(.535,.319)],'ceramic:#cc8b24',8)
    g.cyl(0,0,.537,.301,.02,'soil:#49372d',12)
    for j in range(8):
        with g.at(0,0,0,j*tau/8):
            g.box(0,-.338,.262,.284,.063,.422,'metal:#bd791b')
            for s in (-1,1):
                g.box(.126*s,-.373,.281,.023,.034,.428,'paint:#ce8812')
                g.box(0,-.373,.321+s*.151,.276,.034,.022,'paint:#ce8812')
                g.box(.044*s,-.373,.311,.026,.034,.18,'paint:#ce8812')
    for j in range(22):
        g.cyl(0,0,.544+.043*j,.139-.001*j,.047,'bark:#433329',11,.12)
    for j in range(22):
        with g.at(0,0,1.429,j*tau/22):
            angle=rnd.uniform(.34,.88)
            def p(t):return (.934*t,0,1.88*angle*t-(.61+angle*.52)*t*t)
            polyline(g,[p(k/5) for k in range(6)],.013,'leaf:#465535',5)
            for k in range(18):
                t=(k+.45)/18
                x,_,z=p(t)
                for sign in (-1,1):
                    ds=.203*sin(pi*t)**.46
                    g.face([(x,0,z),(x+.038,0,z+.006),(x+.163,sign*ds*.96,z-.039),
                            (x+.048,sign*ds*.53,z+.017)],rnd.choice(
                                ('leaf:#687c42','leaf:#425d38','leaf:#374d2c')))


def vertical_garden(g,rnd):
    foliage=Random(13320)
    g.box(0,0,1.47,4.068,.18,2.922,'leaf:#324927')
    for j in range(20):
        for k in range(16):
            x=(j-9.5)*.197
            z=(k+.52)*.179
            for l in range(6):
                with g.at(x+rnd.uniform(-.08,.08),-.108-rnd.random()*.11,z+rnd.uniform(-.09,.09),
                          rnd.uniform(-.94,.94)):
                    c=rnd.choice(('leaf:#385930','leaf:#4c6b2c','leaf:#213616','leaf:#758848','leaf:#486734'))
                    d=rnd.uniform(.05,.097)
                    for s in (-1,1):
                        g.face([(0,0,0),(d*s,-.061,-.035),(.045*s,-.091,-.081),
                                (0,-.108,-.151)],c)
                    # Break the regular curtains of leaves with later shoots
                    # pitched at different angles to the support.
                    with g.at(0,-.067,-.014,foliage.uniform(-1.31,1.31)):
                        w=d*foliage.uniform(.29,.64)
                        length=foliage.uniform(.063,.158)
                        dz=foliage.uniform(-.121,.072)
                        mid=(0,-.59*length,dz*.52+.012)
                        tip=(0,-length,dz)
                        tint=foliage.choice(('leaf:#648440','leaf:#4a7534','leaf:#87a951',
                                             'leaf:#3e652d','leaf:#639241'))
                        g.geom([(0,0,0),(-w,-.41*length,dz*.36),(-w*.64,-.73*length,dz*.74),
                                tip,(w*.81,-.69*length,dz*.61),(w,-.36*length,dz*.24),mid],
                               [(6,k,(k+1)%6) for k in range(6)],tint)


def high_windows(g):
    # Local -Y faces west. Width 2.30 m and pitch .12 m instantiate the image ratios.
    for i in range(83):
        x=-4.92+.12*i
        spans=[(3.733,11.306)]
        if any(abs(x-u)<1.18 for u in (-2.55,2.336)):
            spans=[(3.733,6.161),(10.124,11.306)]
        for a,b in spans:
            # Board ends, plugged screw lines and a recessed joint. Retain
            # clear jambs at both openings. Scale follows the timber in W.
            joints=[z for z in (6.186,8.086,9.057,10.117) if a+.11<z<b-.11]
            for low,high in zip([a]+joints,joints+[b]):
                g.box(x,-.075,(low+high)/2,.113,.152,high-low-.007,
                      'wood_z:#c1a059' if i%4 else 'wood_z:#c8aa6c')
            for z in joints:
                g.box(x,-.137,z,.107,.012,.009,'wood:#805c39')
            for z in (3.906,6.106,7.972,8.474,9.621,10.185):
                if a<z<b:
                    g.beam((x,-.146,z),(x,-.154,z),.012,'steel:#87603a',8)
    for i in range(6):
        g.box(-1.92+i*.13,-.154,8.002,.002,.01,3.68,'metal:#9b8155')
    for x in (-2.55,2.336):
        g.box(x,.341,8.072,2.30,.043,3.76,'paint:#9f987a')
        for j in range(11):
            g.box(x+(j-5)*.205,.232,8.072,.185,.021,3.71,
                  'fabric:#999c85' if j%3 else 'fabric:#a09a7d')
        g.box(x,-.047,8.072,2.30,.012,3.79,'glass:#9b9475')
        for d in (-1.109,0,1.109):
            g.box(x+d,-.111,8.072,.113,.119,3.812,BLACK)
        for z in (6.21,7.604,8.255,10.055):
            g.box(x,-.115,z,2.313,.124,.115,BLACK)
        g.box(x,-.042,6.12,2.519,.342,.078,'metal:#49392b')
    g.box(0,-.081,11.338,10.03,.27,.052,STEEL)


def eastern_wing(g,old):
    """Storefronts in the background of W. Shallow returns, no lease depth inferred."""
    with g.at(13.47,7.721,0,-pi/2):
        w=15.63
        g.box(0,2.09,5.87,w,.193,11.74,CREAM)
        for side in (-1,1):
            g.box(side*(w/2-.051),1.021,5.87,.104,2.04,11.74,CREAM)
        for z in (.037,3.781,11.758):
            g.box(0,1.041,z,w,2.13,.128,'concrete:#94918c')
        g.box(0,.118,11.839,w,.491,.956,WALL)
        g.box(0,.048,12.329,w+.055,.411,.111,BLACK)
        with g.at(-2.79,0):
            high_windows(g)
        g.box(5.017,0,7.51,5.589,.145,7.633,CREAM)
        g.box(6.393,-.081,10.02,1.478,.022,.561,'metal:#544d47')
        for j in range(13):
            g.box(6.393,-.106,9.785+.039*j,1.452,.064,.017,'paint:#d9d9d7')
        for j in range(13):
            g.box(7.827,-.469,5.871+.119*j,.669,.097,.055,STEEL)
        g.box(7.827,-.523,6.619,.108,.131,1.64,BLACK)
        g.box(-2.29,-.177,4.431,11.043,.122,1.567,'metal:#191b1d')
        for k in range(22):
            g.box(-2.29,-.257,3.71+.068*k,11.041,.062,.026,'metal:#272524')
        g.box(7.457,-.049,7.987,.248,.168,6.971,'wood_z:#bf9159')
        for s in (-1,1):
            g.box(7.827+s*.343,-.503,6.626,.038,.122,1.672,'steel:#4a4f53')
        for j,width in enumerate((5.969,9.66)):
            x=(-4.83,2.983)[j]
            with g.at(x,0,.093):
                g.box(0,.048,3.891,width,.229,.654,BLACK)
                for k in range(9):
                    g.box(0,-.089,3.626+k*.064,width,.106,.026,'metal:#393d3f')
                g.box(0,-.143,3.172,width,.157,.849,'rubber:#07080a')
                g.box(0,-.242,2.774,width,.029,.038,'metal:#c5beb6' if not j else 'metal:#b31814')
                bay(g,width,2.769,door_w=1.826,door_h=2.599,opened=False,offset=-1.82 if not j else .421)
                for k in range(5):
                    g.box((k-2)*.944,.7,2.649,.773,.056,.047,LED)
                if not j:
                    # In W, folds can be seen beyond the closed door. Clear the
                    # opaque black sheet from the face of the glass, leave an
                    # opening in the curtains and keep the inner counter.
                    for side in (-1,1):
                        with g.at(-1.82,.287):
                            for ix in range(30):
                                a,b=ix/30,(ix+1)/30
                                def drape(u,h):
                                    t=1-h/2.561
                                    edge=.293+.337*sin(t*3.21)
                                    reach=1.032 if side<0 else 1.104
                                    x=side*(edge+(reach-edge)*u)
                                    y=.046*cos(u*10*pi)+.043*t*sin(u*7+side)
                                    return x,y,h+.046
                                for r in range(9):
                                    z0,z1=2.561*r/9,2.561*(r+1)/9
                                    g.face([drape(a,z0),drape(b,z0),drape(b,z1),drape(a,z1)],
                                           'fabric:#885548' if old else 'fabric:#71665d')
                    g.box(1.076,.361,1.333,width*.591,.031,2.641,'paint:#423438')
                    # The rear of this shallow shop is in shade behind the counter.
                    g.box(-1.58,1.836,1.72,2.71,.028,2.137,'wood_z:#54372d')
                    g.box(-1.82,-.044,1.251,1.644,.013,.088,'paint:#a12b21')
                    g.box(-.128,-.13,1.533,.653,.066,1.138,'paper:#c68a78')
                    for k in range(4):
                        g.box(-.18,-.166,1.084+.166*k,.486,.017,.097,
                              'paper:#7a3e2a' if k%2 else 'paper:#ded0b0')
                g.box(0,.997,2.821,width,2.,.132,'metal:#58524b')
                g.box(0,1.42,1.041,width*.766,.526,.93,'wood:#704a2f')
                g.box(0,1.42,1.523,width*.777,.575,.059,'stone:#b49b7e')
                if old:
                    if not j:
                        lettering(g,'特色海鲜',-.991,-.259,3.174,2.115,.467,'paint:#ffc832')
                        g.box(-.061,-.126,2.345,.302,.059,.213,'metal:#204584')
                        g.text('120',-.061,-.158,2.353,.228,.127,CREAM)
                    else:
                        # Slim graphic line and a non-branded tailored coat display.
                        g.box(-.614,-.233,3.107,1.054,.018,.029,STEEL)
                        g.box(-.643,-.232,3.179,1.194,.018,.028,STEEL)
                        polyline(g,[(-.38,-.239,3.321),(-.26,-.239,3.29),
                                    (-.161,-.239,3.333),(-.234,-.239,3.173),
                                    (-.186,-.239,3.057)],.016,'metal:#e5e2dc',6)
                        for k in range(4):
                            x1=.368+k*.204
                            g.box(x1,-.234,3.149,.153,.023,.024,'metal:#d6d4cf')
                            g.box(x1,-.234,3.215,.153,.023,.024,'metal:#d6d4cf')
                            g.box(x1-.069,-.234,3.184,.025,.023,.083,'metal:#d6d4cf')
                            g.box(x1+.068,-.234,3.178,.026,.023,.091,'metal:#d6d4cf')
                        for s in (-1,1):
                            u=1.011+s*1.482
                            g.box(u,.306,1.253,1.897,.092,2.506,'screen:#505974')
                            g.cyl(u,.131,.781,.022,1.563,STEEL,8)
                            g.box(u,.131,.157,.58,.335,.082,BLACK)
                            g.box(u,.126,1.469,.433,.156,.817,'fabric:#21232d')
                            g.cyl(u,.128,1.914,.078,.093,'wood_z:#483831',16)
                            g.box(u+.109,.038,1.718,.066,.01,.023,CREAM)
                            g.face([(u-.123,.041,1.873),(u,.041,1.531),
                                   (u+.121,.041,1.874)],'fabric:#eeebe1')
                            for ss in (-1,1):
                                g.beam((u+.21*ss,.11,1.78),(u+.281*ss,.13,1.069),
                                       .069,'fabric:#262738',12)
    grey_wing(g,old)


def grey_wing(g,old):
    """North-facing terraced shop wall and raking saw-toothed white solar screens."""
    rng=Random(879)
    with g.at(13.53,-9.043):
        # West return. W register approximately u=2810 near the corner.
        g.box(6.897,-3.347,7.31,13.788,6.677,14.62,WALL)
        g.box(6.897,-3.347,14.681,13.986,6.752,.108,BLACK)
        g.box(4.917,1.704,2.337,9.817,3.454,4.674,WALL)
        leg=['brick:#716f77','brick:#817f84','brick:#777980','brick:#797a82',
             'brick:#73777d','brick:#6c6d75','brick:#76767b']
        g.box(-.012,-3.345,7.322,.039,6.68,14.612,'stone:#7a7b80')
        # Brick joints read at 6–9 pixels per course in the full-size W reference.
        for k in range(139):
            z=3.154+.072*k
            x0=-.068 if k%2 else -.206
            for j in range(24):
                u=x0-.283*j
                if u< -6.56:continue
                g.face([(-.034,u-.136,z-.032),(-.034,u-.136,z+.032),
                        (-.034,u+.135,z+.032),(-.034,u+.135,z-.032)],rng.choice(leg))
        for z in (4.793,8.846,13.658):
            g.box(6.826,.054,z,13.816,.244,.135,'paint:#dad8d2')
        for z in (6.099,9.572,14.126):
            g.box(6.861,.045,z,13.627,.153,.91,'metal:#1e2529')
            for j in range(14):
                g.box(6.873,.134,z-.402+.061*j,13.617,.071,.023,'metal:#35343a')
            for j in range(14):
                g.box(.092+j*1.039,.146,z,.048,.081,.894,'metal:#22292a')
        for j in range(6):
            u=1.182+j*2.286
            with g.at(u,0,0,pi):
                g.box(0,-.07,11.815,1.771,.157,3.173,'smoked:#425965')
                g.box(.096,-.176,11.875,.051,.124,3.161,BLACK)
                prism(g,[(-.876,-1.115),(-.231,-1.115),(.932,-.124),(-.886,-.116)],
                      10.163,10.27,CREAM)
                prism(g,[(-.892,-1.095),(-.247,-1.095),(.949,-.126),(-.888,-.13)],
                      13.339,13.442,'paint:#e6e8ea')
                g.box(-.862,-.59,11.791,.083,1.104,3.164,CREAM)
                # The solid blades frame a slim dark daylight slit.
                for name,z0,z1 in [('lo',10.259,11.435),('hi',12.224,13.353)]:
                    prism(g,[(-.278,-1.13),(-.191,-1.131),(.942,-.152),(.911,-.066)],
                          z0,z1,CREAM)
                prism(g,[(-.278,-1.13),(-.191,-1.131),(.094,-.892),(.003,-.844)],11.43,12.237,CREAM)
                prism(g,[(.192,-.754),(.278,-.745),(.942,-.152),(.911,-.066)],11.43,12.237,CREAM)
                g.beam((-.009,-.852,11.415),(.276,-.746,12.237),.041,BLACK,5)
                for dz in (10.151,13.417):g.box(-.553,-1.138,dz,.735,.063,.064,'metal:#b8b4ba')
        # The narrow lower band remains nearer the centre of the alley.
        g.box(4.859,3.445,4.017,9.537,.16,.912,BLACK)
        for j in range(14):
            g.box(4.868,3.547,3.59+.066*j,9.552,.143,.024,'metal:#383537')
        for j in range(5):
            with g.at(.913+j*1.953,3.454,0,pi):
                g.box(0,-.116,2.784,1.904,.342,.645,'paint:#e2cdb5')
                g.box(0,-.09,1.296,1.848,.22,2.439,'smoked:#304956')
                g.box(0,-.214,1.31,.076,.088,2.45,BLACK)
                g.box(-.88,-.204,1.315,.096,.083,2.434,'wood_z:#8d573b')
                if not j%2 and old:
                    g.box(-.731,-.615,2.674,.114,.766,.967,'metal:#583654')
                    for z in (2.478,2.654,2.814,2.912):
                        g.box(-.663,-.611,z,.025,.57,.045,'paint:#dedbcb')
        with g.at(-.261,-3.84,0,-pi/2):
            g.box(0,0,1.623,5.392,.236,2.591,'paint:#e3c2c0' if old else WALL)
            g.box(0,0,.221,5.44,.344,.431,'granite:#4e4944')
            if old:
                # Text is unreadable in W. Suggest brush density only, without inventing content.
                for col in range(19):
                    for row in range(10):
                        u=-2.471+.269*col
                        z=.586+.231*row
                        for i in range(2):
                            x1=u+rng.uniform(-.067,.003)
                            z1=z+rng.uniform(-.081,.08)
                            a=rng.uniform(-1.3,1.3)
                            polyline(g,[(x1,-.131,z1),(x1+.065*cos(a),-.131,z1+.065*sin(a)),
                                        (u+rng.uniform(-.03,.084),-.132,z+rng.uniform(-.086,.065))],
                                     .0098,'paint:#ffdd9d',4)


def bamboo(g,rng):
    """Branched bamboo stems and thin draping leaves behind the brown stone wall."""
    for j in range(7):
        u=rng.uniform(-.6,.6)
        v=rng.uniform(-.106,.106)
        h=rng.uniform(2.843,4.253)
        tilt=rng.uniform(-.62,.62)
        g.beam((u,v,.326),(u+tilt,v,h),.018,'bark:#696a36',7)
        for k in range(8):
            z=h-.105-.149*k
            x=u+tilt*z/h
            angle=rng.uniform(0,tau)
            length=rng.uniform(.414,.853)
            dx,dy=length*cos(angle),length*sin(angle)
            pts=[(x,v,z),(x+dx*.4,v+dy*.4,z+.10),(x+dx,v+dy,z-.136)]
            polyline(g,pts,.009,'bark:#6a6a34',4)
            for t in range(10):
                r=(t+.5)/10
                a=angle+(-1)**t*rng.uniform(.381,1.248)
                l=rng.uniform(.188,.44)
                xx=x+dx*r
                yy=v+dy*r
                zz=z+.119*sin(pi*r)-.14*r*r
                color=rng.choice(('leaf:#45632c','leaf:#61783a','leaf:#7a9451','leaf:#3d542b'))
                for side in (-1,1):
                    leaf=[(xx+l*.52*cos(a)+side*.034*sin(a),
                            yy+l*.52*sin(a)-side*.034*cos(a),zz-.047),
                            (xx+l*cos(a),yy+l*sin(a),zz-l*.757),
                            (xx+l*.514*cos(a),yy+l*.514*sin(a),zz-.071),(xx,yy,zz)]
                    # Fan diagonals run from blade edge to midrib. Both halves
                    # share only the midrib edges, with no duplicate triangles.
                    g.face(leaf if side>0 else [leaf[0],leaf[3],leaf[2],leaf[1]],color)


def trellis(g):
    rng=Random(20161006)
    with g.at(8.779,-7.172,a=-pi/2):
        for i in range(6):
            u=(i-2.5)*.661
            for s in (-1,1):
                g.box(u+s*.314,0,1.39,.028,.037,2.51,'metal:#614b2c')
            for j in range(6):
                z=.302+j*.392
                g.beam((u-.302,0,z-.114),(u+.303,0,z+.112),.012,GOLD,6)
                if j%2==0:
                    g.beam((u-.303,0,z+.269),(u+.302,0,z+.059),.012,GOLD,6)
            if i in (0,2,3,5):
                for j in range(36):
                    x=u+.089*sin(j*.28)
                    z=.279+.068*j
                    g.beam((x,0,z),(u+.089*sin(j*.28+.28),0,z+.068),.008,'bark:#594328',4)
                    for s in (-1,1):
                        c=rng.choice(('leaf:#61712f','leaf:#38562b','leaf:#3f592a','leaf:#879659'))
                        g.face([(x,0,z),(x+.086*s,-.054,z+.016),
                                (x+.126*s,-.066,z-.085),(x+.05*s,-.068,z-.057)],c)
        g.box(0,0,2.659,4.061,.059,.068,'metal:#714c2d')


def service_side(g,old):
    """The grey yard wall, pipework, scuffed paint and hand cart visible in Q03.
    The wall is west of the retained tree planter. Its ground contact therefore
    projects a little above the Q03 reference. No door to an invented room."""
    with g.at(-9.62,0,0,pi/2):
        g.group('F3 · 古泉 · 西侧院墙与管线推演')
        g.box(0,0,2.225,20.61,.212,4.45,'plaster:#686d74')
        g.box(0,-.015,3.257,20.641,.255,.397,'plaster:#817468')
        g.box(0,0,4.439,20.672,.304,.091,BLACK)
        g.box(0,-.116,.061,20.615,.049,.117,'stone:#383538')
        for u in (-7.734,-1.149):
            g.box(u,-.141,1.154,1.307,.154,2.308,
                  'metal:#a8a6a5' if u> -2 else 'metal:#3b3433')
            for s in (-1,1):
                g.box(u+s*.676,-.178,1.151,.061,.085,2.306,BLACK)
                g.box(u+s*.629,-.228,1.139,.025,.012,2.258,STEEL)
                g.box(u+s*.044,-.237,1.012,.026,.051,.186,'metal:#464547')
            g.box(u,-.236,1.14,.014,.027,2.27,'metal:#868382')
            g.box(u,-.157,2.318,1.429,.117,.067,BLACK)
        for x in (-6.351,-.379,1.905):
            g.box(x,-.129,2.07,.134,.059,3.838,'plaster:#50555b')
        for x in (-7.873,-6.104,2.614,3.424):
            turns=[(x-.471,-.139,3.094),(x-.195,-.151,2.449),
                (x-.104,-.162,2.089),(x+.064,-.158,1.891),
                (x+.329,-.165,1.967),(x+.478,-.13,2.38)]
            polyline(g,turns,.011,'rubber:#333433',6)
        polyline(g,[(3.169,-.242,4.36),(3.183,-.231,1.691),
                    (3.194,-.241,.697),(3.123,-.207,.381),
                    (2.916,-.192,.265),(2.704,-.149,.251)],.041,
                    'metal:#70716e',9)
        for z in (.743,1.42,2.048,2.953):
            g.cyl(3.18,-.235,z,.052,.039,STEEL,10)
            g.box(3.18,-.179,z,.126,.136,.041,BLACK)
        for s in (-1,1):
            x=-1.147+s*.707
            g.cyl(x,-.178,1.481,.021,2.907,STEEL,9)
        if not old:return
        g.group('F3 · 古泉 · Q03 手推车与墙面磨蚀推演')
        rng=Random(384)
        for sign in (-1,1):
            for _ in range(48):
                x=rng.uniform(4.1,9.548) if sign==1 else rng.uniform(-8.1,-7.51)
                z=rng.uniform(.039,1.171)
                c=rng.choice(('paint:#878789','paint:#94918b',
                              'plaster:#aaa59e','paint:#7f8084'))
                y=-.11 if sign==1 else -.221
                tip=[(x,y,z)]
                for j in range(4):
                    u,_,v=tip[-1]
                    tip.append((u+rng.uniform(-.037,.18),y,v+rng.uniform(-.021,.098)))
                polyline(g,tip,rng.uniform(.004,.012),c,4)
        for x in (-4.554,1.014):
            g.box(x,-.126,1.415,.611,.022,.328,'paper:#354e51')
            g.box(x-.145,-.138,1.357,.304,.006,.031,'paper:#222a30')
        # Narrow angle-iron frame with small wheels. Wheelbase from the image only.
        with g.at(-3.318,-.772,.016):
            c='metal:#2f6373'
            for y in (-.278,.278):
                for z in (.33,1.232):
                    g.box(0,y,z,2.209,.026,.032,c)
                polyline(g,[(-1.086,y,.246),(-1.162,y,1.669),(-1.085,y,1.735),
                             (1.087,y,1.735),(1.164,y,1.628),(1.113,y,.243)],.015,c,7)
                g.beam((-1.09,y,.285),(-1.592,y,.925),.016,c,7)
                for x in (-.987,.99):
                    g.beam((x,y-.025,.157),(x,y+.025,.157),.151,'rubber:#242523',16)
                    g.beam((x,y-.033,.157),(x,y+.033,.157),.115,c,14)
                    g.beam((x,y-.04,.157),(x,y+.04,.157),.034,STEEL,10)
            for x in (-1.592,):
                g.box(x,0,.913,.031,.631,.036,c)
            for j in range(10):
                g.box((j-4.5)*.224,0,.328,.031,.584,.036,c)


def far_shop(g,old):
    """The recessed yellow storefront at the east end of the visible sightline.
    Use shop glazing, a horizontal grille, slender handwritten panels and masonry
    returns. There is no reliable wording for the small panels in the distance."""
    with g.at(24.666,-2.952,a=-pi/2):
        warm='plaster:#d9a13c' if old else CREAM
        g.box(0,1.177,4.169,8.112,.162,8.338,warm)
        g.box(0,.554,7.659,8.112,1.091,1.384,WALL)
        for k in range(3):
            for j in range(27):
                g.box((j-13)*.297,.001,7.988+.107*k,.291,.026,.093,'brick:#5d6064')
        for j in range(5):
            x=(j-2)*1.979
            g.box(x,.524,3.542,.237,1.148,7.093,warm)
            g.box(x,-.094,1.391,.121,.126,2.716,'metal:#a67339')
            g.box(x,-.101,.197,.242,.138,.358,'stone:#976b46')
        for x in (-2.968,-.989,.989,2.968):
            with g.at(x,0,.051):
                g.box(0,.119,1.313,1.821,.075,2.452,'metal:#33322f')
                g.box(0,.078,1.246,1.744,.026,2.381,'smoked:#749693')
                g.box(0,.041,1.295,.053,.059,2.448,'steel:#837d73')
                for k in (-.093,.093):
                    g.cyl(k,-.028,1.153,.016,1.22,STEEL,8)
                    g.box(k,-.026,1.748,.021,.096,.027,STEEL)
                    g.box(k,-.026,.575,.021,.096,.027,STEEL)
                g.box(0,-.011,3.678,1.847,.119,1.684,warm)
                g.box(0,-.106,4.002,1.177,.074,.912,BLACK)
                g.box(0,-.151,4.003,1.058,.03,.832,'smoked:#718488')
                g.box(0,-.182,3.996,.067,.036,.912,BLACK)
                for k in (3.59,3.921,4.378):
                    g.box(0,-.193,k,1.206,.046,.047,'metal:#d4a67d')
                if old:
                    for k in (3.761,4.186):
                        g.box(0,-.211,k,.787,.02,.121,'paint:#627c35')
                        g.box(0,-.223,k+.014,.451,.011,.038,'paint:#eeb24e')
                for j in range(7):
                    g.box(0,.053,5.288+.113*j,1.806,.093,.058,'metal:#383c40')
                g.box(0,.027,2.612,1.849,.151,.246,'metal:#94784f')
        g.box(0,-.24,2.797,8.235,.571,.095,STEEL)
        g.box(0,-.178,4.851,8.235,.441,.172,'metal:#20212a')
        if old:
            # Orange band visible through the open rafter slots. No brand asserted.
            g.box(-.645,-.469,6.748,3.862,.641,.973,'paint:#ce4b25')
            for i in (-1,1):
                g.box(-.645+i*1.931,-.812,6.751,.037,.066,.978,'metal:#70413a')
            for k in range(3):
                g.box(-.563+.349*k,-.797,6.709,.174,.025,.574,
                      'paint:#d59e75' if k==2 else 'paint:#dfd3c3')
        g.box(0,-.18,7.309,8.26,.316,.166,'metal:#9b8877')
        g.box(0,-.227,7.718,8.115,.024,.708,'glass:#adcccc')
        g.box(0,-.261,8.096,8.215,.036,.033,STEEL)
        for i in range(6):
            g.box((i-2.5)*1.611,-.262,7.694,.027,.054,.789,STEEL)
    # Short street segment, partly visible beside the eastern plaque.
    with g.at(16.72,-2.657):
        rng=Random(649)
        for i in range(28):
            for j in range(10):
                g.box((i-13.5)*.571,(j-4.5)*.581,.0096,.565,.576,.0025,
                      rng.choice(('stone:#a59889','stone:#a69b8f','stone:#9b9388')))
        for s in (-1,1):
            g.box(0,s*2.022,.013,15.89,.152,.004,'stone:#72695e')


def backdrop(g,old):
    rnd=Random(466)
    g.group('F3 · 古泉 · 东侧门窗和灰砖背景推演')
    eastern_wing(g,old)
    service_side(g,old)
    g.group('F3 · 古泉 · 东巷尽端与橙色横牌推演')
    far_shop(g,old)
    g.group('F3 · 古泉 · 花格屏和地面衔接推演')
    g.box(2.87,0,.004,28.864,22.913,.009,'stone:#b5b0a5')
    trellis(g)
    for i in range(4):
        with g.at(13.297,-10.773-1.389*i,a=-pi/2):bamboo(g,rnd)
    if old:
        g.group('F3 · 古泉 · 2016 照片所见绿墙与灯笼 · 延续推演')
        with g.at(8.042,7.357,0,-pi/2):vertical_garden(g,rnd)
        for x,y in ((10.328,5.455),(10.771,-5.42)):
            with g.at(x,y):cycad(g,rnd)
        g.box(12.272,12.49,.026,2.568,5.79,.011,'fabric:#922b26')
        g.box(15.213,-3.57,.022,15.77,1.49,.007,'fabric:#bd271c')
        g.box(10.237,-8.774,.021,1.256,7.94,.007,'fabric:#bc261c')
        for x,y in ((10.661,7.423),(10.904,2.923)):
            g.cyl(x,y,3.733,.022,.559,'bronze:#9d642c',9)
            lantern(g,x,y,3.416,1.019)
        g.beam((10.661,7.423,4.017),(10.904,2.923,4.017),.019,BLACK,7)
        g.beam((10.457,-5.482,3.234),(21.968,-5.482,3.234),.012,BLACK,5)
        for j in range(10):
            x=10.563+1.199*j
            g.cyl(x,-5.482,3.024,.009,.453,GOLD,6)
            lantern(g,x,-5.482,2.774,.929)
        for i in range(5):
            x=9.921+i*3.27
            g.beam((x,.671,3.633),(x,-5.732,3.633),.008,BLACK,5)
            for j in range(5):
                y=-.853-j*1.17
                g.cyl(x,y,3.419,.012,.412,GOLD,6)
                lantern(g,x,y,3.044,.891)
        # Three lower, short strings that are visible between the trees in W.
        # Confined to the old temporary set; no ornaments copied into September.
        for x in (11.82,15.09,18.36):
            g.beam((x,-2.33,3.01),(x,-5.482,3.01),.006,BLACK,5)
            for j in range(4):
                y=-2.504-.856*j
                g.cyl(x,y,2.862,.007,.296,GOLD,6)
                lantern(g,x,y,2.571,.704)

"""Hualian retail threshold. Furnishings are replaceable illustrative layouts."""
from clock_shared import *
from clock_bow import BASELINE, LEFT, RIGHT, FRONT, point, curve, ribbon
STONE=('granite:#afa7a0','granite:#aaa39c','granite:#b7afa9','granite:#a9a39b')
DARKSTONE=('granite:#312a29','granite:#393131','granite:#342b29','granite:#372f2e')
CLEAR='glass:#d9f3ef'
HONEY='wood:#704633'
CARAMEL='leather:#b37549'
BEIGE='leather:#c8ac8a'
TRAY='fabric:#776456'
PEARL='ceramic:#dbd7cb'
GLINT='mirror:#eee8e1'
NUT='wood_z:#44271f'
SIGN='metal:#242d32'
WARM='screen:#ffe5a9'
GLOW='screen:#ffefdb'
LOGO='metal:#f9c53e'
ENTRY=-.65
TOP=3.827-BASELINE

def door(g,w,h,frame_color=BRASS,mark=''):
    """Two bypassing telescopic leaves, shown open, no threshold across the opening."""
    span=w/4
    for side in (-1,1):
        x=side*(w/2-.065)
        g.box(x,0,h/2,.129,.19,h,frame_color)
        g.box(x-side*.071,-.079,h/2,.02,.052,h,BLACKAL)
    g.box(0,0,h-.072,w,.212,.141,frame_color)
    g.box(0,0,h-.568,w,.183,.097,frame_color)
    for i in range(4):
        x=(i-1.5)*span
        g.box(x,.015,h-.332,span-.044,.019,.349,CLEAR)
        if i!=3:
            g.box(x+span/2,.022,h-.326,.051,.105,.406,frame_color)
    if mark:
        g.text(mark,0,-.102,h-.335,w*.47,.234,WHITE)
    bevel(g,0,-.046,h-.698,w-.119,.286,.245,frame_color,.012)
    g.box(0,-.191,h-.792,w-.182,.018,.032,INK)
    bevel(g,0,-.213,h-.659,.331,.115,.096,BLACK,.017)
    g.box(0,-.276,h-.67,.207,.016,.036,INK)
    g.box(.11,-.277,h-.67,.009,.014,.009,'light:#53e39a')
    hh=h-.835
    for s in (-1,1):
        for j in range(2):
            x=s*(span*1.438-j*.239)
            y=-.012+j*.133
            ww=span-.118
            g.box(x,y,hh/2+.024,ww,.016,hh-.045,CLEAR)
            for xx in [x-ww/2,x+ww/2]:
                g.box(xx,y,hh/2,.042,.084,hh,frame_color if j else BLACKAL)
            for zz in [.075,hh-.035]:
                g.box(x,y,zz,ww,.067,.073,frame_color)
            for zz in [.921,.984]:
                g.box(x,y-.015,zz,ww-.06,.01,.022,AL)
            if not j:
                g.box(x,0,.032,ww+.056,.197,.055,frame_color)
            else:
                for k in (-1,1):
                    g.box(x+s*(ww/2-.061),y-.066,hh-.076,.054,.079,.106,frame_color)
                g.box(x,y-.017,1.337,.24,.027,.167,'paper:#a64637')
                g.text('自动',x,y-.034,1.342,.208,.094,'paper:#f8eecc')
            for u in (x-.21,x+.21):
                g.cyl(u,y,.164,.014,.082,SILL,8)
    for s in (-1,1):
        # A narrow stainless foot guard on the fixed pane.
        x=s*(w*.5-.459)
        for y in (-.212,.394):
            for u in (x-.283,x+.283):
                g.cyl(u,y,.263,.022,.51,STEEL)
                g.cyl(u,y,.037,.057,.049,STEEL)
            g.beam((x-.283,y,.518),(x+.283,y,.518),.026,STEEL,12)

def shell_window(g,w,h,n=4,shutters=False):
    for i in range(n):
        x=w*((i+.5)/n-.5)
        if shutters:
            c=BRASS if i%2 else SILL
            g.box(x,.055,h/2,w/n-.071,.113,h-.087,'metal:#867b6b')
            for k in range(18):
                g.box(x+(k-8.5)*w/n/18,-.007,h/2,.044,.077,h-.114,
                      c if k%4==1 else 'metal:#beb4a0')
        else:
            g.box(x,.034,h/2,w/n-.049,.02,h-.083,CLEAR)
            g.box(x,.009,h*.816,w/n,.055,.061,BLACKAL)
        for zz in (.072,h-.082):
            g.box(x,.041,zz,w/n,.177,.139,BLACKAL)
    for j in range(n+1):
        x=w*(j/n-.5)
        g.box(x,.019,h/2,.063,.143,h,BLACKAL)
        g.box(x,-.057,h/2,.032,.013,h,BRASS)

def plinth(g):
    g.group('C3 · 华联 · 商厦门前铺地与石阶')
    rng=Random(522518)
    # An uninterrupted flat forecourt. Treads are built horizontally with real risers.
    g.box(-.71,-8.927,-.056,33.321,24.55,.135,'granite:#756e66')
    for j in range(40):
        for i in range(28):
            x=-17.332+(i+.5)*1.187
            y=-21.115+(j+.5)*.61
            if y>1.14 and abs(x)<9.13:continue
            c=rng.choice(STONE) if i not in (9,18) and j not in (4,21,30) else GREY
            g.box(x,y,.021,1.18,.604,.027,c)
    for sign in (-1,1):
        for i in range(27):
            x=ENTRY+sign*4.757
            y=-20.782+i*.724
            g.box(x,y,.038,.269,.709,.008,'granite:#82796f')
            g.box(x+sign*.212,y,.038,.091,.709,.008,'granite:#877a71')
            if i%7==3:
                g.cyl(x,y,.051,.109,.026,STEEL,22)
                g.cyl(x,y,.064,.094,.006,'metal:#696c67',22)
                g.cyl(x,y,.068,.074,.004,'ceramic:#dadecd',22)
    for j in range(3):
        z=BASELINE-(2-j)*.104
        front=-1.612+j*.367
        rear=3.971
        g.box(-.85,(front+rear)/2,z-.075,33.933,rear-front,.138,GREY)
        for k in range(29):
            x=-.85+(k-14)*1.17
            g.box(x,front+.172,z-.023,1.165,.397,.046,STONE[(k+j)%4])
            g.box(x,front+.015,z-.081,1.164,.036,.075,GREY)
            for s in range(3):
                g.box(x,front+.034+s*.024,z+.001,1.151,.01,.002,GROUT)
    g.box(ENTRY,.445,BASELINE-.045,22.46,1.932,.09,GREY)
    for i in range(13):
        for j in range(3):
            g.box(ENTRY+(i-6)*1.14,-.385+j*.71,BASELINE+.003,1.134,.702,.008,STONE[(i+j)%4])
    g.box(ENTRY,-.251,BASELINE+.012,3.791,.823,.015,'fabric:#303236')
    for i in range(53):
        g.box(ENTRY+(i-26)*.071,-.25,BASELINE+.021,.011,.793,.006,STEEL)

def band(g):
    g.group('C3 · 华联 · 深色基座与壁柱')
    for x,h,w,d,col in [(10.742,.196,.89,.177,BASE),(10.538,.216,.823,.16,DARK),
                        (10.344,.176,.668,.124,BASE),(10.189,.171,.526,.222,DARK),
                        (8.826,.173,.652,.167,BASE),(8.659,.147,.718,.167,DARK),
                        (8.51,.172,.537,.135,BASE),(4.077,.176,.352,.137,BASE)]:
        ribbon(g,x,h,w,col,d)
    for p,q in zip(FRONT,FRONT[1:]):
        with frame(g,p,q) as w:
            panels(g,0,-.203,9.458,w,1.347,2,2,DARKSTONE,t=.083)
            g.box(0,.268,6.362,w+.102,.338,4.523,BASE)
            g.box(0,.117,7.746,w+.073,.426,1.377,DARK)
    for x in [LEFT,-14.53,-10.682,-4.415,3.08,10.91,15.56]:
        y=curve(x)
        a=atan2(curve(x+.026)-curve(x-.026),.052)
        with g.at(x,y,0,a):
            g.box(0,.142,6.401,.901,.862,4.592,BASE)
            trim(g,0,-.309,7.737,.353,.469,.074,.054,CAP)
            g.box(0,-.349,7.737,.193,.041,.241,GASKET)
            for z,w,h in [(4.204,.978,.168),(4.389,.841,.216),(7.146,.948,.123),
                          (8.116,.973,.135),(8.362,1.053,.145)]:
                g.box(0,-.029,z,w,.668,h,DARK)
    # Right-hand shrine-shaped upper window.
    with frame(g,point(11.405),point(15.388)) as w:
        g.box(0,-.152,5.46,w,.104,2.518,INK)
        disc(g,0,-.147,6.524,1.202,.142,INK)
        ring_xz(g,0,-.191,6.525,1.122,1.286,.166,DARK,32,0,pi)
        curtain(g,0,-.223,5.399,w-.27,2.12,3,2,[DGLASS],GASKET)
        disc(g,0,-.266,6.306,.367,.121,CAP)
        g.box(0,-.255,5.612,.734,.133,1.407,CAP)
        disc(g,0,-.338,6.308,.101,.061,BASE,12)

def watch_face(g,r,cold=False):
    # Clock illustration built in relief. The same dial is used on small display watches.
    case=STEEL if cold else BRASS
    disc(g,0,0,0,r,.148*r,case,40)
    disc(g,0,-.079*r,0,r*.89,.021*r,PEARL,36)
    ring_xz(g,0,-.089*r,0,r*.827,r*.878,.025*r,case,32)
    for k in range(12):
        a=k*pi/6
        span(g,(.686*r*sin(a),.686*r*cos(a)),(.8*r*sin(a),.8*r*cos(a)),
             -.109*r,.044*r,.022*r,INK)
    for a,l in [(-.99,.481),(1.05,.718)]:
        span(g,(0,0),(r*l*sin(a),r*l*cos(a)),-.134*r,.047*r,.026*r,case)
    disc(g,0,-.149*r,0,.052*r,.034*r,BLACKAL,10)
    disc(g,0,-.183*r,0,.805*r,.012*r,CLEAR,28)

def old_signs(g):
    g.group('C3 · 华联 · 2017 钟表橱窗与广告')
    for i,(a,b) in enumerate([(-10.252,-4.865),(-3.978,2.656),(3.521,10.463)]):
        with frame(g,point(a),point(b)) as w:
            g.box(0,-.204,5.573,w,.199,2.953,SIGN)
            trims=['metal:#383b44','paper:#c6c5bf','paper:#a2a8ad']
            g.box(0,-.311,5.574,w-.117,.027,2.831,trims[i])
            trim(g,0,-.331,5.573,w-.027,2.92,.066,.08,'metal:#655754')
            if i==0:
                ring_xz(g,0,-.369,5.64,.721,.881,.093,'metal:#d5dfd9',48)
                for k in range(6):
                    a=k*pi/3
                    disc(g,.241*cos(a),-.422,4.843+.221*sin(a),.148,.168,PEARL,10)
                disc(g,0,-.512,4.835,.229,.132,AL,10)
            elif i==1:
                lettering(g,'IWC',-1.657,-.376,5.036,1.376,.593,INK,.018)
                lettering(g,'SCHAFFHAUSEN',-1.657,-.376,4.644,1.884,.114,INK)
                g.text('万国表',-1.657,-.377,6.248,1.433,.327,INK)
                for s in (-1,1):
                    g.box(1.354,-.362,5.573+s*.915,1.334,.055,.973,'leather:#342520')
                with g.at(1.354,-.49,5.573):watch_face(g,1.119)
            else:
                lettering(g,'Cartier',-.104,-.378,5.543,5.423,1.323,'metal:#4e4e52',
                          .025,shear=.212,bold=False)
            g.box(0,-.561,7.103,w,.631,.086,BLACKAL)
            g.box(0,-.784,7.053,w-.157,.055,.024,'ceramic:#f6ebe1')
    for a,b in [(-18.481,-14.851),(-14.092,-10.935)]:
        with frame(g,point(a),point(b)) as w:
            curtain(g,0,-.031,5.572,w,2.868,3,2,('metal:#315458','metal:#304448'),GASKET)

def new_signs(g):
    g.group('C3 · 华联 · 2025 调改招牌 · 位置推定')
    for j,(a,b,words) in enumerate([(-18.46,-14.896,'家居'),(-14.01,-11.085,'家电'),
                                (-10.208,-4.873,'生活电器'),(-3.974,2.65,'苏宁易购'),
                                (3.537,10.474,'手机数码')]):
        with frame(g,point(a),point(b)) as w:
            panels(g,0,-.312,5.589,w,2.95,3,2,
                   ('metal:#282d31','metal:#252932','metal:#31323a'),t=.107)
            g.box(0,-.397,4.231,w,.215,.171,LOGO)
            g.box(0,-.406,6.974,w,.215,.19,LOGO)
            if j!=3:
                g.text(words,0,-.34,5.638,w*.689,.791,AL)
            else:
                g.text(words,-.807,-.338,5.763,w*.583,1.022,LOGO)
                lettering(g,'Pro',w*.34,-.38,5.722,1.558,.811,GLOW,.117,shear=.08)
                g.text('超级旗舰店',-.621,-.345,4.873,2.403,.261,WHITE)
    with frame(g,point(11.307),point(15.393)) as w:
        g.box(0,-.482,4.826,w,.34,.962,'metal:#15473a')
        lettering(g,'星巴克',0,-.672,4.814,2.47,.622,GLOW,.038)

def shops(g,year):
    plinth(g)
    band(g)
    (old_signs if year=='2017' else new_signs)(g)
    g.group('C3 · 华联 · 落地窗与自动门')
    with g.at(0,0,BASELINE):
        with g.at(ENTRY,-.021):
            door(g,6.684,TOP,BRASS if year=='2017' else BLACKAL)
            for s in (-1,1):
                panels(g,s*3.746,.027,TOP/2,.794,TOP,1,5,DARKSTONE,t=.254)
            g.box(0,-.403,TOP+.11,7.948,1.46,.214,DARK)
            g.box(0,-.989,TOP-.029,7.422,.082,.046,GLOW)
            for s in (-1,1):
                g.box(s*3.723,-.073,TOP/2,.832,.279,TOP,BASE)
                for z in (.112,.316,3.021,3.292):
                    g.box(s*3.723,-.116,z,.923,.446,.128,DARK)
        for i,(a,b) in enumerate([(-18.65,-14.52),(-14.52,-10.618),(-10.618,-4.72),
                                  (3.42,10.929),(10.929,15.54),(15.54,RIGHT)]):
            with frame(g,point(a),point(b)) as w:
                old=year=='2017' and i<3
                bottom=.251 if old else .088
                height=TOP-.457 if old else TOP-.102
                if i in (0,1,5):g.box(0,.291,TOP/2,w,.091,TOP,'metal:#433733')
                with g.at(0,.089,bottom):
                    shell_window(g,w-.67,height,3 if w>4 else 2,old)
                if i>=3:
                    g.box(0,-.096,TOP-.217,w-.665,.289,.432,BASE)
                    if year=='2017' and i==3:
                        lettering(g,'Cartier',0,-.255,TOP-.192,2.134,.391,BRASS,.018,shear=.122)
                for side in (-1,1):
                    x=side*(w/2-.159)
                    panels(g,x,-.116,TOP/2,.336,TOP,1,10,
                           STONE if old else DARKSTONE,t=.205,gap=.017)
                    g.box(x,-.011,.107,.422,.572,.214,BASE)
                g.box(0,.011,.094,w,.354,.182,BASE)
                if old:
                    for j in range(4):
                        g.box(0,-.186,TOP-.093-.106*j,w,.31,.09,STONE[j])
                if i==4:
                    g.box(0,2.43,TOP/2,w+.14,.213,TOP,HONEY)
                    for k in range(5):
                        g.box(0,2.227,.69+.488*k,w,.426,.107,WOOD)
                        g.box(0,2.001,.688+.488*k,w-.188,.021,.042,GLOW)
                    g.area(0,1.169,TOP-.129,w*.823,1.441,85,3150)
        # Short returns ensure that the recessed central portal and the curved side windows meet.
        for x in (-4.674,3.434):
            g.box(x,.366,TOP/2,.282,1.101,TOP,BASE)


def common(g,old):
    """Floor plates, shop lighting, soffit, linear diffusers, skirting and sidewalls."""
    base='marble:#b9a78e' if old else 'tile:#b9bab8'
    tones=['marble:#ded4c6','marble:#e2dacd','marble:#d9d0c2'] if old else [
        'tile:#d6d4cc','tile:#dbd7d3','tile:#d1d0cd']
    walnut='wood:#683d27' if old else 'metal:#494b4d'
    # Single sales room behind both former advertising bays.
    for i in range(18):
        for j in range(14):
            x=(i-8.5)*1.16
            y=.313+(j+.5)*1.126
            if y<curve(x)+.15 and abs(x)>4:continue
            g.box(x,y,.011,1.155,1.122,.018,tones[(i+j*7+i*j*5)%3])
    for x in (-10.412,10.412):
        g.box(x,9.08,TOP*.5,.138,14.591,TOP,base)
        g.box(x*.991,9.08,.097,.087,14.611,.151,walnut)
    g.box(0,16.04,TOP*.5,20.69,.28,TOP,ECRU)
    g.box(0,9.234,TOP-.051,20.687,13.57,.094,INK)
    g.box(0,1.429,TOP-.047,17.411,2.18,.078,ECRU)
    for i in range(9):
        for j in range(7):
            x=(i-4)*2.30
            y=2.531+(j+.5)*1.912
            g.box(x,y,3.364,2.291,1.898,.101,ECRU if old else SIGN)
        if i%2==0:
            g.box(x,9.091,3.254,.177,13.146,.151,walnut)
            for k in range(10):
                yy=3.209+1.311*k
                g.box(x,yy,3.157,.068,1.241,.046,LIGHT)
    for x in (-8.381,-3.632,2.833,7.613):
        g.box(x,8.97,3.256,.074,12.911,.093,GASKET)
        for j in range(7):
            y=3.311+j*1.838
            g.box(x,y,3.17,.157,.088,.121,BLACKAL)
            g.cyl(x,y,3.064,.095,.163,BLACKAL)
            g.cyl(x,y,2.979,.083,.013,LIGHT,16)
    for y in (4.426,11.805):
        for x in (-5.61,.141,5.404):
            g.box(x,y,3.305,1.182,.611,.082,INK)
            for j in range(16):
                g.box(x,y+.0352*(j-7.5),3.253,1.151,.018,.026,AL)
    for x in (-6.33,-.571,5.537):
        for y in (2.871,8.081,13.292):
            g.area(x,y,2.936,4.671,3.891,144 if old else 207,3475 if old else 4080)
    # Two structural columns frame the centre aisle.
    for x in (-7.181,6.066):
        g.box(x,7.827,1.627,.623,.604,3.251,base)
        for k in (-1,1):
            g.box(x+k*.284,7.505,1.629,.034,.092,3.219,BRASS if old else STEEL)
        bevel(g,x,7.827,.147,.737,.728,.242,walnut,.016)
    # Right window display; keep a clear path between the central doors and the till.
    for x in (5.244,8.626):
        g.box(x,curve(x)+.391,.113,2.113,.602,.192,base,atan2(x,26.891))
    for side in (-1,1):
        with g.at(side*10.32,8.811,0,-side*pi/2):
            panels(g,0,.024,1.591,13.646,3.171,7,1,
                   (NUT if old else 'wood_z:#9c7958',),t=.055)
            g.box(0,-.11,3.14,13.458,.43,.113,walnut)
            g.box(0,-.183,3.068,13.417,.056,.044,LIGHT)
    # Counter and a display monitor with two cables disappearing into the worktop.
    with g.at(-.727,12.932):
        bevel(g,0,0,.524,4.276,.912,1.005,HONEY if old else SIGN,.026)
        panels(g,0,-.483,.564,4.106,.809,7,1,
               (NUT if old else 'metal:#373a3d',),t=.024)
        bevel(g,0,0,1.035,4.396,.987,.089,'marble:#eadfce',.018)
        g.box(0,-.477,.962,4.211,.027,.026,WARM)
        for x in (-1.053,1.053):
            bevel(g,x,.096,1.106,.397,.266,.04,SILL)
            g.box(x,.137,1.214,.088,.043,.233,AL)
            bevel(g,x,.156,1.369,.602,.066,.357,BLACK,.012)
            g.box(x,.193,1.369,.541,.016,.304,'screen:#789496')
            g.box(x,.106,1.364,.258,.041,.056,BLACKAL)
            strip(g,[(x+.043,.118,1.314),(x+.161,.089,1.198),
                      (x+.271,.122,1.139),(x+.283,.199,1.073)],.007,INK,6)
            bevel(g,x,.349,1.099,.472,.137,.03,BLACK)
    with g.at(0,15.808):
        panels(g,0,-.102,1.591,20.711,3.134,18,1,(NUT if old else SIGN,),t=.053)
        if old:
            lettering(g,'IWC',-.661,-.16,2.106,2.813,.823,BRASS,.038)
            lettering(g,'SCHAFFHAUSEN',-.661,-.17,1.636,2.384,.177,BRASS,.016)
        else:
            g.text('苏宁易购',-.832,-.181,2.091,3.067,.761,LOGO)
            lettering(g,'Pro',1.359,-.2,2.09,1.122,.624,GLOW,.029,shear=.119)

def little_watch(g,i):
    case=[BRASS,STEEL,GILT,STEEL][i%4]
    strap=[NUT,'leather:#3c2422',BLACK,'leather:#703d2f'][i%4]
    g.box(0,.014,0,.077,.043,.147,BEIGE)
    g.box(0,.014,-.081,.097,.061,.021,BRASS)
    g.box(0,-.011,0,.022,.009,.129,strap)
    for y in (-.031,.031):g.box(0,-.018,y,.027,.006,.006,case)
    g.box(0,-.017,.061,.027,.004,.008,case)
    disc(g,0,-.02,0,.027,.011,case,16)
    disc(g,0,-.027,0,.023,.005,PEARL if i%3 else 'ceramic:#252427',16)
    for a in (-.941,1.012):
        span(g,(0,0),(.018*sin(a),.018*cos(a)),-.032,.0019,.001,case)
    for k in range(4):
        a=k*pi/2
        span(g,(.017*sin(a),.017*cos(a)),(.022*sin(a),.022*cos(a)),
             -.031,.002,.001,case)
    g.box(.029,-.018,0,.004,.006,.007,case)
    # Deliberately blank ticket. No unsupported item price.
    g.box(0,-.043,-.069,.066,.012,.027,'paper:#ece3d5')
    g.box(0,-.051,-.072,.041,.002,.003,'paper:#463124')

def watch_case(g,w=2.418,seed=0):
    # Framed vitrines with an upper lip and the light strip recessed below.
    bevel(g,0,0,.099,w-.182,.642,.151,NUT,.009)
    bevel(g,0,0,.509,w,.802,.706,HONEY,.011)
    for i in range(3):
        x=w/3*(i-1)
        g.box(x,-.413,.502,w/3-.013,.033,.601,NUT)
        g.box(x,-.433,.498,w/3-.077,.016,.534,HONEY)
        g.box(x,-.446,.681,.175,.034,.017,BRASS)
        g.box(x,.418,.48,w/3-.026,.042,.629,'leather:#755340')
    bevel(g,0,0,.842,w+.088,.91,.064,BRASS,.009)
    g.box(0,0,.878,w+.041,.838,.019,BEIGE)
    for s in (-1,1):
        g.face([(s*(w/2+.015),s*y,z) for y,z in ((-.405,.88),(.405,.88),(.405,1.191),(-.405,1.191))],CLEAR)
        g.face([(s*x*(w/2+.023),s*.419,z) for x,z in ((1,.884),(-1,.884),(-1,1.186),(1,1.186))],CLEAR)
        g.box(0,s*.415,1.185,w+.087,.029,.029,BRASS)
        g.box(0,s*.393,1.168,w+.054,.016,.011,GLOW)
        for v in (-1,1):
            g.box(s*(w/2+.02),v*.417,1.038,.024,.024,.307,BRASS)
    g.face([(x*(w/2+.026),y*.404,1.196) for x,y in ((-1,-1),(1,-1),(1,1),(-1,1))],CLEAR)
    for s in (-1,1):
        tray=w*.416
        g.box(s*w*.247,0,.907,tray,.621,.044,TRAY)
        for k in range(4):
            x=s*w*.247+(k-1.5)*tray*.228
            with g.at(x,-.171,1.017):
                little_watch(g,seed+17*k+int(s))
            if k in (0,2):
                ring_xz(g,x,.181,1.01,.057,.064,.037,BRASS,12)
                g.box(x,.181,.941,.132,.076,.042,BEIGE)

def horology(g):
    for s in (-1,1):
        for i in range(3):
            with g.at(ENTRY+s*4.119,4.288+2.813*i,0,-s*.149):
                watch_case(g,2.773,24*i)
        for i in range(2):
            with g.at(ENTRY+s*8.113,6.092+i*4.573,0,-s*pi/2):
                watch_case(g,2.651,111+4*i)
        with g.at(10.267*s,8.811,0,-pi/2*s):
            # Adjustable wall cases. A horizontal recess sits between brass fins.
            for k in range(6):
                x=(k-2.5)*2.148
                g.box(x,-.316,.478,2.077,.543,.909,HONEY)
                g.box(x,-.155,1.827,1.922,.136,1.804,BEIGE)
                for t in (-1,1):
                    g.box(x+t*.987,-.399,1.918,.063,.375,2.075,BRASS)
                for j in range(4):
                    z=.899+j*.562
                    g.box(x,-.433,z,1.92,.437,.033,BRASS)
                    g.box(x,-.588,z-.027,1.87,.026,.019,WARM)
                    if j==3:continue
                    for m in range(5):
                        xx=x+(m-2)*.344
                        g.box(xx,-.456,z+.118,.177,.125,.182,TRAY)
                        disc(g,xx,-.523,z+.133,.048,.035,BRASS if m%2 else STEEL,12)
                        disc(g,xx,-.547,z+.133,.038,.014,PEARL,12)
                g.box(x,-.644,1.794,1.904,.014,1.768,CLEAR)
    for i in range(2):
        with g.at(5.318+3.017*i,2.748+.38*i,0,.192):
            watch_case(g,2.681,172+i)
    for i in (0,1):
        with g.at(5.134+i*3.052,13.08):
            g.cyl(0,0,.439,.092,.834,STEEL,16)
            g.cyl(0,0,.094,.39,.062,STEEL,24)
            g.cyl(0,0,.864,.717,.071,HONEY,32)
            for side in (-1,1):
                g.cyl(0,side*1.134,.258,.099,.48,STEEL,12)
                g.cyl(0,side*1.134,.076,.277,.064,STEEL,16)
                g.cyl(0,side*1.134,.522,.321,.147,CARAMEL,20)
                bevel(g,0,side*1.398,.774,.577,.147,.551,CARAMEL,.056)


def price_card(g,x,y,z):
    """Plain price-holder with ruled bands. Real retail prices are unknown."""
    g.box(x,y,z,.157,.017,.084,'paper:#fff5dc')
    g.box(x,y-.01,z+.027,.148,.006,.019,'paper:#d5a21f')
    for k in range(2):
        g.box(x-.017,y-.009,z-.018*k,.103,.005,.006,BLACK)

def appliance(g,typ,c,i):
    if typ=='washer':
        bevel(g,0,.299,.442,.597,.578,.851,c,.022)
        bevel(g,0,.287,.873,.607,.601,.029,c,.009)
        disc(g,0,-.011,.427,.225,.087,STEEL,28)
        disc(g,0,-.067,.427,.201,.054,BLACK,32)
        disc(g,0,-.094,.427,.162,.015,'metal:#464d57',28)
        disc(g,0,-.112,.427,.14,.019,'smoked:#445362',28)
        ring_xz(g,0,-.137,.427,.124,.155,.025,BLACKAL,32)
        bevel(g,0,.005,.792,.563,.021,.13,BLACKAL,.005)
        disc(g,-.013,-.019,.792,.048,.039,STEEL,18)
        bevel(g,-.168,-.023,.79,.167,.026,.097,c)
        g.box(.152,-.009,.793,.173,.007,.074,INK)
        for m in range(6):
            g.box(.09+m*.024,-.015,.791,.012,.005,.022,'screen:#8ea9b7')
        price_card(g,-.18,-.025,.111)
    elif typ=='fridge':
        bevel(g,0,.367,.957,.844,.649,1.881,SIGN,.015)
        for side in (-1,1):
            bevel(g,side*.211,-.004,1.24,.418,.113,1.254,c,.016)
            g.box(side*.022,-.071,1.053,.024,.034,.633,STEEL)
            bevel(g,side*.211,-.008,.326,.418,.111,.551,c,.016)
            g.box(side*.211,-.077,.573,.314,.026,.028,STEEL)
        g.box(-.208,-.067,1.349,.126,.016,.41,INK)
        for j in range(4):
            g.box(-.208,-.076,1.43-.089*j,.092,.009,.025,'screen:#77abae')
        g.box(.292,-.063,1.788,.109,.009,.024,STEEL)
        price_card(g,.294,-.074,.858)
    elif typ=='air':
        bevel(g,0,.161,.182,1.018,.298,.316,c,.041)
        bevel(g,0,.137,.222,1.003,.289,.233,c,.027)
        for j in range(2):
            g.box(0,.005,.062+.026*j,.877,.098,.018,SILL)
        g.box(0,-.012,.192,.142,.011,.023,AL)
        g.box(.363,-.014,.203,.061,.008,.057,'ceramic:#e9e8da')
    else:
        bevel(g,0,.194,.177,.518,.391,.341,c,.019)
        bevel(g,-.051,-.012,.176,.374,.033,.247,INK,.009)
        g.box(-.051,-.031,.176,.271,.013,.15,'smoked:#5b5a58')
        g.box(.127,-.046,.187,.019,.033,.219,STEEL)
        for z in (.127,.234):
            disc(g,.197,-.033,z,.039,.018,BLACKAL,16)
            disc(g,.197,-.049,z,.028,.022,STEEL,16)
        price_card(g,-.167,-.056,.059)

def screen(g,w,j):
    h=w*9/16
    bevel(g,0,.027,0,w,.054,h,BLACK,.009)
    g.box(0,-.004,0,w-.031,.011,h-.031,'screen:#2c5c78')
    # Independent illustrated landscapes, no extracted image textures.
    palette=[('#587d94','#df9855','#f6dfbb','#496371','#1f4359'),
             ('#346987','#aabcb6','#ffc578','#587263','#2c443e'),
             ('#5782a6','#e5a480','#f8e1bc','#665972','#353449')]
    top,lower,sun,far,near=palette[j%3]
    for k in range(15):
        t=k/14
        code='#'+''.join(f'{round(int(top[i:i+2],16)*(1-t)+int(lower[i:i+2],16)*t):02x}'
                         for i in [1,3,5])
        z=(.5-(k+.5)/15)*(h-.032)
        g.box(0,-.014,z,w-.032,.008,(h-.032)/15,'screen:'+code)
    disc(g,(-.25+.13*(j%5))*w,-.022,h*.14,h*.132,.006,'screen:'+sun,32)
    rng=Random(731+j)
    for k,color in enumerate((far,near)):
        y=-.027-k*.003
        pts=[]
        for i in range(21):
            x=(i-.5*20)*(w-.04)/20
            z=h*(.071-.168*k+.083*cos(.77*i+j*.26)+.078*sin(.35*i+j*.66)+rng.uniform(-.082,.031))
            pts.append((x,y,z))
        for p,q in zip(pts,pts[1:]):
            g.face([(p[0],y,-.5*h+.019),(q[0],y,-.5*h+.019),q,p],'screen:'+color)
    g.box(0,-.024,-h*.5+.008,.066,.014,.009,AL)
    for s in (-1,1):
        x=s*w*.312
        span(g,(x,-h*.5),(x+s*.131,-h*.5-.129),.034,.031,.041,STEEL)
        g.box(x+s*.094,.009,-h*.5-.127,.129,.263,.027,STEEL)

def phone(g,x,y,z,k):
    g.box(x,y,z+.029,.112,.144,.054,WHITE)
    for s in (-1,1):
        g.box(x+s*.041,y,z+.091,.011,.027,.103,STEEL)
    bevel(g,x,y-.022,z+.119,.079,.013,.156,BLACK,.003)
    g.box(x,y-.033,z+.12,.071,.009,.139,['screen:#204573','screen:#762928','screen:#2d6742'][k%3])
    g.box(x,y-.04,z+.179,.019,.003,.004,BLACK)
    g.box(x,y-.041,z+.065,.025,.002,.003,WHITE)
    strip(g,[(x,y,z+.159),(x+.062,y+.018,z+.181),(x+.087,y+.036,z+.091),
             (x+.064,y+.101,z+.009)],.003,WHITE,5)

def digital(g):
    colors=['metal:#bcbab2','metal:#6f7371','metal:#eeeae3','metal:#5f5e5c']
    for i in (-1,1):
        with g.at(ENTRY+i*4.281,4.544):
            bevel(g,0,0,.461,3.348,1.137,.878,SIGN,.02)
            bevel(g,0,0,.894,3.511,1.303,.093,'marble:#ede7dc',.023)
            g.box(0,-.576,.768,3.316,.027,.114,LOGO)
            for side in (-1,1):
                for j in range(6):
                    x=(j-2.5)*.529
                    with g.at(x,side*.28,0,0 if side<0 else pi):
                        phone(g,0,0,.953,j)
                        price_card(g,0,-.124,.998)
            g.box(0,0,.959,3.379,.082,.116,BLACKAL)
        with g.at(ENTRY+i*4.307,7.373):
            bevel(g,0,0,.245,3.013,1.082,.426,WHITE,.023)
            with g.at(0,-.113,1.146):screen(g,1.914,1+i)
            g.box(0,-.548,.334,2.982,.021,.151,SIGN)
            price_card(g,.967,-.571,.336)
            g.box(0,.48,1.12,2.134,.064,1.387,SIGN)
            g.box(0,.46,1.949,2.377,.128,.212,LOGO)
        with g.at(ENTRY+i*4.348,10.131):
            bevel(g,0,0,.093,3.253,.821,.142,SIGN,.01)
            for j in range(4):
                with g.at((j-1.5)*.721,-.283,.149):
                    appliance(g,'washer',colors[j],j)
        with g.at(i*10.222,8.853,0,-i*pi/2):
            for j in range(11):
                with g.at((j-5)*1.166,-.876):
                    appliance(g,'fridge',colors[j%4],j)
                    with g.at(0,.443,2.238):
                        appliance(g,'air',WHITE,j)
            g.box(0,-.406,2.928,13.159,.371,.323,LOGO)
            for x in (-3.93,0,3.93):
                g.text('智能家电',x,-.602,2.949,1.584,.241,BLACK)
        with g.at(i*6.267,14.276):
            for j in range(4):
                for k in range(3):
                    with g.at((j-1.5)*.771,-.394,.315+.613*k):
                        appliance(g,'oven',colors[(j+k)%4],j)
            for k in range(4):
                g.box(0,0,.285+k*.613,3.081,.91,.058,AL)
            for s in (-1,1):
                g.box(s*1.592,0,1.118,.068,.99,2.189,AL)
    for i,x in enumerate((-8.1,-5.88,5.341,8.471)):
        with g.at(x,2.949,0,.144*(1 if x>0 else -1)):
            if i==0:
                for j in (-1,1):
                    with g.at(.479*j,-.209,0):appliance(g,'fridge',colors[1+j],1)
            else:
                bevel(g,0,0,.341,2.064,.462,.632,NUT)
                with g.at(0,0,1.257):screen(g,1.666,i)

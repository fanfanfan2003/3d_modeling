"""Interior studies. No tenant plan was found. These are optional fit-outs,
derived from documented retail categories rather than claims about a real plan."""
from math import sin, cos, pi, tau, sqrt
from random import Random
from fudi_forms import lathe, polyline, bevel, strip, oval, prism
from fudi_glazing import BLACK, STEEL, WARM, CLEAR

PALE='paint:#eeeae4'
MATT='paint:#ddd5c8'
ICE='ceramic:#fdf9f3'
CHAR='metal:#343437'
LIGHT='light:#ffecc9'
COLD='light:#fff9ed'
TEAL='paint:#42968f'
PINK='paint:#bf786f'
WOOD='wood:#ac7a4f'
OAK='wood:#bf986c'
WHITE='plaster:#edece8'
WALNUT='wood:#765136'
GRAIN='wood_z:#905635'
GOLD='bronze:#c5a168'
STEELBLUE='metal:#788b95'
BRIGHT='bronze:#e3b75b'
VELVET='fabric:#922e28'
DARK='fabric:#213039'
FABRICS=('#586272','#744939','#dbc9ac','#394459','#957d5e','#c0af8d',
         '#9cafa9','#c4aab2','#455245','#6c7979','#9f4443','#343334')
COSMETICS=('#71989c','#9e6258','#c39878','#d5afa7','#f5e8d7','#f1eee8',
           '#a1bbb7','#d4c6bc','#75575b','#bcafa3','#d4c3b2','#8eaf8a')


def counter(g,w,style,accent):
    """Point-of-sale unit and service side, origin at the middle of the till."""
    g.box(0,0,.071,w-.141,.61,.142,CHAR)
    g.box(0,0,.516,w,.721,.866,style)
    g.box(0,-.37,.377,w-.128,.043,.449,accent)
    g.box(0,-.395,.622,w-.128,.023,.016,LIGHT)
    bevel(g,0,0,.969,w+.074,.801,.067,.009,'marble:#c5bcb0')
    x=w*.252
    g.box(x,0,1.02,.31,.194,.035,BLACK)
    g.cyl(x,0,1.125,.038,.221,STEEL,8)
    bevel(g,x,0,1.278,.437,.053,.291,.008,BLACK)
    for s in (-1,1):
        g.box(x,.027*s,1.28,.399,.006,.244,'screen:#4a6669')
        for j in range(4):
            g.box(x-.057,.032*s,1.34-.034*j,.176,.002,.007,'screen:#bdc8c2')
    g.box(x-.406,-.125,1.058,.132,.176,.107,BLACK)
    g.box(x-.406,-.13,1.111,.104,.124,.007,'screen:#779b84')
    g.box(-w*.25,0,1.052,.258,.226,.104,MATT)
    for i in range(4):
        g.box(-w*.254,-.044+.019*i,1.118,.219,.013,.029,'paper:#efe8de')
    g.box(x,0,.787,w*.382,.747,.178,style)
    g.box(x,.381,.789,.093,.029,.013,WARM)


def light_grid(g,w,d,h,kind,accent,rng):
    """A ceiling with service reveals, diffusers, air return and reflected fill."""
    n=max(2,round(w/3.263))
    m=round(d/3.103)
    bright=kind in ('beauty','jewel')
    for k in range(n):
        x=(k+.5-n/2)*(w-.634)/n
        if kind in ('fashion','shoe'):
            g.box(x,d/2,h-.048,.052,d-.56,.053,CHAR)
            for j in range(m*2):
                y=.865+j*(d-1.756)/(m*2-1)
                g.cyl(x,y,h-.097,.021,.066,CHAR,8)
                g.cyl(x,y,h-.184,.066,.163,CHAR,12)
                g.cyl(x,y,h-.268,.059,.011,LIGHT,10)
        else:
            g.box(x,d/2,h-.038,.223,d-.612,.076,PALE)
            for j in range(m):
                y=(j+.5)*d/m
                g.box(x,y,h-.084,.134,d/m-.144,.029,COLD if bright else LIGHT)
        for j in range(m):
            y=(j+.5)*d/m
            # Regard wattages as artistic rendering parameters.
            g.area(x,y,h-.307,min(w/n*.85,2.37),2.141,78 if bright else 62,4550 if bright else 3830)
    for y in (.378,d-.464):
        g.box(0,y,h-.15,w-.265,.352,.296,WHITE)
        g.box(0,y-.149,h-.309,w-.281,.024,.028,LIGHT)
        g.box(0,y+.161,h-.272,w-.277,.044,.061,accent)
    for s in (-1,1):
        g.box((w/2-.249)*s,d/2,h-.151,.267,d-.379,.284,WHITE)
        g.box((w/2-.382)*s,d/2,h-.268,.033,d-.764,.022,LIGHT)
    for x,y in ((.041,2.038),(-.012,d-2.05)):
        g.box(x,y,h-.022,.647,.651,.041,MATT)
        for j in range(8):
            g.box(x,y-.22+j*.063,h-.047,.483,.034,.014,STEELBLUE)
        g.cyl(x+.499,y,h-.033,.063,.057,PALE,12,.052)


def tiled(g,w,d,kind,rng):
    compact=kind in ('fashion','cafe')
    n=round(w/(.364 if compact else .786))
    m=round(d/(1.386 if compact else .822))
    ww=(w-.157)/n
    dd=(d-.149)/m
    colors={'beauty':('tile:#c5c6be','tile:#d2cbc2','tile:#c7c2bb'),
            'jewel':('marble:#bdafa2','marble:#bdb9ae','marble:#c7bbb2'),
            'shoe':('tile:#a9a9a4','tile:#afaea6','tile:#b9b7b1'),
            'fashion':('wood_y:#bf9977','wood_y:#b59072','wood_y:#b58c69'),
            'cafe':('wood_y:#997456','wood_y:#a17d5e','wood_y:#956a52')}
    for i in range(n):
        for j in range(m+int(compact and i%2==1)):
            start=.043+max(0,(j-.5*(i%2)*compact)*dd)
            end=.043+min(d-.149,(j+1-.5*(i%2)*compact)*dd)
            g.box((i+.5-n/2)*ww,(start+end)/2,.003,ww-.003,end-start-.003,.01,
                  rng.choice(colors[kind]))
    if kind=='jewel':
        for s in (-1,1):
            for dist in (.549,.605):
                g.box((w*.5-dist)*s,d/2,.009,.014,d-.29,.002,GOLD)


def bottle(g,x,y,z,h,kind,c):
    """A single anonymous product. Labels are material bands, no brand artwork."""
    tint='plastic:'+c
    if kind in (0,1):
        w=h*(.441 if kind==0 else .638)
        g.box(x,y,z+h*.5,w,.657*w,h,'paper:'+c)
        g.box(x,y-w*.339,z+h*.597,w*.735,.0016,h*.298,'paper:#e9d9cd')
        g.box(x,y-w*.341,z+h*.218,w*.596,.002,h*.045,'paper:#766154')
        for j in range(2):
            g.box(x,y-w*.361,z+h*(.653-.087*j),(.49-j*.13)*w,.0015,.005,'paper:#766154')
        g.box(x,y,z+h+.001,w*.821,.49*w,.002,'paper:#ddd3c4')
    elif kind in (2,3):
        r=.044 if kind==2 else .034
        g.cyl(x,y,z+h*.407,r,h*.814,tint,8,r*.918)
        g.cyl(x,y,z+h*.919,r*.907,.174*h,PALE if kind==3 else GOLD,8)
        g.box(x,y-r*.964,z+h*.473,r*1.114,.002,h*.314,'paper:#f1e7df')
        g.box(x,y-r*1.022,z+h*.508,r*.839,.0014,.008,'paper:#b5947b')
        g.cyl(x,y,z+h*.833,r*.945,.009,'metal:#ac9675',8)
    else:
        g.cyl(x,y,z+h*.411,.036,h*.822,tint,8,.033)
        g.cyl(x,y,z+h*.839,.021,.071*h,BLACK,8)
        g.cyl(x,y,z+h*.928,.01,.132*h,STEEL,6)
        g.box(x+.012,y,z+h,.048,.017,.012,PALE)
        g.box(x,y-.034,z+.103,.037,.002,.078,'paper:#e9e0ca')
        g.box(x,y-.036,z+.106,.023,.002,.012,'paper:#637971')


def beauty_shelf(g,width,rows,axis,rng,accent):
    """Merchandising strip with a translucent price rail for each shelf."""
    g.box(0,.146,.176*rows,.069+width,.043,.351*rows,PALE)
    for s in (-1,1):
        g.box((width/2+.011)*s,0,.188*rows,.032,.36,.376*rows,STEEL)
        for j in range(rows):
            g.box((width/2-.081)*s,-.006,.076+.333*j,.184,.311,.028,STEEL)
    for j in range(rows):
        z=.124+.333*j
        g.box(0,-.032,z,width,.354,.028,PALE)
        g.box(0,-.217,z-.006,width,.034,.049,accent)
        g.box(0,-.238,z-.006,width,.009,.033,'plastic:#dadcce')
        n=max(6,round(width/.134))
        for i in range(n):
            x=(i+.5-n/2)*width/n
            k=((i//3)+j+axis)%5
            h=[.191,.149,.162,.224,.239][k]
            c=COSMETICS[(i//3+2*j+axis)%len(COSMETICS)]
            bottle(g,x,-.104,z+.014,h,k,c)
            if i%3==1:
                g.box(x,-.244,z-.007,.076,.004,.029,'paper:#faf7ec')
                g.box(x-.012,-.247,z-.004,.036,.002,.006,'paper:#c0815f')
                g.box(x-.017,-.247,z-.013,.029,.002,.004,'paper:#504641')
                g.box(x+.026,-.247,z-.007,.017,.002,.017,'paper:#a99e91')
        if rows>4:g.box(0,-.169,z-.033,width,.031,.009,COLD)
    if rows>4:
        g.box(0,.011,.169+.333*rows,width,.306,.286,accent)
        g.box(0,-.154,.293+.333*rows,width,.043,.022,COLD)
        g.text(('护理','彩妆','洗护','香氛')[axis%4],0,-.149,.157+.333*rows,.402,.135,PALE)


def showcase(g,w,style,accent,rng):
    """Cylindrical display plinths within the glass line, not in the door opening."""
    bevel(g,0,0,.137,w,.854,.273,.014,style)
    for j,(x,h) in enumerate(((-.283*w,.731),(.031*w,.48),(.29*w,.908))):
        r=min(.174*w,.238)
        lathe(g,x,0,.271,[(0,r*.93),(.06,r*.95),(h-.018,r),(h,r)],accent,20)
        g.cyl(x,0,h+.271,r,.023,WARM,22)
        for kk in range(3):bottle(g,x+(kk-1)*.089,-.034,h+.283,.215+.051*kk,(j+kk)%5,
                                COSMETICS[(j*3+kk)%12])


def beauty(g,w,d,rng,old):
    accent=TEAL if old else 'paint:#607d75'
    # Leave a continuous entrance aisle at x=-1.94 and a cross aisle at y=6.3.
    for x in (-4.905,.081,3.383):
        for k in range(2):
            with g.at(x,2.681+k*2.199,a=pi/2):
                for s in (-1,1):
                    with g.at(0,s*.192,a=pi if s>0 else 0):
                        beauty_shelf(g,2.067,4,k+round(x*2),rng,accent)
                for t in (-1,1):
                    g.box(t*1.063,0,.703,.066,.801,1.383,accent)
                    g.box(t*1.103,0,.782,.029,.632,.958,'paper:#e3d9ce')
                    for j in range(4):
                        g.box(t*1.119,-.144+.084*j,.861-.078*j,.013,.142+.03*j,.238+.026*j,
                              (PINK,TEAL,MATT,STEELBLUE)[j])
        g.box(x,3.763,1.426,.827,4.443,.059,PALE)
    for s in (-1,1):
        for j in range(3):
            with g.at(s*(w/2-.254),2.541+j*2.505,a=-s*pi/2):
                beauty_shelf(g,2.421,6,j+int(s),rng,accent)
        with g.at(s*4.633,d-.364):
            beauty_shelf(g,2.946,6,4+int(s),rng,accent)
    with g.at(.544,d-2.382):
        counter(g,3.799,PALE,accent)
    g.box(.371,d-.152,1.554,4.644,.102,3.064,'wood:#c8ab85')
    for j in range(38):
        g.box(j*.117-1.806,d-.224,1.557,.031,.046,3.019,'wood_z:#b89571')
    g.box(.414,d-.263,2.077,2.308,.144,.704,accent)
    g.text('收银处',.414,d-.341,2.155,.833,.191,PALE)
    g.text('CASHIER',.414,d-.341,1.948,.542,.082,PALE)
    for x in (-1.241,1.929):
        with g.at(x,d-2.481,1.008):
            g.box(0,0,.033,.288,.221,.066,accent)
            for j in range(3):
                bottle(g,(j-1)*.087,-.059,.066,.143+.021*j,3,COSMETICS[4+j])
    for j in (-1,1):
        with g.at(.414+j*1.397,d-.712,2.528):
            g.cyl(0,0,.551,.007,1.103,CHAR,6)
            lathe(g,0,0,0,[(0,.092),(.063,.068),(.156,.024)],WARM,12)
            g.cyl(0,0,.004,.088,.009,COLD,12)
    for j in range(3):
        with g.at((j-1)*2.139-.503,d-4.332,2.511):
            g.box(0,0,0,1.263,.037,.451,accent)
            for k in (-1,1):
                g.cyl(k*.42,0,.792,.006,1.191,CHAR,5)
            g.text(('护理','彩妆','洗护')[j],0,-.021,.056,.381,.154,PALE)
            g.text(('CARE','BEAUTY','HAIR')[j],0,-.021,-.096,.369,.062,PALE)
    for x in (-4.727,2.778):
        with g.at(x,.59):
            showcase(g,2.067,PALE,accent,rng)


def cloth(g,x,y,z,color,k):
    """Hanging knit, coat or trousers. Shoulders follow the hanger, with curved cuffs."""
    c='fabric:'+color
    g.beam((x,y,z-.087),(x,y,z-.028),.005,STEEL,5)
    polyline(g,[(x,y,z-.033),(x,y-.023,z-.022),(x,y-.032,z+.018),
                (x,y-.014,z+.029),(x,y+.017,z+.031),(x,y+.033,z+.012)],
             .0048,STEEL,5)
    for s in (-1,1):
        g.beam((x,y,z-.064),(x,y+s*.213,z-.125),.009,WALNUT,5)
    if k==2:
        g.box(x,y,z-.123,.061,.386,.051,CHAR)
        for s in (-1,1):
            strip(g,[[(x+sx*u,y+.083*s+sy*v,z+h) for sx,sy in ((1,-1),(1,1),(-1,1),(-1,-1))]
                     for h,u,v in [(-1.067,.024,.056),(-.552,.031,.074),(-.288,.039,.089),
                                    (-.141,.036,.095)]],c,caps=True)
        return
    rows=[]
    for i,(h,dep,wide) in enumerate(((-.879 if k==1 else -.675,.039,.206),
                        (-.487,.034,.182),(-.266,.04,.194),(-.158,.044,.214),
                        (-.115,.032,.182),(-.083,.031,.078))):
        rows.append([(x+dep*cos(a)+.005*sin(4*a+i),y+wide*sin(a),z+h+.009*cos(3*a+i*.361))
                    for a in [tau*j/8 for j in range(8)]])
    strip(g,rows,c,caps=True)
    for s in (-1,1):
        g.beam((x,y+s*.165,z-.146),(x,y+s*.231,z-(.578 if k==1 else .323)),.052,c,7)
    g.box(x+.036,y,z-.263,.007,.022,.318,c)
    g.box(x+.038,y+.124,z-.219,.005,.041,.068,'paper:#e9e4dc')
    if k==1:
        g.box(x+.036,y-.094,z-.451,.008,.112,.028,c)
        g.box(x+.034,y+.095,z-.451,.008,.104,.027,c)
        for j in range(4):
            g.beam((x+.039,y,z-.229-.078*j),(x+.047,y,z-.229-.078*j),.006,WARM,6)
    for s in (-1,1):
        g.face([(x+.037,y,z-.238),(x+.051,y+.121*s,z-.151),
                (x+.033,y+.049*s,z-.088),(x+.039,y,z-.105)],c)


def rail(g,w,rng,k=0):
    g.box(0,0,.073,w+.12,.534,.132,WOOD)
    g.box(0,0,.147,w+.16,.561,.041,PALE)
    for s in (-1,1):
        g.box((w/2+.036)*s,0,.924,.042,.051,1.537,CHAR)
        g.box((w/2+.036)*s,0,.211,.051,.304,.069,CHAR)
    g.beam((-w/2-.117,0,1.658),(w/2+.117,0,1.658),.023,STEEL,10)
    n=round(w/.145)
    for j in range(n):
        color=FABRICS[(k*3+j//4)%len(FABRICS)]
        cloth(g,(j+.5-n/2)*w/n,0,1.661,color,k%3)


def folded(g,x,y,z,c,top=False,turn=0):
    """Folded knits: rounded shoulders and neck only where the upper layer is visible."""
    # The lip of each fold is notched by two overlaid lengths of fabric.
    with g.at(x,y,z,turn):
        edge=[(-.158,-.155),(-.118,-.159),(-.073,-.158),(.011,-.154),
              (.059,-.156),(.131,-.158),(.166,-.155),(.179,-.139),
              (.181,.119),(.175,.147),(.154,.152),(-.158,.156),
              (-.177,.148),(-.182,.119),(-.18,-.133),(-.177,-.15)]
        rows=[]
        for i,(t,h) in enumerate([(.96,.0),(1.,.009),(1.0,.052),(.96,.065)]):
            rows.append([(a*t,b*t+.002*sin(58*a+i),h+.002*cos(a*87)) for a,b in edge])
        strip(g,rows,c,caps=True)
        g.box(.097,-.157,.034,.041,.004,.033,'paper:#e9e1cd')
        g.box(.096,-.1595,.039,.029,.002,.004,'paper:#6b5b4e')
        if not top:return
        g.face([(-.031,.071,.066),(.042,.071,.066),(.044,-.147,.066),(-.016,-.148,.066)],c)
        # Knitted collar rounded in plan, with an inset woven loop.
        front=[]
        for j in range(11):
            t=pi*j/10
            front.append((.077*cos(t),.096-.052*sin(t),.072+.003*cos(2*t)))
        polyline(g,front,.0061,c,5)
        g.box(0,.082,.068,.041,.034,.002,'paper:#e6ddd2')
        for k in range(4):
            g.box(-.014+k*.009,.084,.07,.004,.021,.001,'paper:#6c5d4f')
        for s in (-1,1):
            g.face([(s*.078,.104,.07),(s*.026,.036,.072),(.102*s,.015,.078),
                    (s*.093,.076,.096)],c)


def knit_display(g,w):
    """Acrylic table sign and unbranded product cards."""
    # Non-branded department text is part of the inferred fit-out.
    with g.at(w*.423,.014,.901):
        g.box(0,0,.009,.234,.061,.018,CHAR)
        g.cyl(0,0,.225,.009,.436,STEEL,8)
        g.box(0,0,.48,.349,.024,.251,BLACK)
        for s in (-1,1):
            with g.at(0,0,a=pi if s>0 else 0):
                g.box(0,-.015,.48,.335,.007,.236,'paper:#e8dfd5')
                g.text('针织',0,-.019,.513,.125,.058,'paper:#482f27')
                g.box(0,-.019,.457,.168,.002,.003,'paper:#563c31')
                g.text('KNIT',0,-.019,.417,.08,.027,'paper:#644d3d')
    for s in (-1,1):
        with g.at(-w*.27,.426*s,.851,a=pi if s>0 else 0):
            g.box(0,0,0,.238,.012,.092,'plastic:#b7abab')
            g.box(0,-.008,0,.223,.004,.081,'paper:#efe7d9')
            for k in range(3):
                g.box(-.031,-.011,.026-.017*k,.124,.001,.006,'paper:#625748')
            for j in range(9):
                g.box(.038+.007*j,-.011,-.014,.002+.001*(j%2),.001,.047,CHAR)


def table(g,w,rng):
    for s in (-1,1):
        for t in (-1,1):
            g.box(s*(w/2-.069),t*.369,.412,.047,.047,.831,CHAR)
            g.box(s*(w/2-.069),t*.369,.026,.055,.055,.044,'rubber:#20221f')
    for z in (.164,.868):
        bevel(g,0,0,z,w,.871,.063,.006,OAK)
        n=round(w/.446)
        for j in range(n):
            x=(j+.5-n/2)*w/n
            for t in (-1,1):
                h=rng.randrange(2,5)
                c=rng.choice(FABRICS)
                for m in range(h):
                    turn=.031*sin(11*(m+.132*j)+t)
                    folded(g,x,t*.207,z+.033+m*.067,'fabric:'+c,m==h-1,turn)
    knit_display(g,w)


def outfit(g,color,k):
    """Dressed tailor's stand. Layered collar, cuff, coat tails, buttons and paper tag."""
    g.cyl(0,0,.042,.267,.072,STEEL,24)
    g.cyl(0,0,.623,.021,1.162,WARM,12)
    sections=[(.919,.179,.117),(1.102,.151,.106),(1.245,.133,.092),
              (1.398,.187,.139),(1.505,.224,.111),(1.556,.143,.084),(1.584,.073,.071)]
    rows=[]
    for z,w,d in sections:
        rows.append([(w*cos(a),d*sin(a),z) for a in [j*tau/20 for j in range(20)]])
    c='fabric:'+color
    strip(g,rows,c,caps=True)
    g.cyl(0,0,1.598,.068,.041,WARM,16)
    g.cyl(0,0,1.647,.021,.076,STEEL,12)
    g.face([(-.091,-.117,1.554),(0,-.154,1.224),(.091,-.117,1.554),
            (0,-.092,1.567)],'fabric:#ece3d4')
    for s in (-1,1):
        # Sleeves are tapered at both elbow and cuff. The wrist is hollow on the underside.
        sleeve=[]
        for dx,dy,z,w in [(0.,0,1.016,.034),(.0,0,1.016,.056),(.0,0,1.027,.059),
                     (-.001,-.008,1.082,.052),(-.001,.031,1.242,.062),
                     (-.014,.033,1.266,.065),(-.036,.019,1.428,.073),
                     (-.058,.017,1.496,.049),(-.107,.011,1.521,.015)]:
            sleeve.append([((.244+dx)*s+w*cos(t),dy-.037+w*sin(t),z)
                         for t in [tau*j/12 for j in range(12)]])
        strip(g,sleeve,c,caps=True)
        g.cyl(.244*s,-.037,1.023,.061,.021,c,12)
        for j in range(3):
            g.beam((s*.289,-.057,1.049+j*.024),(s*.306,-.058,1.049+j*.024),
                   .007,'metal:#55342a',8)
        # Front edges and lapel roll.
        x=s*.11
        g.face([(x,-.121,1.555),(s*.078,-.149,1.462),
                (s*.009,-.108,1.177),(s*.158,-.119,1.382)],c)
        g.face([(x,-.124,1.555),(s*.152,-.118,1.515),
                (s*.084,-.154,1.459),(s*.038,-.129,1.538)],c)
        g.face([(s*.006,-.126,1.278),(.011*s,-.127,.991),
                (.096*s,-.123,.921),(.17*s,-.065,.914),(.142*s,-.074,1.21)],c)
        g.box(s*.101,-.106,1.077,.099,.011,.029,c,s*.17)
        g.beam((s*.005,-.142,1.284),(.094*s,-.155,1.491),.0031,c,6)
    g.box(0,-.146,1.489,.034,.017,.043,'fabric:#41312f')
    g.face([(-.008,-.153,1.484),(.008,-.153,1.484),(.019,-.151,1.321),
            (0,-.141,1.297),(-.019,-.151,1.321)],'fabric:#583536')
    for j in range(4):
        g.beam((.005,-.117,1.036+j*.061),(.005,-.129,1.036+j*.061),.008,GOLD,8)
    g.box(.134,-.104,1.323,.043,.006,.083,'paper:#e3decc')
    g.beam((.134,-.104,1.347),(.134,-.109,1.417),.0013,STEEL,5)


def fashion(g,w,d,rng,wide):
    if wide:
        for i,x in enumerate((-6.467,.017,6.151)):
            for j,y in enumerate((3.391,7.111,11.194)):
                with g.at(x,y,a=pi/2):
                    if j==1:table(g,2.38,rng)
                    else:rail(g,2.717,rng,i+j)
        for x in (-3.056,3.011):
            with g.at(x,d-3.149):
                if x<0:counter(g,3.364,WALNUT,WOOD)
                else:table(g,2.791,rng)
    else:
        for k in (-1,1):
            x=k*(w/2-.731)
            for j in range(2 if d<12 else 4):
                with g.at(x,2.477+j*3.197,a=pi/2):
                    rail(g,2.196,rng,j+k)
        if w>7:
            for j in (4.553,d*.618) if d>12 else (4.849,):
                with g.at(1.009,j,a=pi/2):table(g,1.927,rng)
        with g.at(-.605,d-2.164):
            counter(g,min(w*.47,3.214),OAK,CHAR)
    for s in (-1,1):
        n=round((d-2.36)/2.63)
        for j in range(n):
            y=1.651+j*(d-2.64)/max(1,n-1)
            x=s*(w/2-.117)
            g.box(x,y,2.372,.071,2.286,.992,WOOD if j%2 else CHAR)
            g.box(x-.039*s,y,2.37,.018,2.084,.786,'fabric:'+FABRICS[(j+4)%len(FABRICS)])
            g.box(x-.17*s,y,1.86,.346,2.382,.059,WALNUT)
            g.box(x-.23*s,y,1.816,.036,2.191,.01,LIGHT)
    if wide:
        for s in (-1,1):
            for j in range(2):
                with g.at(s*(w/2-.663),3.155+j*7.58,a=pi/2):
                    rail(g,2.786,rng,j+3)
            for j in range(2):
                with g.at(s*(w/2-1.967-j*2.618),d-.982):
                    rail(g,2.19,rng,j+3)
    # Rear pleated curtain and mirror. All shopfront display stands are outside the entry lanes.
    if wide:
        g.box(-3.056,d-.234,1.762,3.788,.201,3.433,'wood:#60483c')
        for j in range(31):
            g.box(-3.056+(j-15)*.117,d-.362,1.77,.036,.078,3.171,'wood_z:#715340')
        g.box(-3.056,d-.403,2.093,2.462,.127,.612,'metal:#474544')
        g.text('收银台',-3.056,d-.474,2.164,.672,.183,'screen:#edd8b6')
        g.text('CHECKOUT',-3.056,d-.474,1.984,.674,.081,'screen:#edd8b6')
    x=0 if wide else w/2-1.052
    for j in range(23):
        g.box(x+(j-11)*.071,d-.189-.041*sin(j*1.629),1.236,.076,.048,2.452,'fabric:#a19a90')
    g.box(x,d-.22,2.52,1.758,.255,.161,WOOD)
    g.box(-x if not wide else x+1.874,d-.152,1.368,1.266,.118,2.331,CHAR)
    g.box(-x if not wide else x+1.874,d-.221,1.366,1.143,.031,2.238,'mirror:#c1c6c7')
    pos=(-6.523,-.688,.479,6.632) if wide else (-(w/2-1.217),(w/2-1.217))
    for j,x in enumerate(pos):
        with g.at(x,.666):
            bevel(g,0,0,.119,.922,.856,.218,.021,WALNUT)
            with g.at(0,0,.225,.335*(-1)**j):
                outfit(g,rng.choice(FABRICS),j)


def necklace(g,velvet,k):
    """Velvet neck form carrying a fine gold strand and a cut-colour pendant."""
    shape=[(.0,.121,.077,0),(.031,.123,.079,.003),(.063,.129,.079,.006),
           (.166,.15,.092,.02),(.205,.155,.081,.031),(.229,.116,.074,.042),
           (.248,.064,.061,.054),(.33,.051,.054,.064),(.335,.044,.047,.064)]
    rows=[]
    for z,w,d,u in shape:
        rows.append([(w*cos(a),u+d*sin(a),z) for a in [j*tau/20 for j in range(20)]])
    strip(g,rows,velvet,caps=True)
    chain=[]
    for j in range(31):
        t=(j-15)/15
        h=.124+.129*t*t
        x=.083*t*(1+.144*cos(pi*t))
        y=-.079+.114*abs(t)**2.9
        chain.append((x,y,h))
    polyline(g,chain,.0019,BRIGHT,6)
    for j in range(0,31,4):
        x,y,z=chain[j]
        oval(g,x,y,z,.003,.003,.003,BRIGHT,6,3)
    for s in (-1,1):
        g.beam((s*.07,.034,.254),(s*.048,.102,.272),.0019,BRIGHT,6)
    g.beam((0,-.084,.134),(0,-.084,.108),.003,BRIGHT,6)
    g.beam((0,-.087,.105),(0,-.091,.105),.014,BRIGHT,12)
    stone=('ceramic:#297565','ceramic:#9c263b','ceramic:#e3d0a8')[k%3]
    g.beam((0,-.092,.105),(0,-.097,.105),.01,stone,8)


def ring(g,x,y,z,r,c):
    n=12
    rows=[]
    for j in range(n+1):
        a=tau*j/n
        rows.append([(x+(r+.0021*cos(b))*cos(a),y+.0021*sin(b),
                      z+(r+.0021*cos(b))*sin(a)) for b in [k*tau/5 for k in range(5)]])
    strip(g,rows,c)
    g.cyl(x,y,z+r+.002,.004,.006,'ceramic:#e4edf4',6,.006)


def jewelry_case(g,w,rng,full=True,stock=None):
    bevel(g,0,0,.075,w-.047,.529,.146,.012,CHAR)
    g.box(0,0,.429,w-.035,.584,.626,WALNUT)
    for j in range(13):
        g.box((j-6)*(w-.074)/13,-.298,.444,.029,.021,.59,GRAIN)
    g.box(0,0,.757,w,.635,.062,GOLD)
    g.box(0,0,.792,w-.061,.594,.021,VELVET)
    for s in (-1,1):
        g.box(s*(w/2-.006),0,.945,.009,.629,.329,CLEAR)
        g.box(0,s*.307,.945,w-.02,.009,.329,CLEAR)
        g.box(0,s*.307,1.104,w,.027,.024,GOLD)
        for t in (-1,1):g.box(s*(w/2-.012),.306*t,.944,.021,.023,.343,GOLD)
    g.box(0,0,1.122,w,.633,.01,CLEAR)
    g.box(0,-.279,1.088,w-.08,.014,.014,LIGHT)
    for j in range(3):
        x=(j-1)*w*.302
        bevel(g,x,.011,.829,w*.258,.437,.05,.009,'fabric:#e2cdac')
        for k in range(3):
            g.box(x,-.116+.127*k,.857,w*.227,.007,.009,'fabric:#6e574a')
            for q in (-1,1):
                if stock:
                    stock(g,x+w*q*.068,-.116+.127*k,.855,j,k,q,full)
                elif full:
                    ring(g,x+w*q*.046,-.116+.127*k,.87,.012,BRIGHT)
                else:
                    lathe(g,x+w*q*.046,-.116+.127*k,.875,
                          [(-.015,.037),(.012,.037),(.014,.033),(-.013,.033)],BRIGHT,14,False)
        g.box(x,-.252,.819,.102,.039,.033,'paper:#f9f0d9')


def jewelry(g,w,d,rng,old,display=necklace,stock=None):
    accent='wood_z:#663b32' if old else 'wood_z:#593735'
    for s in (-1,1):
        with g.at(s*(w/2-1.808),.506):
            g.box(0,0,.354,2.472,.656,.706,accent)
            g.box(0,0,.724,2.504,.675,.075,GOLD)
            for k in range(5):
                xx=(k-2)*.414
                dz=.302-.078*abs(k-2)
                g.box(xx,0,.757+dz/2,.396,.517,dz,VELVET)
                with g.at(xx,0,.757+dz,a=k*.089-.16):
                    display(g,VELVET if k%2 else 'fabric:#f1e0cd',k)
        for k in range(3):
            with g.at(s*(w/2-1.488),3.016+k*1.864,a=-s*pi/2):
                jewelry_case(g,1.833,rng,k==0,stock)
        for k in range(4):
            y=2.082+k*1.856
            with g.at(s*(w/2-.129),y,a=-s*pi/2):
                g.box(0,0,1.424,1.735,.066,2.822,accent)
                g.box(0,-.041,1.826,1.499,.038,1.596,'marble:#dfccb0')
                for j in range(3):
                    with g.at((j-1)*.42,-.183,1.239):
                        display(g,VELVET if j%2 else DARK,j)
                g.box(0,-.151,1.192,1.605,.294,.085,GOLD)
                g.box(0,-.157,2.63,1.605,.297,.081,WALNUT)
                g.box(0,-.193,2.586,1.529,.047,.021,LIGHT)
    with g.at(0,d-2.258):
        counter(g,2.712,accent,GOLD)
    g.box(0,d-.198,1.683,w-.34,.197,3.359,'marble:#bfad97')
    for i in range(5):
        g.box((i-2)*.952,d-.319,1.724,.027,.049,3.117,GOLD)
    for x in (-1.132,0,1.132):
        g.cyl(x,d-2.351,3.121,.009,1.372,WARM,8)
        lathe(g,x,d-2.351,2.414,[(0,.167),(.04,.169),(.177,.038),(.23,.036)],WARM,16)
        g.cyl(x,d-2.351,2.412,.145,.013,LIGHT,14)


def shoe(g,c,k):
    """Low athletic shoe with asymmetrical midsole, welt, toe box and lacing."""
    # The cross-sections run heel to toe. The heel rises into a dark collar.
    outline=[(-.131,.036,.06),(-.114,.044,.109),(-.061,.046,.126),
             (-.019,.039,.131),(.041,.049,.097),(.091,.055,.072),
             (.141,.049,.061),(.169,.027,.048),(.172,.009,.036)]
    set1=[];set2=[]
    for x,r,h in outline:
        z=.016+.005*abs(x/.17)**3
        set1.append([(x,-r,z),(x,-r,.004+z*.25),(x,r,.004+z*.25),(x,r,z)])
        set2.append([(x,-r*.986,z),(x,r*.986,z),(x,r*.94,h*.693),
                     (x,r*.621,h*.954),(x,0,h),(x,-r*.621,h*.954),
                     (x,-r*.94,h*.693)])
    strip(g,set1,'rubber:#e0dacc',caps=True)
    strip(g,set2,c,caps=True)
    g.box(-.064,0,.124,.057,.059,.013,'fabric:#292727')
    for i in range(4):
        x=.002+i*.013
        z=.124-i*.006
        g.beam((x,-.029,z-.004),(x-.009,.029,z+.001),.0024,'fabric:#ede9e1',5)
    for s in (-1,1):
        g.face([(-.051,s*.046,.041),(-.032,s*.045,.041),(.061,s*.05,.074),
               (.037,s*.046,.076)],'leather:#ede4d1' if k%2 else 'leather:#484646')


def footwear(g,w,d,rng):
    for s in (-1,1):
        with g.at(s*(w/2-.551),.483,a=pi/2):
            bevel(g,0,0,.461,.674,.632,.909,.009,OAK)
            with g.at(0,0,.921):shoe(g,'leather:#a55235',1)
        for j in range(3):
            with g.at(s*(w/2-.333),2.156+j*2.114,a=-s*pi/2):
                g.box(0,.198,1.277,2.011,.034,2.518,MATT)
                for k in range(5):
                    z=.419+k*.386
                    g.box(0,-.006,z,1.954,.381,.041,WHITE)
                    g.box(0,-.118,z-.027,1.902,.033,.012,COLD)
                    for i in range(4):
                        with g.at((i-1.5)*.446,-.037,z+.018,-.31):
                            shoe(g,'leather:'+FABRICS[(i+k+j*3)%12],i)
    for t in (2.541,5.148):
        bevel(g,.516,t,.279,.774,1.148,.491,.016,WALNUT)
        bevel(g,.516,t,.601,.818,1.216,.162,.028,'leather:#b08c6c')
    with g.at(-.343,d-2.168):counter(g,2.479,OAK,CHAR)


def cafe(g,w,d,rng,full_chair=False,menu=None):
    with g.at(-.841,d-2.654):
        counter(g,4.821,OAK,WOOD)
        for i in range(8):
            x=-1.396+.113*i
            lathe(g,x,-.17,1.008,[(0,.03),(.092,.043),(.097,.039),(.016,.031)],ICE,14)
        g.box(-1.748,0,1.226,.634,.437,.441,STEEL)
        for k in range(3):g.cyl(-1.946+.181*k,-.18,1.064,.028,.108,BLACK,8)
    for i in range(3):
        x=.112+(i-1)*1.348
        g.box(x,d-.168,2.441,1.278,.127,.909,CHAR)
        if menu:
            menu(g,x,d-.238,2.441,i)
            continue
        for j in range(6):
            g.box(x-.119,d-.237,2.677-.096*j,.771,.025,.017,PALE)
            g.box(x+.445,d-.237,2.677-.096*j,.153,.025,.017,PALE)
    for i in range(6):
        x=(-1 if i<3 else 1)*(w/2-1.808)
        y=1.436+(i%3)*1.966
        with g.at(x,y):
            g.cyl(0,0,.035,.293,.052,STEEL,18)
            g.cyl(0,0,.391,.049,.722,STEEL,12)
            g.cyl(0,0,.776,.476,.063,OAK,24)
            g.cyl(0,0,.901,.061,.184,ICE,12,.042)
            for j in (-1,1):
                g.cyl(j*.688,0,.437,.223,.076,'leather:#936246',16)
                for k in (-1,1):
                    if full_chair:
                        for s in (-1,1):
                            g.beam((j*.688+s*.131,.12*k,.412),(j*.688+s*.158,.151*k,.008),.024,WOOD,9)
                        g.beam((j*.811,.12*k,.401),(j*.922,.128*k,.593),.019,WOOD,8)
                    else:
                        g.beam((j*.688,.169*k,.391),(j*.688,.191*k,.022),.033,WOOD,8)
                g.box(j*.922,0,.651,.047,.383,.388,WOOD)
            g.cyl(0,0,3.031,.008,1.662,BLACK,8)
            lathe(g,0,0,2.171,[(.0,.224),(.08,.169),(.143,.082),(.181,.04)],CHAR,18)
            g.cyl(0,0,2.164,.164,.011,LIGHT,12)


def fit(g,kind,j,w,d,h,door,old):
    custom={'court':('beauty','fashion','fashion','cafe'),
            'outlet':('fashion','fashion'),
            'gold':('fashion','fashion','jewel','shoe','jewel','fashion')}[kind][j]
    seed=927+j*12+(2017 if old else 2025)
    rng=Random(seed)
    area={'court':'福地内院','outlet':'北沿西段','gold':'北沿中段'}[kind]
    label={'beauty':'美妆护理','fashion':'服饰','cafe':'餐饮','shoe':'鞋履','jewel':'首饰'}[custom]
    g.group('F3 · '+area+' · '+label+'店内陈设推演')
    light_grid(g,w,d,h,custom,GOLD if custom=='jewel' else CHAR,rng)
    tiled(g,w,d,custom,rng)
    if custom=='beauty':beauty(g,w,d,rng,old)
    if custom=='fashion':fashion(g,w,d,rng,w>15)
    if custom=='jewel':jewelry(g,w,d,rng,old)
    if custom=='shoe':footwear(g,w,d,rng)
    if custom=='cafe':cafe(g,w,d,rng)

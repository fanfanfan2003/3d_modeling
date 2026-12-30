"""Renmin Road glazing details and optional retail displays.
The side plates, bracket positions, bags and featured goods are inferred.
Street evidence supports the brands on the main signs, not secondary signs.
"""
from math import sin,cos,tau,pi
from fudi_forms import bevel, lathe, strip, polyline, lettering, oval
from fudi_glazing import STEEL, BLACK, CLEAR, WARM
from fudi_fixtures import shoe, folded

GRAPHITE='metal:#272a2c'
INSET='metal:#51535a'
WHITE='paint:#e8e6dc'
STRIP='light:#ffe6b5'
SILVER='steel:#c1b9ad'
LEATHER='leather:#663e2a'


def side_plate(g,x,y,z,w,h,ceiling,label,paint,letter_width,letter_height):
    """Reversible blade-sign study. Faces both ways along the street."""
    assert ceiling>z+h*.5
    with g.at(x,y,z,a=-pi/2):
        for s in (-1,1):
            xx=s*(w/2-.152)
            gap=ceiling-z-h*.5
            g.cyl(xx,0,h*.5+gap*.5,.015,gap,STEEL,10)
            for level in (h/2,ceiling-z):
                g.box(xx,0,level,.104,.112,.027,STEEL)
                for side in (-1,1):
                    g.cyl(xx+side*.037,0,level-.019,.008,.013,BLACK,6)
        bevel(g,0,0,0,w,.133,h,.014,INSET)
        for s in (-1,1):
            with g.at(0,0,a=pi if s>0 else 0):
                g.box(0,-.072,0,w-.039,.021,h-.037,paint)
                g.box(0,-.084,-h*.422,w-.077,.014,.009,SILVER)
                lettering(g,label,0,-.085,.006,letter_width,letter_height,
                          'screen:#e8e3d8',.013,WHITE)
                for k in (-1,1):
                    for t in (-1,1):
                        u=k*(w*.5-.061)
                        v=t*(h*.5-.067)
                        g.beam((u,-.083,v),(u,-.089,v),.006,STEEL,8)


def bag(g,c,small):
    """Leather gusset, rolled handles, piping, four feet and a rectangular clasp."""
    w,d,h=(.294,.131,.193) if small else (.377,.163,.269)
    for i in (-1,1):
        for j in (-1,1):
            g.cyl(i*w*.36,j*d*.34,.005,.007,.011,WARM,8)
    rows=[]
    for k,(z,r,v) in enumerate([(.0,.88,.88),(.041,.98,.96),(.35,1.,1.),
                                  (.88,.91,.883),(.96,.897,.619),(1.,.86,.21)]):
        row=[]
        for j in range(20):
            a=j*tau/20
            def radius(t):
                return (1 if t>0 else -1)*abs(t)**.484
            row.append((.5*w*r*radius(cos(a)),.5*d*v*radius(sin(a)),.011+z*h))
        rows.append(row)
    strip(g,rows,c,caps=True)
    for j in (3,7,13,17):
        polyline(g,[row[j] for row in rows],.0022,'leather:#473120',5)
    for s in (-1,1):
        loop=[]
        for j in range(15):
            t=pi*j/14
            loop.append((.226*w*cos(t),s*(d*.346+.003*sin(2*t)),
                         h*(.884+.497*sin(t))))
        polyline(g,loop,.0062,c,8)
        for x in (-.226*w,.226*w):
            g.box(x,s*.366*d,h*.857,.029,.009,.088,c)
            g.box(x,s*.39*d,h*.912,.031,.011,.023,WARM)
        g.box(0,s*.492*d,h*.56,w*.44,.008,.021,c)
    g.box(0,-.463*d,h*.667,.049,.017,.034,WARM)
    g.box(0,-.533*d,h*.667,.037,.008,.019,LEATHER)
    g.box(0,-.557*d,h*.667,.024,.013,.009,WARM)


def props(g,x,style):
    """Glass-side display unit outside the clear entry lane."""
    with g.at(x,.693,.452):
        g.area(0,-.037,3.136,.717,.637,17,3930)
        base='wood_z:#77604d' if style in (1,3) else 'stone:#b8afa1'
        bevel(g,0,0,.094,.827,.596,.165,.013,GRAPHITE)
        bevel(g,0,0,.469,.755,.521,.604,.006,base)
        g.box(0,-.263,.703,.723,.015,.013,WARM)
        g.box(0,-.264,.178,.712,.011,.005,STRIP)
        bevel(g,0,0,.786,.82,.575,.039,.007,'marble:#d7cebd')
        if style==0:
            with g.at(-.187,.038,.806,-.083):
                bag(g,'leather:#8c4821',False)
            with g.at(.184,-.039,.806,.071):
                bag(g,'leather:#3a2d28',True)
        elif style==1:
            for n in (0,1):
                with g.at((n-.5)*.279,(n-.5)*.103,.809,.453):
                    shoe(g,'leather:#e4dbc2' if n==0 else 'leather:#954f33',n)
        elif style==2:
            with g.at(0,0,.806,.133):
                bag(g,'leather:#5c3535',False)
        else:
            for j,tint in enumerate(('#324863','#ad8756','#8f4a36')):
                folded(g,.017,0,.806+j*.067,'fabric:'+tint,j==2,.117-j*.04)
        g.box(-.221,-.231,.83,.142,.028,.077,'paper:#f1e8d9')
        g.box(-.234,-.247,.843,.092,.004,.009,'paper:#564736')
        g.box(-.25,-.247,.819,.061,.004,.006,'paper:#564736')


def display_frame(g,x,k):
    """A free-standing fabric divider behind the dressed stands."""
    with g.at(x,1.339,.461):
        g.area(0,-.623,3.073,1.034,.691,21,3950)
        w=1.238 if k!=1 else 2.155
        for s in (-1,1):
            g.box(s*(w/2-.037),0,1.406,.042,.079,2.791,WARM)
            g.box(s*(w/2-.037),0,.024,.177,.384,.041,GRAPHITE)
        g.box(0,0,2.794,w,.077,.055,WARM)
        g.box(0,0,1.589,w-.115,.026,2.163,
              ('backlit:#627c74','backlit:#c59c77','backlit:#7c553e','backlit:#40566d')[k])
        g.box(0,0,.508,w-.086,.056,.043,GRAPHITE)
        g.box(0,0,2.681,w-.089,.047,.044,GRAPHITE)
        g.box(0,-.094,2.701,w-.079,.216,.043,GRAPHITE)
        g.box(0,-.165,2.671,w-.137,.038,.013,STRIP)
        for j in range(3):
            rr=.377+.063*j
            arc=[(rr*cos(a),-.019,1.871+rr*sin(a)) for a in [n*tau/48 for n in range(49)]]
            polyline(g,arc,.0031,'fabric:#c8b390',5)
        for s in (-1,1):
            g.box(s*(w*.5-.157),-.019,1.59,.006,.002,1.977,'fabric:#c8b390')
        # Spot fitting on a ceiling-mounted display rail.
        g.box(0,-.522,3.461,w+.117,.041,.067,GRAPHITE)
        for s in (-1,1):
            g.cyl(.335*s,-.522,3.339,.022,.182,STEEL,8)
            g.beam((.335*s,-.512,3.251),(.311*s,-.496,3.143),.064,GRAPHITE,12)
            g.beam((.311*s,-.496,3.144),(.309*s,-.493,3.131),.047,STRIP,12)


def outlet_finish(g,w,x1):
    """Street returns of S-I8's red sign and blue HLA, service joints and edge trim."""
    g.group('F3 · 人民路北沿西段 · 橱窗精品陈列推演')
    for x,kind in ((-9.897,0),(-2.831,1),(.708,2),(6.585,3),(10.971,1)):
        props(g,x,kind)
    for k,x in enumerate((-11.214,-4.809,1.967,12.479)):
        display_frame(g,x,k)
    g.group('F3 · 人民路北沿西段 · 雨棚接缝和收边推演')
    for x,depth,s in ((-w/2,-.698,-1),(w/2,-.878,1)):
        for j in range(6):
            g.box(x+s*.043,-.23,4.763+j*1.352,.091,.942,1.338,
                  'paint:#a11a24' if s<0 else 'metal:#596066')
            for z in (4.23+j*1.352,5.312+j*1.352):
                g.beam((x,depth+.106,z),(x+s*.098,depth+.106,z),.012,STEEL,8)
        g.box(x+s*.077,depth+.036,8.116,.059,.083,8.193,
              'metal:#871b1c' if s<0 else GRAPHITE)
    for x0,x2,deep,z,red in ((-w/2,x1,3.129,3.817,True),(x1,w/2,2.053,3.542,False)):
        width=x2-x0
        c='metal:#872428' if red else 'metal:#818d92'
        n=round(width/1.219)
        for k in range(n+1):
            x=x0+k*width/n
            g.box(x,.161-deep/2,z,.014,deep-.269,.012,c)
        for k in range(3):
            y=.02-(k+.72)*(deep-.287)/3
            g.box((x0+x2)/2,y,z,width,.016,.014,c)
        g.box((x0+x2)/2,.189-deep,z+.013,width,.043,.057,c)
        for x in (x0+.034,x2-.034):
            for k in range(4):
                g.box(x,.163-(k+.5)*deep/4,z+.038,.085,deep/4-.014,.137,c)
    g.group('F3 · 人民路北沿西段 · 侧挂导向牌位置推演')
    side_plate(g,-12.867,-1.393,3.161,1.581,.725,3.818,'京东奥莱',
               'paint:#b92021',1.327,.337)
    side_plate(g,4.572,-1.019,3.063,1.139,.584,3.544,'HLA',
               'paint:#184880',.747,.377)


def jeweller_finish(g):
    g.group('F3 · 人民路北沿中段 · 侧挂导向牌位置推演')
    side_plate(g,7.423,-.668,2.717,1.315,.532,3.016,'宝灵珠宝',
               'paint:#70372c',1.152,.286)
    # Metal bracket for a perpendicular sign, outside the jewellery pillars.
    for x,label,width,paint in ((-21.677,'SEMIR',1.254,'paint:#313537'),
                                (1.719,'意尔康',.922,'paint:#ac1d1c')):
        g.box(x,-.673,3.376,.066,1.271,.084,INSET)
        g.box(x,-.041,3.374,.193,.084,.447,INSET)
        g.beam((x,-.129,3.557),(x,-.918,3.36),.024,STEEL,8)
        side_plate(g,x,-.738,2.925,1.043,.527,3.373,label,paint,
                   min(width,.882),.238)

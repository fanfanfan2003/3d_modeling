"""Approximate, publicly visible passenger space only. No operating infrastructure.
The ascent is visible in the 2025 photographs only at the upper landing.
All invented depths and circulation paths are grouped separately.
"""
from math import pi,tau,cos,sin,sqrt
from random import Random
from station_detail import (EXITS,HALL,STEEL,AL,TRIM,SHADOW,WHITE,LIGHT,SLATE,BLACK,INK,GL,STONE,
                            RED,EDGE,JOINT,ramp,screw)
MATT='steel:#a8a7a0'
PALE='ceramic:#e3e1d6'
LINE='steel:#666d77'
COVE='plaster:#dfdfd7'
RUB='rubber:#292b2c'
CAUTION='plastic:#dba832'
DARK='granite:#585a60'
NAVY='metal:#184060'
BLUE='metal:#1685b6'
WALK='granite:#c7c4bb'
FLOORS=[WALK,'granite:#c8c5c1','granite:#bebdb8','granite:#ccc9c4']

def polyline(g,x,yz,r,c,n=8):
    for (y,z),(u,v) in zip(yz,yz[1:]):
        g.beam((x,y,z),(x,u,v),r,c,n)

def hold(g,x,y,z,n,d):
    # Raised exit number only. The source photos do not resolve a plaque.
    # Standard six-dot cells, number prefix then 1 / 2 / 3. Facing the steps.
    with g.at(x,y,z,0 if d<0 else pi):
        g.box(0,0,.038,.076,.153,.019,AL)
        g.box(0,.009,.051,.067,.094,.007,'metal:#424a50')
        for k,cell in enumerate([(3,4,5,6),((1,),(1,2),(1,4))[n-1]]):
            for dot in cell:
                dx=(k-.5)*.019+(.0034 if dot>3 else -.0034)
                dy=.023-((dot-1)%3)*.0065
                g.ball(dx,dy,.055,.0018,.0018,.0012,WHITE,8)
        for t in [-1,1]:g.cyl(0,t*.065,.049,.005,.003,TRIM,10)

def stair(g,n,s,floor):
    z=.45
    rise=(z-floor)/42
    lo,hi=sorted([s*(-3.475),s*(-.574)])
    xm=(lo+hi)*.5
    w=hi-lo
    y=-3.118
    g.group(f'S3 · {n}号口 · 推定 · 楼梯与连续栏杆')
    rails=[]
    for k in range(3):
        a=z
        # 14 risers each flight, 13 full treads between level landings.
        for j in range(14):
            z-=rise
            g.box(xm,y+.031,z+rise*.5,w,.061,rise+.001,STONE)
            if j<13:
                g.box(xm,y+.1575,z-.033,w,.315,.066,'granite:#b5b4ad')
                for i in range(3):
                    g.box(xm,y+.239+i*.024,z+.001,w-.016,.006,.002,DARK)
                for i in (-1,1):
                    g.box(xm+i*.479*w,y+.273,z+.002,.088,.063,.004,CAUTION)
                g.box(xm,y+.303,z-.018,w,.024,.042,TRIM)
                g.box(xm,y+.156,z-.073,.007,.312,.013,JOINT)
                y+=.315
        ramp(g,lo-.019,hi+.019,y-4.095,y,a-rise,z,.184,'concrete:#898c8a')
        y0=y-4.095
        rails.extend([(y0,a),(y,z)])
        if k<2:
            g.box(xm,y+.75,z-.085,w,1.502,.17,WALK)
            for j in range(5):
                g.box(xm,y+.299*(j+1),z+.001,w-.011,.006,.002,JOINT)
            for j in range(6):
                g.box(lo+(j+.5)*w/6,y+.75,z+.001,.006,1.494,.002,JOINT)
            y+=1.5
    assert abs(y-12.167)<.001
    for side in (-1,1):
        x=xm+side*(w*.5-.137)
        ext=[(-3.755,.45)]+rails+[(12.779,z)]
        for y0,b in (ext[0],ext[-1]):
            g.cyl(x,y0,b+.481,.026,.948,STEEL,16)
            g.cyl(x,y0,b+.018,.073,.043,TRIM,14)
            g.ball(x,y0,b+.951,.036,.036,.037,STEEL,10)
        for p,q in zip(ext,ext[1:]):
            y0,z0=p; y1,z1=q
            for h in (.699,.951):
                g.beam((x,y0,z0+h),(x,y1,z1+h),.033 if h>.72 else .022,
                       TRIM if h>.72 else STEEL,14)
            if y1-y0<.68:continue
            for j in range(4 if y1-y0>2 else 1):
                t=(j+.42)/(4 if y1-y0>2 else 1)
                yy=y0+t*(y1-y0); v=z0+t*(z1-z0)
                g.cyl(x,yy,v+.415,.021,1.02,STEEL,10)
                g.cyl(x,yy,v+.715,.032,.072,LINE,8)
        hold(g,x,-3.51,.45+.951,n,-1)
        hold(g,x,12.561,floor+.951,n,1)
    # Base skirt beside the stairs, filled separately along each sloped section.
    for (a,b),(c,d) in zip(rails,rails[1:]):
        for x in (lo-.031,hi+.031):
            ramp(g,x-.027,x+.027,a,c,b+.132,d+.132,.347,DARK)
    g.box(xm,12.443,floor-.051,w,.555,.102,WALK)

def head(g,x,y,z,d):
    # Radius of the black belt wraps the rounded upper and lower return.
    def yz(j,r):
        theta=-pi/2+j*pi/18
        return y+d*r*cos(theta),z+.53+r*sin(theta)
    for j in range(18):
        y0,z0=yz(j,.427);y1,z1=yz(j+1,.427)
        g.beam((x,y0,z0),(x,y1,z1),.047,RUB,10)
        for a in (-.054,.054):
            p,q=yz(j,.403),yz(j+1,.403)
            g.face([(x+a,y,z+.53),(x+a,*p),(x+a,*q)],EDGE)
            g.beam((x+a,*p),(x+a,*q),.014,STEEL,6)
    # Brushed metal end cheek and warning plate.
    g.box(x,y+.078*d,z+.087,.324,.821,.164,MATT)
    g.box(x,y+.23*d,z+.232,.287,.401,.159,STEEL)
    g.box(x,y+.414*d,z+.187,.241,.149,.167,TRIM)
    if d<0:
        g.box(x+.103,y-.231,z+.418,.097,.091,.393,STEEL)
        g.beam((x+.103,y-.281,z+.524),(x+.103,y-.296,z+.524),.043,RED,20)
        g.box(x+.103,y-.301,z+.534,.049,.01,.007,WHITE)
        g.box(x+.103,y-.301,z+.52,.008,.01,.027,WHITE)

def escalator(g,x,floor):
    upper=.45
    rise=(upper-floor)/32
    # The inferred lower run uses a near 30 degree inclination.
    y0=-1.727
    y1=y0+32*.342
    ends=[(-4.005,upper),(y0,upper),(y1,floor),(11.357,floor)]
    with g.at(x,0):
        for y,z,d in [(-4.711,upper,-1),(12.132,floor,1)]:
            g.box(0,y,z-.032,1.824,1.619,.081,MATT)
            for j in range(63):
                g.box((j-31)*.022,y,z+.01,.007,1.56,.003,'steel:#696a6b')
            for j in (-1,1):
                g.box(.783*j,y,z+.012,.006,1.5,.004,TRIM)
                for k in (-1,1):
                    g.cyl(.815*j,y+.762*k,z+.012,.018,.006,LINE,7)
            g.box(0,y-d*.741,z+.015,1.069,.117,.019,CAUTION)
            for j in range(46):
                g.box((j-22.5)*.022,y-d*.792,z+.018,.009,.074,.017,AL)
        g.box(0,-2.901,upper-.061,1.234,2.455,.121,STEEL)
        g.box(0,10.436,floor-.079,1.239,2.514,.156,STEEL)
        ramp(g,-.691,.691,y0,y1,upper-.103,floor-.103,.405,TRIM)
        for j in range(-6,39):
            y=y0+(j+.5)*.342
            top=upper-min(32,max(0,j+1))*rise
            g.box(0,y,top-.023,1.071,.341,.044,'metal:#444d54')
            if 0<=j<32:
                g.box(0,y-.168,top+.5*rise,1.082,.042,rise+.006,TRIM)
            # Slightly raised ribbed die-cast treads, silver vertical ribs.
            for m in range(43):
                x0=.024*(m-21)
                g.box(x0,y,top+.001,.009,.323,.005,'steel:#929595')
                if 0<=j<32:g.box(x0,y-.144,top+.5*rise,.008,.009,rise-.003,STEEL)
            for side in (-1,1):
                g.box(side*.526,y,top+.002,.023,.316,.006,CAUTION)
            if 0<=j<32:g.box(0,y+.151,top+.005,1.037,.012,.007,CAUTION)
        for side in (-1,1):
            xx=side*.686
            for (y,a),(u,b) in zip(ends,ends[1:]):
                ramp(g,xx-.191,xx+.191,y,u,a+.161,b+.161,.378,MATT)
                ramp(g,xx-.156,xx+.156,y,u,a+.193,b+.193,.035,AL)
                num=9 if u-y>3 else 2
                for k in range(num):
                    t=k/num; r=(k+1)/num
                    v=y+(u-y)*t;w=y+(u-y)*r
                    h=a+(b-a)*t;l=a+(b-a)*r
                    g.face([(xx,v,h+.188),(xx,w,l+.188),(xx,w,l+.92),(xx,v,h+.92)],GL)
                    g.cyl(xx,v,h+.56,.006,.733,EDGE,5)
                for h,c,r in [(.951,RUB,.046),(.896,STEEL,.022),(.211,AL,.012)]:
                    g.beam((xx,y,a+h),(xx,u,b+h),r,c,12)
            head(g,xx,-4.005,upper,-1)
            head(g,xx,11.357,floor,1)
            with g.at(xx,-3.159,1.016,-side*pi/2):
                g.box(0,0,0,.728,.023,.452,'paper:#e5e4da')
                g.box(0,-.013,.172,.703,.009,.068,'paper:#ab3431')
                g.text('乘梯须知',0,-.023,.172,.357,.056,WHITE)
                for j in range(4):
                    g.box(.028,-.015,.071-j*.069,.481-.043*j,.008,.011,INK)
                    g.beam((-.293,-.013,.079-j*.069),(-.293,-.022,.079-j*.069),.022,
                           RED if j<2 else BLUE,10)

def descent(g,n,floor):
    s=-1 if n==2 else 1
    stair(g,n,s,floor)
    g.group(f'S3 · {n}号口 · 推定 · 双列自动扶梯')
    for c in (.361,2.218):escalator(g,s*c,floor)
    g.group(f'S3 · {n}号口 · 推定 · 梯井围合')
    for side in (-1,1):
        # Opening edges sit just inside the cutout; solid jambs overlap its outer rim.
        g.box(3.648*side,4.068,(floor+.595)/2,.268,16.488,.595-floor,TRIM)
        for j in range(10):
            y=-3.332+j*1.634
            g.box(3.502*side,y,(floor+.527)/2,.051,1.629,.527-floor,PALE)
            for k in range(5):
                g.box(3.475*side,y,-.560-k*1.082,.007,1.626,.009,'metal:#999b9b')
        g.box(3.494*side,4.036,.539,.166,16.318,.064,STEEL)
    # Short closure lap covers the remaining floor opening alongside the outer lane.
    g.box(s*3.295,4.063,.226,.422,16.495,.511,STONE)
    g.box(s*3.284,4.073,.481,.435,16.477,.062,AL)
    g.box(0,-3.9,(floor+.365)*.5,7.32,.52,.365-floor,TRIM)
    g.box(0,10.038,-.423,7.26,5.442,.313,COVE)
    g.box(0,7.745,-.178,7.34,.357,.676,TRIM)
    # The back wall sits above the stairs. A fascia and a short light band close it.
    g.box(0,7.766,.108,7.183,.225,.853,'metal:#757e83')
    for k in range(6):
        g.box((k-2.5)*1.185,7.619,.09,1.179,.045,.839,STEEL)
    for k in range(5):
        g.box(0,8.023+k*1.116,-.593,7.138,.045,.031,AL)
    for y in (8.26,11.01):
        g.box(0,y,-.595,5.144,.18,.039,LIGHT)
        g.area(0,y,-.639,4.679,.139,73,4850)
    for j in range(5):
        g.box(0,11.65+j*.291,floor-.086,7.376,.287,.171,WALK)
    g.box(0,4.33,floor-.163,7.348,16.69,.26,TRIM)
    # Close the interface between the higher shaft and horizontal corridor.
    for d in (-1,1):
        g.box(d*3.623,12.57,(floor-.45)/2,.245,.654,-.45-floor,PALE)
        g.box(d*3.532,12.476,floor+.09,.079,.656,.174,DARK)
    ceiling=HALL+3.48-(HALL-floor)
    g.box(0,12.674,(-.559+ceiling)*.5,7.45,.213,-.549-ceiling,COVE)
    if n==3:
        # Additional bearing and closure at the skewed park passage.
        g.box(0,12.878,floor-.093,7.375,.719,.174,WALK)
        g.box(0,12.939,ceiling+.132,7.35,.749,.238,COVE)
        g.box(-3.623,12.995,(floor-.45)/2,.245,.271,-.45-floor,PALE)
        g.box(-3.532,12.955,floor+.09,.079,.361,.174,DARK)
    g.box(0,12.581,ceiling,7.398,.102,.13,AL)
    g.box(0,12.612,ceiling+.301,7.398,.189,.063,BLUE)
    with g.at(0,11.494,floor):
        wayfinding(g,0,.0,2.581,'站厅','Concourse')
        wayfinding(g,0,.155,2.581,'出口   '+str(n),'Exit   '+str(n),pi)
    # Tactile ground trims at the foot of the flight.
    for k in range(8):pad(g,-s*2.026+(k-3.5)*.30,12.582,floor,'dots')

def passage(g,x0,x1,y,side):
    # An L-shaped slice of public passage, its unobserved dimensions are provisional.
    w=x1-x0; xc=(x0+x1)*.5
    outside=x0 if side<0 else x1
    ceiling=HALL+3.482
    g.box(xc,y,HALL-.084,w,7.121,.169,WALK)
    g.box(xc,y,ceiling+.126,w,7.293,.252,COVE)
    g.box(outside,y,HALL+1.77,.211,7.535,3.597,PALE)
    for u,v,b in [(x0,x1,y+3.55),(x0+(7.34 if side<0 else 0),x1-(7.34 if side>0 else 0),y-3.55)]:
        if u>=v:continue
        for z,h,c in [(.117,.232,DARK),(1.84,3.216,PALE),(1.881,.132,NAVY),(3.445,.161,TRIM)]:
            g.box((u+v)*.5,b,HALL+z,v-u,.135 if c==PALE else .153,h,c)
        for i in range(round(v-u)):
            g.box(u+.5+i,b,HALL+1.816,.008,.143,3.139,AL)
    for j in range(round(w/.8)):
        x=x0+j*.8
        g.box(x,y,HALL+.002,.006,7.098,.004,JOINT)
        g.box(x,y,ceiling-.019,.016,7.145,.044,AL)
    for s in (-1,1):
        for j in range(4):
            g.box(xc,y+s*j*.8,HALL+.002,w,.006,.004,JOINT)
        g.box(xc,y+s*2.845,HALL+.003,w,.113,.006,DARK)
        g.box(xc,y+s*1.982,ceiling-.027,w,.16,.048,'opal:#f6edd4')
        g.box(xc,y+s*2.194,ceiling-.017,w,.125,.052,TRIM)
    # Preserve the original three park-passage fixtures as its mouth widens.
    for j in range(3 if y>0 else round(w/6)):
        g.area(x0+(w-17.67 if y>0 else 3)+j*6,y,ceiling-.149,4.566,2.517,110,4890)

def wayfinding(g,x,y,z,name,lower,a=0):
    with g.at(x,y,z,a):
        for s in (-1,1):g.cyl(s*1.27,0,.755,.016,.961,STEEL,9)
        g.box(0,0,0,3.156,.122,.548,'backlit:#23323a')
        g.box(-1.319,-.067,0,.421,.015,.413,BLUE)
        g.text('↑',-1.318,-.080,0,.341,.341,LIGHT)
        g.text(name,.202,-.073,.082,min(2.22,.26*len(name)),.215,'screen:#e9ebea')
        g.text(lower,.206,-.074,-.138,min(2.18,.107*len(lower)),.108,'screen:#e9ebea')

def flap_gate(g):
    for i in range(8):
        x=(i-3.5)*1.132
        g.box(x,0,.485,.284,1.59,.968,'steel:#a3a9b2')
        for b in (-1,1):
            g.box(x,b*.798,.498,.273,.059,.895,BLUE)
            g.box(x,b*.832,.679,.226,.027,.177,BLACK)
            g.box(x,b*.831,.203,.23,.041,.259,'metal:#084578')
            if b<0:
                g.text('↑',x,b*.851,.677,.146,.141,'screen:#52ef9b')
            g.box(x,.713*b,.983,.297,.286,.106,NAVY)
            g.box(x,.637*b,1.041,.142,.188,.018,'screen:#53abdc')
            g.box(x,.755*b,1.048,.132,.038,.008,'light:#7eeac7')
            g.box(x+b*.144,0,.827,.014,1.544,.067,BLUE)
        g.box(x,0,.979,.299,1.304,.056,AL)
        # Serviceable blue end cap and card/ticket reading panel.
        for side in (-1,1):
            g.box(x,.769*side,.947,.294,.183,.043,'plastic:#174581')
            g.box(x,side*.295,1.011,.248,.271,.019,SHADOW)
            g.box(x,side*.295,1.024,.176,.164,.005,'screen:#1d4367')
            for row in range(3):
                g.box(x,.635*side+.042*(row-1),1.053,.063+.016*row,.006,.004,WHITE)
            for lat in (-1,1):
                g.box(x+lat*.143,.298*side,.415,.009,.532,.008,TRIM)
                for z in (.391,.228,.096):
                    g.box(x+.147*lat,.295*side,z,.01,.437,.004,TRIM)
            for u in (-.096,.096):
                for z0 in (.089,.907):screw(g,x+u,.837*side,z0,.008)
        g.box(x,-.844,.46,.235,.026,.101,NAVY)
        g.text(str(i+1).zfill(2),x,-.861,.46,.103,.068,WHITE)
        if i>0 and i!=4:
            for s in (-1,1):
                u=x-.565+s*.212
                g.box(u,0,.633,.398,.023,.751,'glass:#8fbec8')
                g.box(u,0,.827,.372,.031,.102,'metal:#287fb0')
                g.box(u+(.204*s),0,.627,.026,.052,.782,TRIM)
    for s in (-1,1):
        g.box(s*6.58,0,.584,4.782,.035,1.11,GL)
        g.box(s*6.58,0,1.113,4.811,.067,.057,STEEL)
        for k in range(5):g.cyl(s*(4.32+k*1.16),0,.559,.037,1.117,STEEL,10)

def pad(g,x,y,z,axis):
    with g.at(x,y,z,pi/2 if axis=='x' else 0):
        g.box(0,0,.008,.295,.295,.012,'granite:#938e81')
        if axis=='dots':
            for i in range(-2,3):
                for j in range(-2,3):g.cyl(i*.053,j*.053,.017,.014,.006,STEEL,6,.012)
        else:
            for j in range(-2,3):
                g.box(j*.056,0,.017,.024,.249,.007,AL)

def tactile_route(g,a,b):
    x0,y0=a;x1,y1=b
    dist=max(abs(x0-x1),abs(y0-y1));n=round(dist/.3)
    for k in range(1,n):
        t=k/n
        pad(g,x0+(x1-x0)*t,y0+(y1-y0)*t,HALL,'y' if x0==x1 else 'x')

def concourse(g):
    g.group('S3 · 推定 · 站口公共通廊')
    passage(g,-44.67,-16,-11.635,-1)
    passage(g,2,19.67,-11.635,1)
    # The park entrance looks south; its connection opens on the north side.
    _,x0,y0,a,_=EXITS[2]
    passage_end=x0-12.582*sin(a)+3.67
    tx=x0-2.026*cos(a)-12.582*sin(a)
    ty=y0-2.026*sin(a)+12.582*cos(a)
    with g.at(passage_end+2,178.27,0,pi):passage(g,2,passage_end,89.135,-1)
    g.group('S3 · 推定 · 公共引导铺地')
    for a,b in [((-43.,-15.14),(-43.,-11.635)),((-43.,-11.635),(-7.,-11.635)),
                ((-7.,-11.635),(18.,-11.635)),((18.,-11.635),(18.,-15.14)),
                ((-7.,-11.635),(-7.,89.135)),((-7.,89.135),(tx,89.135)),
                ((tx,89.135),(tx,ty))]:
        tactile_route(g,a,b)
    for x,y in [(-43,-11.635),(18,-11.635),(-7,-11.635),(-7,89.135),(tx,89.135)]:
        pad(g,x,y,HALL,'dots')
    g.group('S3 · 推定 · 局部站厅与连续拱顶')
    rng=Random(317)
    # Hall centre x=-7. Public footprint and spacing are inferred, not surveyed.
    with g.at(-7,0,HALL):
        g.box(0,41,-.122,18.25,116.27,.198,TRIM)
        g.box(0,41,4.365,18.2,116.31,.223,COVE)
        for j in range(116):
            y=j-16.5
            for i in range(18):
                g.box(i-8.5,y,-.023,.993,.993,.047,rng.choice(FLOORS))
            for x in (-7.,-5.,5.,7.):
                g.box(x,y,.002,.151,.993,.005,DARK)
        for x,a,b in [(-9.,-17,-15.185),(-9.,-8.085,99),(9.,-17,-15.185),
                      (9.,-8.085,85.585),(9.,92.685,99)]:
            length=b-a
            g.box(x,(a+b)/2,2.103,.214,length,4.232,PALE)
            g.box(x,(a+b)/2,.145,.226,length,.291,TRIM)
            g.box(x,(a+b)/2,1.909,.24,length,.071,BLUE)
            g.box(x,(a+b)/2,1.806,.24,length,.046,NAVY)
            for j in range(int(length)):
                g.box(x,a+j,1.945,.227,.008,3.825,AL)
            for z in (.63,1.22,2.45,3.026):
                g.box(x,(a+b)/2,z,.226,length,.009,TRIM)
            # Slim wall-return trim and upper grille bands.
            g.box(x,(a+b)/2,3.327,.231,length,.279,TRIM)
            for z in (3.231,3.27,3.307,3.344,3.381,3.418):
                g.box(x,(a+b)/2,z,.246,length,.019,AL)
            g.box(x,(a+b)*.5,3.165,.238,length,.025,LIGHT)
        for y in (-17.,99.):
            g.box(0,y,2.115,18.124,.184,4.239,PALE)
            g.box(0,y,1.874,18.124,.222,.118,BLUE)
        for y in (-11.635,89.135):
            for x in [-9.,9.] if y<0 else [9.]:
                g.box(x,y,3.856,.268,7.731,.76,WHITE)
                for s in (-1,1):
                    g.box(x,y+3.48*s,1.701,.267,.149,3.409,STEEL)
        # Continuous sequence of transverse vaults and recessed light bands.
        for j in range(29):
            y=-17+j*4
            def heights(k):
                return 3.616+.565*sin(k*pi/16)
            for m in range(16):
                a=y+m*.25
                ramp(g,-9.029,9.029,a,a+.249,heights(m)+.021,heights(m+1)+.021,
                     .039,WHITE if m%4 else 'metal:#c9c8bf')
            for b in (-.067,.067):g.box(0,y+b,3.557,17.92,.053,.023,'opal:#f6edd4')
            g.box(0,y,3.609,17.931,.24,.076,TRIM)
            for m in range(5):g.box(0,y+(m-2)*.02,3.563,17.992,.008,.023,BLACK)
            if j%2==1:
                for x in (-4.5,4.5):
                    g.area(x,y+1.06,3.441,7.09,4.738,360,4920)
        for y in range(-4,98,8):
            for x in (-5.6,5.6):
                g.box(x,y,1.994,.796,.794,3.998,'marble:#c1beb2')
                g.box(x,y,.147,.859,.851,.284,DARK)
                g.box(x,y,3.707,1.007,.916,.39,AL)
                for z in (.97,1.62,2.232,2.88):g.box(x,y,z,.801,.799,.012,'metal:#888f92')
                g.box(x,y,1.894,.806,.811,.313,NAVY)
                for a0 in (0,pi):
                    with g.at(x,y,0,a0):
                        g.text('中山公园',0,-.411,1.942,.578,.121,WHITE)
                        g.text('Zhongshan Park',0,-.411,1.818,.593,.067,WHITE)
                        g.box(0,-.402,2.756,.047,.021,.64,TRIM)
                        for u in (-.28,.28):g.box(u,-.407,1.65,.014,.018,2.681,STEEL)
        for y in (-9.41,89.135):
            wayfinding(g,6.77,y,2.614,'出口   '+('2' if y<0 else '3'),
                       'Exit   '+('2' if y<0 else '3'),-pi/2)
        wayfinding(g,-6.77,-10.65,2.614,'出口   1','Exit   1',pi/2)
        wayfinding(g,0,-3.75,2.869,'S1   乘车','To trains')
        wayfinding(g,0,-13.2,2.865,'出口   1     2','Exit  1      Exit  2',pi)
        wayfinding(g,2.63,87,2.864,'出口   3','Exit  3')
        g.group('S3 · 推定 · 蓝饰闸机与导向')
        with g.at(0,1.051):flap_gate(g)

"""December 2017 paraphernalia at the western gateway. Approximate back projection.

Source: the Huanokinhejo west entrance frame and research/street/west-2017.csv.
The hidden return, plantings and supports are hypotheses, not a floor survey.
"""
from math import atan2,cos,hypot,pi,sin,tau
from random import Random
from clock_detail import TOWER, view
from fudi_forms import bevel,lathe,oval,polyline,strip,lettering

REPLACE=('17 · 2017 · 西口临时宣传亭与菱格护栏','20 · 百乐城')
NORTH=(17.321,-1.11)
SOUTH=(16.535,-9.595)
DX,DY=SOUTH[0]-NORTH[0],SOUTH[1]-NORTH[1]
HEADING=atan2(DY,DX)
CENTRE=tuple((a+b)*.5 for a,b in zip(NORTH,SOUTH))
WIDTH=hypot(DX,DY)
DEPTH=2.443
LEVEL=.0296
FENCE=[(5.772,-.166),(5.596,-2.793),(5.292,-5.470),(4.890,-8.137),
       (4.825,-10.922),(4.766,-13.345)]
POSTS=[(15.599,-4.141,4.464),(5.624,-10.802,3.927)]
RED='paint:#882129'
WHITE='paint:#efefea'
CHALK='paint:#d8d6cf'
IRON='metal:#394143'
RIM='metal:#bdb9b1'
GOLD='paint:#dfad62'
INK='paint:#433738'
STEM='bark:#655548'
WASH='glass:#acb9ba'

CAMERAS={
 'west_dial':view((24.03,-4.36,49.20),(6.21,0.,53.48),36.3,TOWER),
 'west_cornice':view((18.65,.708,45.056),(7.192,-.744,46.34),41.,TOWER),
 'west_kiosk':((10.289,-10.518,1.715),(17.112,-6.326,1.854),23.3,1.6),
 'west_signbox':((-2.69,-22.61,1.661),(10.62,-32.66,3.311),38,1.5),
 'west_entry':((14.164,-33.212,1.761),(22.089,-54.112,10.595),22.4,1.5),
 'west_screen':((14.478,-41.371,9.113),(22.034,-53.587,12.386),28.4,1.5),
 'west_signal':((-3.151,-26.381,2.023),(2.938,-30.786,3.412),29.4,1.5),
 'west_cycles':((2.008,-35.788,1.442),(4.404,-33.229,.676),21.4,1.5),
 'west_wagon':((-21.433,-.091,1.52),(-17.378,-.687,.955),26.8,1.6),
 'west_canopy':((-22.044,6.266,1.431),(-19.486,4.178,.858),34.2,1.55),
 'west_rail':((1.68,-10.448,1.318),(5.691,-6.164,.998),31.5,1.6),
 'west_flag':((8.669,-13.814,1.631),(5.671,-10.747,2.58),29.3,1.6),
 'west_corner':((8.81,-.824,1.613),(17.369,-9.063,2.332),26,1.6),
}
PATHS={'west_walk':[
 ((7.202,-.569,1.651),(16.94,-6.981,1.88),26.),
 ((8.236,-3.414,1.651),(16.82,-6.431,1.922),25.),
 ((9.022,-5.587,1.651),(16.88,-5.828,1.884),24.),
 ((9.937,-7.392,1.651),(16.85,-5.669,1.779),25.),
 ((11.386,-9.603,1.651),(16.713,-6.103,1.694),27.),
 ((13.398,-10.517,1.651),(16.643,-6.445,1.667),25.)
]}


def window(g,x,blind):
    """Three window reveals in the front wall. The left one is screened."""
    w,h=1.152,.698
    with g.at(x,0,1.838):
        g.box(0,.186,0,w,.021,h,'paint:#353630' if not blind else 'paint:#717068')
        for s in (-1,1):
            g.box(s*(w/2-.019),.049,0,.041,.152,h,WHITE)
            g.box(0,.041,s*(h/2-.019),w,.165,.041,WHITE)
            g.box(s*.541,.008,0,.009,.098,.644,IRON)
            g.box(0,.005,s*.315,w-.066,.098,.012,IRON)
            g.box(s*.271,.017,0,.514,.011,.601,WASH)
        g.box(0,.011,0,.033,.114,.665,WHITE)
        g.box(0,-.045,-.364,1.241,.168,.038,RIM)
        g.box(0,-.081,-.347,1.187,.062,.019,CHALK)
        if blind:
            for j in range(6):
                g.box(0,.112,-.262+.105*j,1.079,.049,.061,'metal:#929493')
        else:
            for s in (-1,1):
                g.box(.023*s,.044,.025,.016,.047,.116,IRON)
                g.box(.03*s,.04,.032,.009,.024,.088,RIM)
            for i in range(10):
                g.box(-.489+i*.103,.138,.241,.084,.022,.087,'fabric:#706d62')


def kiosk(g):
    g.group('W3 · 宣传站 · 墙板与铝窗')
    w,d=WIDTH,DEPTH
    a=w/2
    g.box(0,d/2,.104,w,d,.206,RIM)
    g.box(0,d/2,.232,w-.051,d-.02,.053,CHALK)
    g.box(0,d/2,3.116,w,d,.115,'paint:#cdcdc8')
    g.box(0,d/2,3.179,w+.066,d+.067,.026,RIM)
    g.box(0,d/2,3.193,w-.106,d-.109,.014,'paint:#909696')
    for s in (-1,1):
        g.box(0,d*(s+1)/2,3.081,w+.06,.045,.113,CHALK)
        g.box(0,d*(s+1)/2,.105,w+.015,.032,.114,IRON)
        g.box(s*(a-.037),d*.5,1.649,.073,d-.06,2.932,CHALK)
        for y in (.029,d-.038):
            g.box(s*(a-.018),y,1.634,.076,.074,2.956,WHITE)
    g.box(0,d-.05,1.642,w-.116,.096,2.936,CHALK)
    g.box(0,.052,.851,w,.104,1.276,CHALK)
    g.box(0,.052,2.628,w,.104,.882,CHALK)
    for i in range(16):
        x=(i-7.5)*w/16
        for z,h in [(.86,1.224),(2.62,.847)]:
            g.box(x,-.003,z,.006,.003,h,'paint:#bcbbb8')
    last=-a
    for j,x in enumerate((-1.984,.232,2.456)):
        end=x-.576
        g.box((last+end)/2,.052,1.838,end-last,.104,.698,CHALK)
        last=x+.576
        window(g,x,j==0)
    g.box((a+last)/2,.052,1.838,a-last,.104,.698,CHALK)
    # Bent-metal roof stops and low ventilation grille are legible in the source.
    for x in (-3.614,3.528):
        g.box(x,.342,3.274,.395,.471,.154,RIM)
        for i in range(4):
            g.box(x,.113,3.23+.026*i,.362,.03,.011,IRON)
    g.box(-3.931,-.016,.605,.457,.063,.533,'metal:#594f4d')
    for j in range(10):
        g.box(-3.931,-.047,.377+j*.052,.464,.043,.032,WHITE)
    for x in (-3.123,3.222):
        g.box(x,-.066,3.103,.052,.145,.09,IRON)
        g.beam((x,-.081,3.146),(x,-.27,3.232),.013,IRON,7)
        g.box(x,-.27,3.223,.169,.061,.091,'metal:#7f7d77')
        g.box(x,-.264,3.174,.152,.044,.007,'ceramic:#b7b7ac')
    g.group('W3 · 宣传站 · 背侧推演')
    g.box(a+.008,1.134,1.29,.046,1.03,2.139,IRON)
    g.box(a+.041,1.134,1.286,.034,.959,2.08,WHITE)
    g.box(a+.061,1.134,1.823,.018,.814,.821,'smoked:#567273')
    g.box(a+.083,.754,1.178,.061,.061,.121,RIM)
    for z in (.426,1.19,1.94):
        g.cyl(a+.056,1.618,z,.021,.12,IRON,10)
    g.box(a+.184,1.128,.119,.377,1.152,.212,RIM)
    for j in range(9):
        g.box(a+.025+j*.04,1.128,.226,.017,1.061,.007,IRON)
    for x in (-a+.095,a-.091):
        g.cyl(x,d+.061,1.672,.037,2.927,CHALK,14)
        for h in (.271,1.392,2.995):
            g.cyl(x,d+.061,h,.046,.031,RIM,14)
            g.box(x,d+.016,h,.036,.094,.028,RIM)
    g.group('W3 · 西口原片 · 可辨字与色带')
    for text,x,wid in [('无偿献血',-2.482,1.896),('爱心',.485,.954),('生命',2.62,.961)]:
        lettering(g,text,x,-.009,2.663,wid,.405,RED,.013)
    for x,z,s in [(-3.836,2.756,.087),(3.337,.94,.066),(3.57,.756,.088)]:
        for j in (-1,1):
            oval(g,x+j*s*.456,-.013,z,s*.609,.009,s*.686,RED,10,5)
        g.face([(x-s,-.018,z-.043),(x,-.018,z-1.38*s),(x+s,-.018,z-.043)],RED)
    for i in range(2):
        colour=('paint:#73935c','paint:#c78599')[i]
        for j in range(22):
            u=2.3+.085*j
            h=.445+.162*sin(j*.311+i*2.03)
            g.box(u,-.012-i*.005,.216+h/2,.086,.008,h,colour)

def lantern(g,h):
    """Flared, four-sided lamp head and two bowed fabric panels."""
    lathe(g,0,0,0,[(0,.174),(.035,.174),(.064,.136),(.112,.118),(.345,.086),
                     (.384,.063),(h-.85,.047),(h-.796,.089),(h-.754,.105)],IRON,20)
    for i in range(4):
        a=tau*i/4+pi/4
        g.cyl(.129*cos(a),.129*sin(a),.048,.014,.029,'steel:#766d59',6)
    zh=h-.74
    for i in range(4):
        with g.at(0,0,a=pi*i/2):
            low,high=.088,.254
            a=(-low,-low,zh)
            b=(low,-low,zh)
            c=(high,-high,h-.108)
            d=(-high,-high,h-.108)
            g.face([a,b,c,d],'ceramic:#bcb09a')
            g.beam(a,d,.016,IRON,8)
            g.beam(d,c,.022,IRON,8)
            g.face([(-.287,-.287,h-.088),(.287,-.287,h-.088),(.076,-.076,h-.018),
                    (-.076,-.076,h-.018)],IRON)
            g.beam((-.287,-.287,h-.088),(.287,-.287,h-.088),.016,RIM,7)
    g.box(0,0,h-.021,.152,.152,.041,IRON)
    g.box(0,0,zh,.188,.188,.057,RIM)
    for s in (-1,1):
        for top in (h-1.977,h-1.121):
            g.beam((0,0,top),(s*.497,0,top),.019,IRON,8)
            g.cyl(0,0,top,.066,.057,RIM,12)
            g.cyl(s*.485,0,top,.025,.067,'bronze:#927255',8)
        # The small vertical lettering is not resolved in the photograph.
        # Keep the red substrate and sewn edge. Do not invent a slogan.
        for j in range(12):
            x0=(.082+j*.033)*s
            x1=x0+s*.033
            pts=[]
            for x,u in ((x0,j),(x1,j+1)):
                y=-.043*sin(u*pi/12)
                pts.append((x,y,h-1.972))
            for x,u in ((x1,j+1),(x0,j)):
                y=-.025*sin(u*pi/12)
                pts.append((x,y,h-1.124))
            g.face(pts,'fabric:#bd262c' if j not in (0,11) else 'fabric:#8c2323')
        for z in (h-1.934,h-1.157):
            g.box(s*.279,-.026,z,.389,.058,.028,'fabric:#debc82')
        for j in (0,1):
            g.box(s*(.094+.379*j),0,h-1.548,.009,.014,.845,'fabric:#ce9182')


def plaque(g,w,style):
    y=-.048
    gap=w-.119
    mat=('paint:#842023','paint:#f3ecdd','paint:#304879')[style]
    g.box(0,y,.432,gap,.023,.791,mat)
    for zz in (.042,.828):
        g.box(0,y-.009,zz,gap,.028,.019,WHITE)
    if not style:
        # Only the two lines legible on the panel in the 2017 west view.
        g.text('深入学习宣传贯彻党的十九大精神',-.137,y-.018,.592,gap*.71,.144,GOLD)
        g.text('努力在新时代开启新征程续写新篇章',.085,y-.018,.377,gap*.729,.139,GOLD)
        for x,z,r in ((-.443,.644,.08),(.422,.266,.091),(.343,.222,.041)):
            outline=[]
            for i in range(10):
                a=pi/2+i*tau/10
                d=r*(1 if i%2==0 else .406)
                outline.append((gap*x+d*cos(a),y-.019,z+d*sin(a)))
            for p,q in zip(outline,outline[1:]+outline[:1]):
                g.face([(gap*x,y-.019,z),p,q],GOLD)
        for j in range(2):
            pts=[((.305+.147*k/13)*gap,y-.016,.54+.176*sin(k*pi/40)+j*.024)
                 for k in range(14)]
            polyline(g,pts,.006,'paint:#bb623d',5)
    else:
        # The white and blue notices are occluded. Only their colour blocks remain.
        for j in range(11):
            u=j/10
            h=.111+u*u*.481
            g.box((u-.5)*gap*.908,y-.014,h/2+.086,gap/11.4,.008,h,
                  'paint:#567491' if style==1 else 'paint:#e9e1d4')


def rail(g):
    g.group('W3 · 西口 · 路缘内侧菱格护栏')
    for j,(x,y) in enumerate(FENCE):
        angle=atan2(FENCE[min(j+1,5)][1]-FENCE[max(j-1,0)][1],
                    FENCE[min(j+1,5)][0]-FENCE[max(j-1,0)][0])
        with g.at(x,y,LEVEL,angle):
            bevel(g,0,0,.027,.203,.308,.052,.009,RIM)
            for a in (-.07,.07):
                for b in (-.115,.115):
                    g.cyl(a,b,.057,.014,.021,IRON,6)
            bevel(g,0,0,.463,.094,.093,.861,.008,WHITE)
            g.box(0,0,.885,.125,.127,.027,RIM)
            g.box(0,0,.914,.117,.119,.037,WHITE)
            g.cyl(0,0,.948,.046,.039,WHITE,4,.012)
    for j,(p,q) in enumerate(zip(FENCE,FENCE[1:])):
        w=hypot(p[0]-q[0],p[1]-q[1])
        with g.at((p[0]+q[0])/2,(p[1]+q[1])/2,LEVEL,atan2(q[1]-p[1],q[0]-p[0])):
            for z in (.493,.813):
                g.box(0,0,z,w-.088,.049,.055,WHITE)
                for s in (-1,1):
                    g.box(s*(w/2-.081),0,z,.058,.063,.071,CHALK)
                    g.beam((s*(w/2-.082),-.031,z),(s*(w/2-.082),-.038,z),.007,RIM,8)
            if j in (1,3):
                n=round(w/.177)
                pitch=(w-.139)/n
                for k in range(n):
                    x=(k-n/2)*pitch
                    for s in (-1,1):
                        g.beam((x,.012*s,.653-s*.136),(x+pitch,.012*s,.653+s*.136),.0101,WHITE,7)
                for s in (-1,1):
                    g.box(s*(w/2-.068),0,.657,.025,.038,.276,WHITE)
            else:
                g.group('W3 · 西口 · 2017 护栏画面')
                plaque(g,w,{0:1,2:0,4:2}[j])
                g.group('W3 · 西口 · 路缘内侧菱格护栏')

def foliage(g,x,y,z,rx,ry,rz,rng,n=150):
    palette=('leaf:#233723','leaf:#35512a','leaf:#405935',
             'leaf:#50693c','leaf:#496039','leaf:#213921')
    oval(g,x,y,z,rx*.866,ry*.81,rz*.89,'leaf:#293925',10,6)
    for j in range(n):
        a=2.399963*j
        elev=rng.uniform(-.88,.997)
        u=(1-elev*elev)**.5*rng.uniform(.743,1.084)
        p=x+rx*cos(a)*u,y+ry*sin(a)*u,z+rz*elev
        with g.at(*p,a+rng.uniform(-.43,.47)):
            c=rng.choice(palette)
            b=rng.uniform(.019,.034)
            h=rng.uniform(-.046,.087)
            g.face([(-.03,0,-.011),(.025,-b,.01),(.096,0,h),(.025,0,.002)],c)
            g.face([(-.03,0,-.011),(.025,0,.002),(.096,0,h),(.025,b,.011)],c)


def basin(g):
    g.group('W3 · 宣传站 · 山石与绿篱位置推演')
    rng=Random(492)
    # Preserve the standing and walking lane to the west, and the lamp base.
    length=6.916
    x,y=0,-.603
    g.box(x,y,.083,length,.923,.169,'stone:#837769')
    g.box(x,y,.171,length-.121,.802,.04,'soil:#524534')
    for s in (-1,1):
        g.box(x+s*(length/2-.038),y,.124,.074,.923,.241,'stone:#938579')
        g.box(x,y+s*.436,.125,length-.148,.058,.248,'stone:#94887b')
    for j in range(46):
        a,b=rng.uniform(-3.36,3.36),rng.uniform(-.374,.351)
        oval(g,a,y+b,.207,.123,.085,.058,rng.choice(
             ('stone:#8f8a82','stone:#62605a','stone:#a09b8e')),7,4)
    for j in range(5):
        size=1.-j*.093
        a=.123+j*.046
        points=[]
        for i in range(13):
            q=i*tau/13
            r=rng.uniform(.87,1.06)*size
            points.append((a+r*1.04*cos(q),y+r*.348*sin(q),.187+j*.139+.033*sin(3*q)))
        rows=[points,[(u+.033,v,z+.064) for u,v,z in points],
              [(a+(u-a)*.91,y+(v-y)*.836,z+.147) for u,v,z in points]]
        strip(g,rows,'stone:#8c8b7e' if j%2 else 'stone:#b0ac9e',caps=True)
    for u in (-2.886,-1.833,-1.037,2.882):
        g.cyl(u,y,.418,.037,.471,STEM,7)
        foliage(g,u,y,.619,.554,.401,rng.uniform(.313,.513),rng,270)
    # Broad clipped pine, partly hiding the right window in the original.
    trunk=[(2.056,y,.175),(1.909,y,.796),(2.134,y+.051,1.218),
           (1.907,y+.081,1.681),(2.061,y+.062,2.002),(1.973,y+.016,2.334)]
    for j,(a,b) in enumerate(zip(trunk,trunk[1:])):
        g.beam(a,b,.063-.008*j,STEM,9)
        for s in (-1,1):
            t=(b[0]+s*(.612-.081*j),y+rng.uniform(-.214,.235),b[2]+s*.046)
            g.beam(b,t,.024,STEM,7)
            foliage(g,*t,.437-.04*j,.261,.117,rng,130)
    foliage(g,1.955,y+.015,2.479,.353,.223,.125,rng,140)
    x=-2.386
    g.cyl(x,y,.811,.038,1.334,STEM,7)
    for i in range(21):
        a=tau*i/21
        p=(x,y,.717+.037*i)
        q=(x+.334*cos(a),y+.21*sin(a),1.718+.457*sin(3*a))
        g.beam(p,q,.012,STEM,6)
        r=(q[0]+.178*cos(a),q[1]+.133*sin(a),q[2]+.327)
        g.beam(q,r,.005,STEM,5)
        if i%3==0:foliage(g,*r,.12,.092,.068,rng,26)


def build(g,year):
    if year!='2017':
        raise ValueError('Only documented in December 2017')
    with g.at(*CENTRE,LEVEL,HEADING):
        kiosk(g)
        basin(g)
    g.group('W3 · 西口 · 两盏双旗锥灯')
    for x,y,h in POSTS:
        with g.at(x,y,LEVEL,-1.376):
            lantern(g,h-LEVEL)
    rail(g)
    from west_crowns import build as grow
    grow(g)
    from west_square import build as square
    square(g)
    from west_retail import build as retail
    retail(g)
    from west_cycles import build as cycles
    cycles(g)

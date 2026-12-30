"""Jiangyin S1. Reprojected portal shell, plus conjectural public circulation.
XY is east/north, Z is up. Each local camera looks along +Y. See research/station.
"""
from math import sin, cos, tan, radians, pi, tau
from random import Random
from functools import lru_cache

EXITS = [(1,-41.,-28.,0.,.044),(2,16.,-28.,0.,.044),(3,19.,105.,pi+radians(8.71),.104)]
HOLES = [(x-1.9*sin(a),y+1.9*cos(a),7.32,11.6,a) for _,x,y,a,_ in EXITS]
# Local front edge of lowest step is at y=-10.40. Units are metres.
FRONT, POST, WIDTH = -10.4,-5.322,7.152
HALL = -5.80
CAMERAS = {}
for (n,x,y,a,z),(offset,dist,height,yaw,pitch,roll) in zip(EXITS,[
        (-.810,8.065,1.590,3.492,.750,-.576),(-.191,5.694,1.554,.077,2.448,-.219),
        (-1.005,8.879,1.850,3.682,1.375,-.889)]):
    ca,sa=cos(a),sin(a)
    eye=(x+offset*ca-(FRONT-dist)*sa,y+offset*sa+(FRONT-dist)*ca,z+height)
    goal=(eye[0]+12*sin(radians(yaw)-a),eye[1]+12*cos(radians(yaw)-a),
          eye[2]+12*tan(radians(pitch)))
    CAMERAS['station' if n==2 else 'exit'+str(n)]=(eye,goal,28.082,4/3,None,5.6,roll)
CAMERAS.update({
    'station_step': ((17.48,-40.27,1.02),(15.96,-37.38,.39),39),
    'station_sign': ((15.79,-37.876,2.062),(15.996,-33.296,3.497),43),
    'station_handrail': ((18.52,-34.91,1.588),(19.23,-31.56,1.23),37),
    'station_steel': ((12.38,-37.95,1.74),(15.68,-33.36,3.29),21),
    'station_entry':((16.49,-36.85,1.98),(15.74,-30.38,2.085),20),
    'station_rail':((16.97,-31.10,1.84),(15.41,-25.40,-.80),20),
    'station_exit':((17.91,-19.83,-3.19),(17.8,-29.45,.85),20),
    'station_landing':((16.33,-12.51,-4.19),(15.63,-20.8,-3.54),22),
    'station_hall':((-5.57,-10.13,-4.18),(-6.83,8.51,-3.62),22),
    'station_gate':((-8.67,-2.60,-4.39),(-6.62,1.30,-4.96),26),
})
# Linear, eye-level walk. The metre-accurate lane centre is x=16-2.218.
# Long segments should receive proportionally more interpolated frames.
PATHS = {
    'station_walk': [
        (CAMERAS['station'][0], CAMERAS['station'][1],28.082),
        ((14.084,-38.59,1.644),(15.72,-30.97,1.99),25.),
        ((14.011,-37.54,2.094),(15.43,-29.76,1.93),24.),
        ((13.782,-31.66,2.094),(13.88,-24.11,-.44),22.),
        ((13.782,-29.727,2.094),(13.782,-21.52,-1.833),22.),
        ((13.782,-21.86,-2.43),(13.782,-14.62,-4.49),22.),
        ((13.782,-18.783,-4.20),(13.782,-11.46,-4.25),22.),
        ((13.782,-12.86,-4.20),(7.28,-11.115,-4.08),23.),
    ]
}
STEEL='steel:#939b9d'
TRIM='steel:#565b61'
LIGHT='light:#fff5cd'
AL='metal:#bdc4c5'
SLATE='metal:#35414a'
SHADOW='metal:#232a32'
BLACK='plastic:#161819'
GASKET='plastic:#293338'
WHITE='metal:#eaeae4'
GL='glass:#c9efec'
EDGE='glass:#6eaba5'
INK='#1d2126'
RED='paper:#a21926'
GOLD='metal:#d3ab5e'
STONE='granite:#bdbab2'
JOINT='stone:#615c56'

def ramp(g,x0,x1,y0,y1,z0,z1,h,c):
    # A board with a sloped *upper* surface and vertical end cuts.
    g.geom([(x,y,z+d) for d in (-h,0.) for y,z in ((y0,z0),(y1,z1)) for x in (x0,x1)],
           [(0,2,3,1),(4,5,7,6),(0,1,5,4),(1,3,7,5),(3,2,6,7),(2,0,4,6)],c)

def screw(g,x,y,z,size=.023,axis='y'):
    if axis=='x':
        g.beam((x,y,z),(x-.009,y,z),size*1.28,AL,12)
        g.beam((x-.009,y,z),(x-size*.87,y,z),size,STEEL,6)
    else:
        g.beam((x,y,z),(x,y-.007,z),size*1.27,AL,14)
        g.beam((x,y-.007,z),(x,y-size*.82,z),size,STEEL,6)

def label(g,line,x,y,z,w,h,color):
    """Optical spacing for English names on the photographed backplate."""
    from mesh import glyph
    widths=[]
    for c in line:
        gl=glyph(c)
        pts=[u for tri in gl for u,v in tri]
        widths.append((min(pts),max(pts)) if pts else (0,222))
    units=sum(b-a for a,b in widths)+61*(len(line)-1)
    progress=x-w*.5
    for c,(a,b) in zip(line,widths):
        for tri in glyph(c):
            g.face([(progress+(u-a)*w/units,y,z+(v/1000-.349)*h) for u,v in tri],color)
        progress+=(b-a+61)*w/units

@lru_cache(None)
def scroll_faces():
    """A serif type approximation to the photographed handwritten banners."""
    from mesh import glyph,Pen,triangles,Polygon
    from fontTools.ttLib import TTFont
    from pathlib import Path
    font=Path('/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc')
    text='登程且赏园林景携梦当酬博爱心'
    if not font.exists():return {ch:glyph(ch) for ch in text}
    with TTFont(font,fontNumber=2) as tt:
        gs=tt.getGlyphSet()
        result={}
        for ch in text:
            pen=Pen(gs);pen.shape=Polygon()
            gs[tt.getBestCmap()[ord(ch)]].draw(pen)
            result[ch]=list(triangles(pen.shape.simplify(3)))
    return result

def plaque(g,num,y):
    # Flat face of suspended backplate. Schematic vector logos, independent of bitmap assets.
    with g.at(0,y,3.503):
        g.box(0,.023,0,3.208,.074,.437,TRIM)
        g.box(0,-.017,0,3.189,.012,.414,'paper:#c3c3bc')
        for x in (-1.575,1.575):
            for z in (-.188,.188):screw(g,x,-.024,z,.008)
        # Rail pictogram, vehicle and parallel tracks.
        with g.at(-1.374,-.025,0):
            for side in (-1,1):
                g.box(.106*side,0,0,.008,.004,.201,INK)
                g.box(0,0,.102*side,.211,.004,.008,INK)
            for z in (-.053,-.077):g.box(0,0,z,.18,.005,.013,INK)
            g.box(0,0,.024,.164,.005,.087,INK)
            for i in range(4):g.box(-.061+i*.041,-.004,.032,.025,.004,.041,WHITE)
        # Wuxi red roundel with two rising strokes.
        g.beam((-1.131,-.024,0),(-1.131,-.029,0),.105,RED,44)
        for dz in (-.029,.029):
            for k in range(20):
                def pt(j):
                    return -1.131+(j-10)*.009,-.031,dz+.016*sin((j-10)*.31+pi)
                g.beam(pt(k),pt(k+1),.007,WHITE,6)
        for line,x,z,w,h in [('无锡地铁',-.801,.033,.401,.094),('WUXI METRO',-.802,-.058,.413,.064),
                            ('中山公园站',.355,.043,.656,.119),('Zhongshan Park',.355,-.075,.667,.083),
                            (str(num),1.117,.004,.176,.246),('号口',1.352,.047,.265,.112),
                            ('Entrance',1.356,-.073,.311,.069)]:
            if line.isascii():
                label(g,line,x,-.030,z,w,h,'paper:#0b0d11')
            else:g.text(line,x,-.030,z,w,h,'paper:#0b0d11')
        g.box(-.456,-.025,0,.248,.007,.140,RED)
        label(g,'S1',-.498,-.031,0,.138,.119,WHITE)
        g.text('线',-.371,-.031,.022,.053,.061,WHITE)
        label(g,'Line',-.371,-.031,-.033,.066,.035,WHITE)

def scroll(g,s,y):
    # Grass-script reading partly uncertain. Serif glyphs are mildly varied to recall the brush lettering.
    rng=Random(s*4573)
    with g.at(s*3.789,y,2.077):
        g.box(0,.017,0,.382,.036,2.633,'paper:#761019')
        g.box(0,-.002,0,.373,.006,2.568,'paper:#751326')
        for t in (-1,1):
            for d in (0,.009):
                g.box(t*(.165-d),-.008,0,.0035,.003,2.489,GOLD)
                g.box(0,-.008,t*(1.245-d),.326,.003,.0035,GOLD)
            for a in (-1,1):
                for j in range(3):
                    g.box(a*(.152-j*.012),-.011,t*1.219,.007,.006,.049-j*.009,GOLD)
                    g.box(a*.14,-.011,t*(1.231-j*.011),.048-j*.007,.006,.006,GOLD)
        for j in range(172):
            d=.0017+rng.random()*.0035
            g.box(rng.uniform(-.155,.155),-.009,rng.uniform(-1.21,1.21),d,.002,d*1.23,GOLD)
        for k,ch in enumerate('登程且赏园林景' if s>0 else '携梦当酬博爱心'):
            w,h=rng.uniform(.183,.213),rng.uniform(.221,.257)
            for tri in scroll_faces()[ch]:
                g.face([(.007*sin(k*3+s)+(u/1000-.50)*w+(v/1000-.38)*.023,
                         -.014,1.044-.345*k+(v/1000-.38)*h) for u,v in tri],'paper:#231719')
        for k in range(2):
            g.box(.146*s,-.018,s*(.818-.042*k),.022,.003,.034,'paper:#5b1514')

def lamp(g,x,y,z,w,d,drop=.016):
    g.box(x,y,z+.012,w+.050,d+.045,.049,TRIM)
    g.box(x,y,z+.007,w+.024,d+.026,.052,AL)
    g.box(x,y,z-drop-.002,w,d,.008,'opal:#fff4d8')

def metal_roof(g):
    # Steel I-section across the front, deep return channels, a bolted web.
    y=-8.754
    g.box(0,y+.091,4.258,8.106,.025,.399,'metal:#464a4c')
    for z,d,t in ((4.041,.245,.023),(4.287,.211,.013),(4.475,.247,.022)):
        g.box(0,y+d/2,z,8.173,d,t,TRIM if z>4.15 else STEEL)
    for x in (-3.54,0.,3.54):
        for dx in (-.062,.062):
            for dz in (-.054,.054):screw(g,x+dx,y+.077,4.165+dz,.023)
    g.box(0,-.288,4.426,8.045,16.704,.120,SLATE)
    for k in range(-12,13):
        g.box(k*.319,-.288,4.501,.023,16.67,.049,TRIM)
    for side in (-1,1):
        for x in (3.383,3.941):
            g.box(side*x,-.174,4.217,.038,16.749,.393,TRIM)
            g.box(side*x,-.174,4.037,.201,16.749,.046,STEEL)
        for j in range(10):g.box(3.538*side,-7.062+j*1.598,4.227,1.071,.093,.275,TRIM)
    # Slight slope of the outboard soffit is apparent from the line intersections.
    ramp(g,-3.785,3.785,y+.18,POST,4.113,3.908,.099,SHADOW)
    for k in range(16):
        x=(k-8)*.387
        ramp(g,x,x+.381,y+.158,POST,4.010,3.817,.046,
             ('metal:#b6babe','metal:#bec0c2','metal:#b1b5b6')[k%3])
    for s in (-1,1):
        lamp(g,s*1.644,-7.467,3.876,1.186,.519)
        g.area(s*1.644,-7.467,3.837,1.16,.51,39,4200)

def curve_roof(g):
    # Dark rolled eaves, silver longitudinal standing seams and weathered side caps.
    g.box(0,.557,3.991,8.784,15.23,.259,'paint:#20232c')
    g.box(0,.489,3.618,7.607,15.029,.485,WHITE)
    for i in range(9):
        g.box((i-4)*.833,-7.039,3.622,.827,.038,.533,
              'metal:#c5c6c1' if i%2 else 'metal:#cacbca')
    for d in (-.122,.122):
        g.box(0,-7.057,3.991+d,8.781,.031,.019,TRIM)
    def yz(t):
        return -6.858+t*2.89,4.12+1.566*(.15*t+.85*t*t)
    for i in range(20):
        a,b=i/20,(i+1)/20
        y,z=yz(a);u,v=yz(b)
        w=3.61-.178*a
        ramp(g,-w,w,y,u,z,v,.075,'metal:#9ba5b8')
        for j in range(-19,20):
            x=j*.154
            g.beam((x,y,z+.005),(x,u,v+.005),.022 if j%2==0 else .008,STEEL,8)
        for side in (-1,1):
            for j in (0,1):
                x=(3.04+j*.34-.13*a)*side
                ramp(g,x-.169,x+.169,y,u,z+.079,v+.079,.096,
                     ('metal:#afb7c1','metal:#a1a9b4')[j])
                if i in (3,9,14,19):
                    g.box(x,u,v+.082,.339,.009,.009,TRIM)
            g.beam((side*(2.86-.13*a),y,z+.088),(side*(2.86-.13*b),u,v+.088),.036,SLATE,7)
    # Narrow folded ridges, dark standing seam returns and raised rolled caps.
    for k in range(18):
        a,b=k/18,(k+1)/18
        y,z=yz(a);u,v=yz(b)
        for j in range(-7,8):
            x=j*.379
            ramp(g,x-.019,x+.019,y,u,z+.068,v+.068,.072,'metal:#657084')
            ramp(g,x+.02,x+.054,y,u,z+.021,v+.021,.022,TRIM)
        for sd in (-1,1):
            x=(3.454-.137*a)*sd
            g.beam((x,y,z+.092),(x-.137*sd/18,u,v+.092),.012,SLATE,10)
    g.box(0,-3.968,5.741,6.786,.153,.091,STEEL)
    ramp(g,-3.46,3.46,-3.94,8.03,5.671,4.169,.122,'metal:#939da7')
    for i in range(-17,18):
        g.beam((i*.201,-3.94,5.682),(i*.201,8.03,4.183),.024,STEEL,8)
    for s in (-1,1):
        # Solid returns along the long roof, so no cavity opens at the sides.
        for i in range(20):
            y,z=yz(i/20);u,v=yz((i+1)/20)
            X=3.13*s
            g.face([(X,y,4.105),(X,u,4.105),(X,u,v),(X,y,z)],TRIM)
        g.face([(X,-3.968,4.105),(X,8.03,4.105),(X,8.03,4.169),(X,-3.968,5.671)],TRIM)
        x=4.001*s
        g.cyl(x,POST-.149,2.17,.054,3.546,WHITE,16)
        for z in (.535,1.21,2.01,3.31):g.cyl(x,POST-.149,z,.068,.074,AL,16)

def inner_ceiling(g,n):
    # Only two rows of two panels can be seen in exit 3. The other two have four.
    rear=1.594 if n==3 else 3.047
    tint='metal:#434951' if n==3 else 'metal:#b9bdba'
    def height(y):return 3.088+(rear-3.088)*(y+4.988)/12.817
    ramp(g,-3.715,3.715,-5,7.9,3.192,rear+.101,.072,SHADOW)
    for j in range(4):
        y=-5.+j*3.2;u=y+3.195
        for i in range(16):
            x=-2.53+i*.31625
            ramp(g,x,x+.311,y,u,height(y)+.018,height(u)+.018,.034,tint)
        for s in (-1,1):
            if n!=3:
                ramp(g,s*2.513-.12,s*2.513+.12,y,u,height(y),height(u),.039,TRIM)
            for k in range(3):
                v=y+.51+k*1.069
                g.box(s*3.044,v,height(v)+.047,1.059,.088,.13,TRIM)
    for y in ([-2.2,2.496] if n==3 else [-3.584,-.37,2.838,6.035]):
        for s in (-1,1):
            if n==3:
                for dx,dy,dz,c in [(.487,.334,.038,TRIM),(.457,.311,.051,LIGHT)]:
                    ramp(g,s*1.296-dx,s*1.296+dx,y-dy,y+dy,
                         height(y-dy)-dz,height(y+dy)-dz,.009,c)
            else:lamp(g,1.394*s,y,height(y)-.071,.963,.488)
            g.area(1.394*s,y,height(y)-.115,.963,.528,64 if n==3 else 40,3950)
    if n==3:
        for s in (-1,1):
            g.box(s*3.262,1.3,3.21,.792,13.273,.277,WHITE)
            for j in range(16):
                g.box(s*3.079,-4.64+j*.784,3.063,.546,.54,.076,AL)

def shell(g,n):
    # Stainless supports, stone plinth, low-iron glazing and joint hardware.
    col=WHITE if n==3 else TRIM
    for side in (-1,1):
        x=side*3.790
        g.box(x,POST+.201,2.053,.429,.425,3.307,col)
        g.box(x,POST-.032,2.055,.406,.041,3.278,col if n==3 else 'metal:#747e81')
        for k in (-1,1):
            g.box(x+k*.193,POST-.044,2.05,.018,.027,3.226,AL)
            screw(g,x+k*.134,POST-.053,.561,.012)
            g.box(x+k*.217,POST+.226,2.037,.014,.423,3.168,STEEL if n!=3 else WHITE)
        g.box(x,-5.341,.288,1.009,1.195,.541,STONE)
        g.box(x,-5.341,.581,1.054,1.209,.049,'granite:#959897')
        g.box(x,1.612,.228,.61,12.745,.638,STONE)
        g.box(x,1.614,.574,.65,12.75,.058,TRIM)
        # Base rail, top rail and clear vertical joints.
        for z in (.638,3.099):
            g.box(3.659*side,1.56,z,.143,12.983,.094,col)
            g.box(3.659*side,1.56,z-.009,.146,12.983,.031,STEEL)
        for j in range(10):
            y=-4.889+j*1.267
            g.box(3.660*side,y+.636,1.871,.019,1.256,2.381,GL)
            g.box(3.660*side,y+.008,1.87,.022,.012,2.392,EDGE)
            g.box(3.736*side,y,1.882,.142,.021,2.402,GL)
            for z in (.734,2.985):
                g.box(3.638*side,y,z,.067,.124,.115,STEEL)
                for d in (-.039,.039):screw(g,3.603*side,y+d,z,.014,'x')
        # Low glass-pivot bracket and brushed-metal thresholds at the turn-in.
        for j in range(5):
            u=-4.59+j*.222
            g.box(side*3.429,u,.555,.283,.219,.047,STEEL)
            g.cyl(side*3.395,u,.582,.014,.012,TRIM,10)
        # Surface-mounted vertical tubular rails at the mouth of the stair.
        for j in range(2):
            y=-4.827+j*.895
            g.cyl(side*3.345,y,1.107,.031,1.313,STEEL,14)
            g.cyl(side*3.345,y,.469,.078,.042,AL,16)
        g.beam((side*3.345,-4.965,1.768),(side*3.345,-3.775,1.768),.039,AL,18)
        with g.at(side*3.343,-4.397,1.327,-side*pi/2):
            g.box(0,0,0,.716,.045,.298,'paper:#ede1cf')
            g.text('禁止攀爬',0,-.024,.058,.504,.087,RED)
            g.text('禁止抛物',0,-.024,-.06,.504,.087,RED)
        for y in (-4.852,7.783):
            g.box(3.729*side,y,1.955,.253,.124,2.94,col)
        scroll(g,side,POST-.096)
    g.box(0,7.882,.266,7.984,.322,.799,STEEL)
    for i in range(6):
        x=(i-2.5)*1.219
        g.box(x,7.817,1.936,1.21,.024,2.484,GL)
        g.box(x-.609,7.816,1.936,.022,.069,2.486,TRIM)
    for s in (-1,1):
        g.beam((s*3.587,7.655,3.076),(s*.344,7.655,.658),.023,STEEL,10)
        g.box(s*3.58,POST-.058,3.537,.14,.053,.191,TRIM)
        # Suspended small housings visible against the entrance beam.
        x=s*1.559
        g.cyl(x,-5.768,3.647,.024,.467,AL,10)
        g.box(x,-5.76,3.468,.081,.146,.159,GASKET)
        g.box(x,-5.838,3.475,.046,.014,.127,BLACK)
    g.box(0,POST+.129,3.48,7.391,.447,.61,col if n!=3 else TRIM)
    g.box(0,POST-.087,3.167,7.283,.097,.045,STEEL)
    g.box(0,POST-.104,3.787,7.492,.119,.037,SLATE)
    g.box(0,POST+.177,3.132,7.288,.316,.063,AL)
    for s in (-1,1):
        g.box(3.593*s,POST+.035,1.807,.036,.1,2.687,SLATE)
        g.box(3.593*s,POST-.015,1.173,.029,.024,.275,'plastic:#f2bd49')
    if n==3:curve_roof(g)
    else:metal_roof(g)
    inner_ceiling(g,n)
    # Visible pendant dome and its canopy mounting, no internal equipment.
    x,y,z=(3.121,-6.377,3.332) if n==3 else (2.958,-7.392,3.874)
    g.cyl(x,y,z-.119,.021,.244,STEEL,12)
    g.cyl(x,y,z-.241,.093,.049,TRIM,18)
    g.cyl(x,y,z-.336,.131,.137,SHADOW,24,.093)
    g.cyl(x,y,z-.409,.147,.032,BLACK,24)
    g.ball(x,y,z-.438,.109,.109,.124,'plastic:#24282e',16)
    g.box(x,y-.101,z-.453,.095,.039,.081,'plastic:#394654')
    plaque(g,n,-7.07 if n==3 else POST-.134)

def build(g,year):
    if str(year)!='2025':return
    from station_forecourt import forecourt
    from station_public import descent,concourse
    for n,x,y,a,z in EXITS:
        with g.at(x,y,z,a):
            g.group(f'S3 · {n}号口 · 照片拟合 · 立面钢构及玻璃')
            shell(g,n)
            forecourt(g,n)
            descent(g,n,HALL-z)
    concourse(g)

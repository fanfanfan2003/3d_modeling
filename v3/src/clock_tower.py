"""Clock tower observed from the west plaza in 2017 and beyond S1 exit 3 in 2025."""
from clock_shared import *

W=14.232
H=42.536
MD=48.20
T=12.26
HEAD=57.34
APEX=59.99
STONE=('stone:#a59b86','stone:#a79a82','stone:#a8a088','stone:#a39a84')
PATINA='stone:#837c70'
BRICK='granite:#a19786'
DIAL='ceramic:#eae7d6'
FADE='ceramic:#b7b5ad'
BRZ='metal:#4a332e'

def dial(g,side):
    """Two hands read independently on the two visible faces. Neither gives EXIF time."""
    g.box(0,.045,0,5.20,.09,4.97,BRICK)
    g.box(0,-.012,0,5.06,.038,4.84,LIME)
    trim(g,0,-.05,0,4.98,4.76,.041,.039,PATINA)
    for i in range(4):
        a=(2*i+1)*pi/4
        x,z=2.012*(1 if cos(a)>0 else -1),1.893*(1 if sin(a)>0 else -1)
        disc(g,x,-.059,z,.32,.038,CAP,20)
        disc(g,x,-.078,z,.271,.021,LITE,20)
        for j in range(6):
            b=j*pi/3
            u=x+.187*cos(b);v=z+.187*sin(b)
            disc(g,u,-.097,v,.079,.026,CAP,8)
        disc(g,x,-.096,z,.081,.022,GROUT,10)
        for j in (-1,1):
            p,q=x-1.13*cos(a),z-1.13*sin(a)
            span(g,(x+.295*j,z-.295*j),(p+.58*j,q-.58*j),-.074,.052,.041,CAP)
    disc(g,0,-.073,0,2.344,.092,PATINA,64)
    disc(g,0,-.132,0,2.30,.048,DIAL,80)
    ring_xz(g,0,-.16,0,2.26,2.291,.021,BRZ,72)
    disc(g,0,-.162,0,1.586,.048,FADE,72)
    ring_xz(g,0,-.187,0,1.558,1.597,.038,PATINA,72)
    # Clockwise numerals. The text baseline follows the local tangent.
    for i,s in enumerate(['XII','I','II','III','IV','V','VI','VII','VIII','IX','X','XI']):
        a=i*pi/6
        step=.214
        def point(u,v):
            return (u*cos(a)+v*sin(a),-u*sin(a)+v*cos(a))
        center=0
        widths=[.146 if ch=='I' else .31 for ch in s]
        xx=-sum(widths)/2
        for ch,w in zip(s,widths):
            center=xx+w/2
            a1,a2=1.688,2.186
            if ch=='I':
                span(g,point(center,a1),point(center,a2),-.18,.062,.033,INK)
            elif ch=='V':
                for sign in (-1,1):
                    span(g,point(center,a1),point(center+.136*sign,a2),
                         -.18,.067 if sign<0 else .039,.033,INK)
            elif ch=='X':
                for sign in (-1,1):
                    span(g,point(center-.127*sign,a1),point(center+.127*sign,a2),
                         -.18,.067 if sign<0 else .038,.033,INK)
            for zz in [a1,a2]:
                span(g,point(xx,zz),point(xx+w-.026,zz),-.188,.024,.032,INK)
            xx+=w
        x,z=point(0,2.224)
        disc(g,x,-.19,z,.027,.046,BRZ,8)
    for k in range(60):
        a=k*tau/60
        s,c=sin(a),cos(a)
        span(g,(1.46*s,1.46*c),(1.535*s,1.535*c),-.192,
             .023 if k%5 else .038,.018,GROUT)
    for i,(a,l,b,y,c) in enumerate([
        ((-1.38 if side%2==0 else -1.023),1.498,.119,-.244,INK),
        ((.37 if side%2==0 else 1.165),1.98,.069,-.302,'metal:#763f34')]):
        shape=[(-b*.43,-.675),(-b*1.08,-.441),(-b*.39,-.228),(-b*.53,.345),
                (-b,.6),(-b*.672,l-.301),(0,l),(b*.672,l-.301),(b,.6),(b*.53,.345),
                (b*.39,-.228),(b*1.08,-.441),(b*.43,-.675)]
        prism(g,[(x*cos(a)+z*sin(a),-x*sin(a)+z*cos(a)) for x,z in shape],y,.045,c)
        g.beam((.61*sin(a),y-.03,.61*cos(a)),((l-.275)*sin(a),y-.03,(l-.275)*cos(a)),
               .011,BRASS,5)
    disc(g,0,-.313,0,.203,.119,BRZ,24)
    disc(g,0,-.38,0,.119,.035,BRASS,24)
    disc(g,0,-.401,0,.062,.018,INK,12)

def pediment(g):
    # Cream half-disc with five keystones above the dial.
    z=54.89
    disc(g,0,-.092,z,2.366,.102,'stone:#988e7e',56)
    # Lower half of the round recess is concealed by the clock base.
    for i in range(7):
        t=.022+i*pi/6
        if t>pi:continue
        span(g,(.96*cos(t),z+.96*sin(t)),(2.355*cos(t),z+2.355*sin(t)),
             -.151,.042,.02,GROUT)
    ring_xz(g,0,-.155,z,.94,.981,.036,GROUT,32,0,pi)
    ring_xz(g,0,-.158,z,2.285,2.34,.047,PATINA,32,0,pi)
    ring_xz(g,0,-.187,z,2.335,2.528,.29,CAP,36,0,pi)
    ring_xz(g,0,-.337,z,2.522,2.605,.096,LITE,36,0,pi)
    g.box(0,-.139,z-.046,5.43,.25,.108,CAP)
    # The lower edge of the tympanum follows the fan recess.
    pts=[(-6.197,56.09),(-6.197,57.173),(-4.45,57.173),(0,59.781),
         (4.45,57.173),(6.197,57.173),(6.197,56.09),(2.321,56.09)]
    r=2.6
    end=1.2
    a=atan2(end,sqrt(r*r-end*end))
    pts.extend((r*cos(a+(pi-2*a)*i/32),z+r*sin(a+(pi-2*a)*i/32)) for i in range(33))
    prism(g,pts,-.205,.33,LIME)
    for side in (-1,1):
        for zz,dep,t,col in [(56.97,.39,.16,CAP),(57.123,.504,.152,LITE),
                             (57.245,.61,.109,PATINA),(57.345,.718,.129,CAP)]:
            span(g,(0,zz+2.565),(4.573*side,zz),-.21,t,dep,col)
            g.box(5.58*side,-.21,zz,2.106,dep,t,col)
        span(g,(0,59.536),(side*4.36,56.903),-.406,.072,.095,LITE)
    for side in (-1,1):
        for x in (3.85,5.496):
            # Tapered shaft, torus, fillets, echinus and square abacus.
            u=side*x
            g.box(u,-.236,48.716,1.26,1.29,.176,CAP)
            lathe(g,u,-.236,[(.622,48.807),(.617,48.915),(.535,48.988),
                              (.538,49.127),(.481,49.181),(.456,55.189),
                              (.481,55.231),(.484,55.31),(.449,55.338),
                              (.501,55.421),(.537,55.51),(.539,55.593),
                              (.585,55.656),(.608,55.796)],LIME,20)
            for zz,rr in [(49.001,.559),(49.127,.557),(55.293,.498),(55.581,.567)]:
                g.cyl(u,-.236,zz,rr,.046,CAP,20)
            g.box(u,-.236,55.943,1.269,1.292,.299,LITE)
        g.box(4.664*side,.023,56.13,3.39,1.84,.206,CAP)
        g.box(4.664*side,.022,56.25,3.526,1.933,.07,LITE)

def shaft(g):
    # Slit windows are visible high on the west face. North faces show horizontal ribbons.
    for j in range(4):
        with g.at(0,0,0,j*pi/2):
            with g.at(0,-W/2,0):
                for i,(lo,hi) in enumerate(zip(
                    [.04,6.02,10.653,14.834,19.511,24.484,29.087,33.234,37.01,40.53],
                    [6.02,10.653,14.834,19.511,24.484,29.087,33.234,37.01,40.53,H])):
                    z=(lo+hi)/2
                    if j==0:
                        width,h,x=5.57,min(hi-lo-.43,1.862),-2.47
                    elif j==1:
                        width,h,x=1.72,min(hi-lo-.38,.88),-3.97
                    else:
                        width,h,x=5.31,1.442,0
                    c=STONE[(i+j*7)%len(STONE)]
                    if i<2 or (i<5 and j in (2,3)):
                        panels(g,0,0,z,W,hi-lo,5,3,STONE,t=.052)
                        continue
                    coords=[x] if j!=1 else [x,x+2.87]
                    intervals=[-W/2]
                    for xx in coords:intervals.extend((xx-width/2,xx+width/2))
                    intervals.append(W/2)
                    for p,q in zip(intervals[::2],intervals[1::2]):
                        g.box((p+q)/2,.108,z,q-p,.216,hi-lo-.026,c)
                    for xx in coords:
                        for s in (-1,1):
                            g.box(xx,.108,z+s*(h*.5+(hi-lo-h-.026)*.25),width,.216,
                                  (hi-lo-h-.026)*.5,c)
                        curtain(g,xx,.114,z,width-.025,h-.026,5 if j!=1 else 2,1,
                                [DGLASS,'metal:#34424b','metal:#263741'],GASKET)
                        g.box(xx,.038,z-h/2,width+.105,.206,.047,CAP)
                        if j==1:
                            g.box(xx,.048,z,width-.108,.021,h-.118,TINT)
                            for k in range(6):
                                g.box(xx,.079,z-.342+.137*k,width-.11,.071,.024,'metal:#8d8981')
                            g.box(xx,.028,z,.039,.046,h-.112,STEEL)
    # Hollow outer quarter with a recessed core.
    g.box(0,0,H/2,W-.49,W-.49,H,'stone:#777166')
    for z,w,h,c in [
        (42.52,W+.11,.173,PATINA),(42.704,W+.266,.194,CAP),
        (42.872,W+.44,.16,LITE),(43.467,W+.14,1.03,LIME),
        (44.055,W+.46,.193,PATINA),(44.214,W+.71,.14,CAP),
        (44.344,W+.93,.141,LIME),(44.485,W+1.162,.135,CAP),
        (44.616,W+1.335,.12,LIME),(44.733,W+.365,.153,PATINA),
        (45.649,W+.144,1.68,'stone:#9a9180'),(46.557,W+.308,.183,CAP),
        (46.733,W+.557,.16,PATINA),(46.913,W+.682,.206,CAP),
        (47.188,W+.806,.376,LIME),(47.479,W+1.005,.213,CAP),
        (47.671,W+1.33,.18,LITE),(47.874,W+1.52,.236,CAP),(48.095,W+1.721,.215,PATINA),
        (48.306,W+.559,.22,'stone:#968e7f'),(48.52,T+.906,.213,CAP)]:
        g.box(0,0,z,w,w,h,c)
    g.box(0,0,52.78,T,T,8.362,STONE[2])
    g.box(0,0,57.191,T+.682,T+.682,.48,CAP)
    rng=Random(783)
    for j in range(4):
        with g.at(0,0,0,j*pi/2):
            for i in range(14):
                x=(i-6.5)*.941+rng.uniform(-.17,.18)
                h0=rng.uniform(.21,1.51)
                g.face([(x-.118,-W/2-.081,46.48),(x+.06,-W/2-.081,46.48),
                        (x-.01,-W/2-.081,46.48-h0)],'stone:#a99e8b')
            for x in (-5.88,-2.11,2.11,5.88):flood(g,x,-7.527,44.675,.837)
            for x in (-5.3,-2.22,0,2.22,5.3):flood(g,x,-7.086,48.414,.97)

def tower(g,year):
    g.group('C3 · 华联 · 钟楼条窗与石檐')
    shaft(g)
    for side in range(4):
        with g.at(0,0,0,side*pi/2):
            g.group('C3 · 华联 · 双柱与半圆山花')
            with g.at(0,-T/2):
                pediment(g)
            g.group('C3 · 华联 · 四面罗马字钟盘')
            with g.at(0,-T/2-.189,52.42):dial(g,side)
    g.group('C3 · 华联 · 钟楼脊顶和天线')
    # A short hipped cap connects the four gable crests. Its centre is hidden from below.
    loft(g,[[(s*r,t*r,z) for s,t in ((-1,-1),(1,-1),(1,1),(-1,1))]
            for z,r in [(57.411,5.92),(59.612,.92)]],'metal:#686456')
    for i in range(4):
        with g.at(0,0,0,i*pi/2):
            for s in (-1,1):
                g.face([(0,-6.31,59.86),(s*4.53,-6.31,57.34),(s*3.32,-3.32,58.55),
                        (0,0,59.62)],'metal:#726e66')
            g.beam((0,-6.43,59.83),(0,0,59.64),.081,'metal:#969188',8)
    g.box(0,0,59.709,1.563,1.563,.22,CAP)
    for r,z,h in [(.175,59.98,.328),(.083,60.631,1.0),(.046,63.079,4.024)]:
        g.cyl(0,0,z,r,h,STEEL,10)

"""Replaceable architectural studies. Layout and details are conjectural, in metres."""
from math import pi, sin, cos

WHITE, ROCK, PALE = '#f1ead9', '#afa99c', '#d7cfc0'
POST, WOOD, DARK = '#973b29', '#693829', '#452e28'
TILE, TILE2, EDGE = '#394349', '#465157', '#697274'
GOLD, BLUE, SHADOW = '#e5b565', '#27575a', '#25353c'


def strip(g, p, q, r, color=EDGE, n=6):
    for a,b in zip(p,q):
        if a != b:
            g.beam(a,b,r,color,n)


def join(g, pts, r, color=EDGE):
    strip(g,pts,pts[1:],r,color)


def roof(g, w, d, z, rise, stage):
    """Concave hip with swept corners, ridge ornaments and rounded tile seams."""
    x,y=w/2,d/2
    ridge=x-y*.64
    lift=min(.88,rise*.38)
    top=z+rise
    g.box(0,0,z-.19,w*.76,d*.69,.36,WOOD)
    if not stage:
        g.box(0,0,z+.18,w,d,.5,TILE)
        return
    for side in range(4):
        s=1 if side<2 else -1
        def pt(u,v):
            px=(ridge+(x-ridge)*v)*u if side%2==0 else ridge+(x-ridge)*v
            py=-y*v if side%2==0 else y*u*v
            hz=z+rise*(1-v)**1.75+lift*u**4*v**2+.15*(abs(u)**8 if side%2==0 else 1)*(1-v)
            return (s*px,s*py,hz)
        count=max(6,int((w if side%2==0 else d)/.62))
        prev=None
        for i in range(count+1):
            u=2*i/count-1
            path=[pt(u,v) for v in (0,.27,.55,.8,1)]
            if prev:
                for j in range(4):
                    a,b,c,h=prev[j],prev[j+1],path[j+1],path[j]
                    col=TILE2 if i%3==0 else TILE
                    g.face([a,b,c],col)
                    if h!=a:
                        g.face([a,c,h],col)
                e,f=prev[-1],path[-1]
                lo=lambda p:(p[0],p[1],p[2]-.26)
                g.face([e,lo(e),lo(f),f],DARK)
                g.beam(e,f,.082,EDGE,6)
                g.beam(lo(e),lo(f),.045,WOOD,5)
                # The eave soffit meets the beam, hiding the roof from below.
                low=lambda p:(p[0]*.72,p[1]*.65,z-.22)
                g.face([lo(e),low(e),low(f),lo(f)],WOOD)
            if i==0:
                tip=path[-1]
                join(g,path+[(tip[0]*1.025,tip[1]*1.075,tip[2]+.34)],.115)
            elif stage>=3 and i<count and i%2:
                join(g,path,.042,'#596164')
            prev=path
    g.box(0,0,top+.06,2*ridge,.35,.38,EDGE)
    for s in (-1,1):
        join(g,[(s*ridge*.72,0,top+.18),(s*ridge,0,top+.27),
                (s*(ridge+.28),0,top+.71),(s*ridge,0,top+.6)],.14)
        if stage>=3:
            g.ball(s*ridge,0,top+.38,.14,.16,.22,GOLD)


def post(g,x,y,z,h,r=.19):
    g.cyl(x,y,z+h/2,r,h,POST,10)
    g.cyl(x,y,z+.16,r*1.68,.32,ROCK,10,r*1.4)
    g.cyl(x,y,z+.38,r*1.45,.13,PALE,10)
    for up,col in ((.62,BLUE),(.29,WOOD)):
        g.box(x,y,z+h-up,r*4.1,r*3.5,.21,col)
        g.box(x,y,z+h-up+.125,r*5.5,r*4,.07,GOLD)
    for dx in (-1,1):
        g.beam((x,y,z+h-1.12),(x+dx*.92,y,z+h-.31),.096,WOOD,6)


def panel(g,text,w,y,z):
    g.box(0,y,z,w+.16,.19,1.18,GOLD)
    g.box(0,y-.055,z,w,.18,1.06,'#1c3637')
    g.text(text,0,y-.166,z,w*.88,.8,GOLD)


def lantern(g,x,y,z):
    g.cyl(x,y,z-.19,.035,.4,DARK)
    g.ball(x,y,z-.8,.38,.38,.49,'#d14929',10)
    for t in (.36,1.23):
        g.cyl(x,y,z-t,.21,.09,GOLD)
    g.cyl(x,y,z-1.45,.058,.4,'#e2a03d')


def gateway(g,stage):
    if not stage:
        g.box(0,0,5.5,17,2,2,WOOD)
        for x in (-7,-3,3,7):
            g.box(x,0,2.5,.6,.6,5,ROCK)
        return
    for x in (-7,-3,3,7):
        h=5.5 if abs(x)==7 else 7.7
        g.box(x,0,h/2,.58,.58,h,ROCK)
        g.box(x,0,.45,1.12,1.22,.9,PALE)
        for s in (-1,1):
            g.box(x,s*.83,.44,.57,1.35,.88,ROCK)
            g.beam((x,s*1.29,.8),(x,s*.22,2.01),.28,PALE,5)
        for dz,w in ((.87,.78),(.38,1.04),(.11,1.42)):
            g.box(x,0,h-dz,w,w*.92,.21,PALE)
    for x,h,w in ((0,7.65,6),(-5,5.54,4),(5,5.54,4)):
        with g.at(x,0):
            g.box(0,0,h-1.3,w,.32,1.55,BLUE)
            for z in (h-.54,h-2.06):
                g.box(0,0,z,w+.44,.58,.22,PALE)
                g.box(0,0,z+.08,w+.51,.62,.05,GOLD)
            if x==0:
                panel(g,'中山公园',4.46,-.37,h-1.3)
            else:
                for i in (-1,0,1):
                    g.ball(i,-.17,h-1.29,.24,.11,.24,GOLD)
            roof(g,w+(2.1 if x==0 else 1.15),3.26 if x==0 else 2.65,h,1.31 if x==0 else .95,stage)


def hall(g,w,d,height,stage,gate=False,main=False):
    y=-d/2
    g.box(0,0,.21,w+2.2,d+2,.42,ROCK)
    g.box(0,0,.46,w+2.5,d+2.2,.11,PALE)
    if gate:
        for s in (-1,1):
            g.box(s*(w+5)/4,.56,height/2,(w-5)/2,d-1.12,height,WHITE)
    else:
        g.box(0,.66,height/2,w,d-1.32,height,WHITE)
    roof(g,w+3.4,d+3.25,height+.32,3.62 if main else 2.45,stage)
    if not stage:
        return
    for i in range(3):
        g.box(0,y-1.35-i*.4,.084*(3-i),6.25,.48,.168*(3-i),PALE)
    g.box(0,y,height-.27,w+.7,.51,.62,BLUE)
    g.box(0,y,height-.61,w+.7,.54,.082,GOLD)
    bays=5 if main else 3
    interval=w/bays
    for i in range(bays+1):
        x=-w*.5+interval*i
        post(g,x,y,.51,height-.5,.245)
        if gate:
            post(g,x,-y,.51,height-.5,.245)
        if i==bays or (gate and i==bays//2):
            continue
        xx=x+interval/2
        door=main and i==bays//2
        b=.52 if door else 1.32
        cap=height-1.3
        g.box(xx,y+1.07,(b+cap)/2,interval-.36,.17,cap-b,WOOD)
        for n in range(4):
            dx=xx+(n-1.5)*(interval-.52)/4
            l=b+.86 if door else b+.16
            g.box(dx,y+.936,(l+cap)/2,(interval-.52)/4-.12,.105,cap-l-.22,SHADOW)
            if stage>=3:
                for sign in (-1,1):
                    g.box(dx+.146*sign,y+.866,(l+cap)/2,.047,.062,cap-l-.14,WOOD)
                for f in (.2,.52,.8):
                    g.box(dx,y+.864,l+(cap-l)*f,(interval-.5)/4,.077,.056,WOOD)
    if main or gate:
        panel(g,'江苏学政署' if main else '仪门',5.08 if main else 2.96,y-.31,height-.92)
        if stage>=2:
            for s in (-1,1):
                lantern(g,s*interval*.88,y-.24,height-.54)
    if stage>=2:
        for sign in (-1,1):
            g.box(sign*(w/2+.09),.59,.9,.18,d-1.11,.76,'#646765')
            for i in (-1,0,1):
                g.box(sign*(w/2+.065),.61+i*d*.224,2.8,.17,d*.155,1.55,WOOD)
                g.box(sign*(w/2+.112),.61+i*d*.224,2.8,.12,d*.13,1.31,SHADOW)


def lion(g,s):
    # Stylized seated guardian on a three-tier pedestal.
    for z,w,h in ((.14,1.56,.28),(.57,1.26,.58),(.98,1.52,.24)):
        g.box(0,0,z,w,w,h,ROCK if w>1.4 else PALE)
    g.ball(0,.16,1.76,.57,.66,.74,ROCK)
    for u in (-1,1):
        g.ball(u*.39,.24,1.37,.34,.46,.32,PALE)
        g.beam((.26*u,-.24,1.93),(.34*u,-.53,1.27),.164,PALE)
        g.ball(.34*u,-.52,1.24,.24,.27,.15,PALE)
    g.ball(0,-.23,2.38,.56,.54,.54,PALE,10)
    for i in range(10):
        a=2*pi*i/10
        g.ball(.52*cos(a),-.28,2.42+.51*sin(a),.154,.18,.152,ROCK)
    g.ball(0,-.735,2.27,.32,.18,.182,ROCK)
    for dx in (-.21,.21):
        g.ball(dx,-.713,2.49,.068,.051,.072,'#776f62')
    g.ball(s*.36,-.81,1.34,.21,.21,.21,ROCK)


def build(g,stage):
    """Axis extends north from the south threshold. Keep the north end open."""
    g.box(0,55,.036,12,110,.07,PALE)
    g.box(0,51,.054,43,41,.064,'#c7c2b5')
    with g.at(0,3):
        gateway(g,stage)
    with g.at(0,30):
        hall(g,15,7,5.3,stage,gate=True)
    with g.at(0,74):
        hall(g,25,12,6.36,stage,main=True)
    for s in (-1,1):
        with g.at(19*s,52,0,-s*pi/2):
            hall(g,20,6,4.4,stage)
        for y in (30,74):
            x0=7.5 if y==30 else 12.5
            width=24-x0
            x=s*(24+x0)/2
            g.box(x,y,1.53,width,.53,3.06,WHITE)
            g.box(x,y,3.17,width,.87,.26,TILE)
            g.box(x,y,.27,width,.58,.54,'#6a6b68')
            if stage>=2:
                for j in range(3):
                    g.box(s*(x0+width*(j+.5)/3),y,1.84,1.4,.61,1.28,ROCK)
                    for u in (-.42,-.21,0,.21,.42):
                        g.box(s*(x0+width*(j+.5)/3)+u,y,1.84,.084,.64,1,SHADOW)
        g.box(s*24,52,1.52,.53,44,3.04,WHITE)
        g.box(s*24,52,3.15,.84,44,.27,TILE)
        if stage>=2:
            with g.at(s*4.8,22.8):
                lion(g,s)
            for y in (12,18,39,64):
                x=s*(6.85 if y<24 else 10)
                g.cyl(x,y,.39,.85,.78,ROCK,10,1.17)
                for n in range(5):
                    g.ball(x+.61*cos(n*1.26),y+.61*sin(n*1.26),1.09,.63,.66,.67,'#577144')
                g.ball(x,y,1.55,.74,.79,.71,'#759152')
        if stage>=3:
            for x in (3.6,5.74):
                g.box(s*x,12,.08,.13,23.4,.025,ROCK)
                g.box(s*x,49,.096,.13,30,.018,ROCK)
            for y in range(36,68,3):
                g.box(s*8.75,y,.094,9,.036,.014,'#a09787')
    if stage>=3:
        for y in range(2,23,2):
            g.box(0,y,.08,11.5,.035,.016,ROCK)


def pavilion(g,stage):
    """Hexagonal open garden pavilion with a swept roof and finial."""
    g.cyl(0,0,.26,4,.52,ROCK,6)
    g.cyl(0,0,.55,4.13,.12,PALE,6)
    if not stage:
        g.cyl(0,0,2.32,3,3.6,POST,6)
        g.cyl(0,0,5.5,5,3,TILE,6,0.13)
        return
    for i in range(6):
        a=i*pi/3
        with g.at(0,0,0,a):
            post(g,3.21,0,.6,3.92)
            g.beam((3.21,0,4.23),(1.605,2.78,4.23),.23,WOOD)
            if i not in (1,4):
                for z,r in ((1.01,.13),(1.61,.093)):
                    g.beam((3.21,0,z),(1.605,2.78,z),r,POST)
                for j in range(1,7):
                    g.cyl(3.21-1.605*j/7,2.78*j/7,1.32,.047,.64,WOOD,6)
            def pt(u,v):
                return ((5-2.5*u)*v,4.33*u*v,4.41+2.93*(1-v)**2+.91*v**3*(1-2*u)**4)
            for j in range(8):
                p=[pt(j/8,v) for v in (0,.28,.57,.8,1)]
                q=[pt((j+1)/8,v) for v in (0,.28,.57,.8,1)]
                for k in range(4):
                    g.face([p[k],p[k+1],q[k+1]],TILE)
                    if k:
                        g.face([p[k],q[k+1],q[k]],TILE2)
                if j==0:
                    join(g,p+[(5.16,0,5.64)],.12)
                elif stage>=3:
                    join(g,p,.04)
                g.beam(p[-1],q[-1],.085,EDGE)
                g.beam((0,0,5.4),p[-1],.07,WOOD)
            if stage>=2 and i%2==0:
                lantern(g,3.78,0,4.34)
    g.cyl(0,0,7.34,.31,.65,EDGE,8,.19)
    g.ball(0,0,7.81,.23,.23,.34,GOLD)

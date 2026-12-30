"""Street canopies, garden trees and bushes. Seeded studies, not a tree census."""
from math import cos, sin, tau, hypot
from random import Random

# Ordered from shadow to new growth. Golds are an occasional accent.
LEAVES = (
    ('#344c35','#485e36','#627c42','#809550','#9eab5a'),
    ('#354d36','#4a663f','#637f49','#7e9956','#93a766'),
    ('#3b5135','#536a35','#758b40','#90a74f','#adb765'),
    ('#374a34','#545f31','#788342','#9c9f45','#bdb762'),
    ('#304b3b','#426744','#578253','#73985c','#8aa96f'),
)
GOLD = ('#69462e','#935d2d','#b98535','#d9a442','#efc66b')
PINE = ('#213e36','#2f5242','#42694e','#567b54','#759266')
BARK = ('#6d5941','#584736','#77634c','#544537')


def foliage(g, rnd, x, y, z, rx, ry, rz, palette, value, n=8, limit=None):
    """Irregular rings. A leafy lobe has an undercut base and a broad shoulder."""
    phase=rnd.random()*tau
    low=(x+rx*.08,y,z-rz*.84)
    top=(x+rx*rnd.uniform(-.23,.23),y+ry*rnd.uniform(-.19,.19),z+rz)
    rings=[]
    for k,(radius,alt) in enumerate(((.73,-.52),(1.04,-.06),(.83,.61))):
        row=[]
        for j in range(n):
            t=phase+tau*(j+rnd.uniform(-.16,.16)+.32*(k%2))/n
            r=radius*rnd.uniform(.80,1.18)
            u=x+r*rx*cos(t)
            v=y+r*ry*sin(t)
            if limit is not None and hypot(u,v)>limit:
                f=limit*rnd.uniform(.953,.999)/hypot(u,v)
                u*=f
                v*=f
            row.append((u,v,z+rz*(alt+rnd.uniform(-.18,.18))))
        rings.append(row)
    def leaf(tri,t):
        tone=t+value+rnd.choice((0,0,0,0,1,-1))
        g.face(tri,palette[max(0,min(4,tone))])
    for i in range(n):
        leaf([low,rings[0][i],rings[0][i-1]],0)
        for k in (0,1):
            a,b=rings[k],rings[k+1]
            leaf([a[i-1],a[i],b[i]],k+1)
            leaf([a[i-1],b[i],b[i-1]],k+1)
        leaf([rings[2][i-1],rings[2][i],top],3)


def tree(g,idx,h=9,kind='street'):
    """A tapered forked tree. Street crown stays within 0.37 h of the stem."""
    rnd=Random(f'{idx}.{kind}')
    pine=kind=='pine'
    park=kind=='park'
    phase=tau*rnd.random()
    pal=PINE if pine else (GOLD if rnd.random()<(.09 if park else .035) else rnd.choice(LEAVES))
    bark=rnd.choice(BARK)
    fork=h*rnd.uniform(.225,.31) if park else h*rnd.uniform(.27,.36)
    thick=h*rnd.uniform(.017,.025)
    lean=h*(.078 if pine else .023)
    x,y=lean*cos(phase),lean*sin(phase)
    g.cyl(0,0,fork/2,thick*1.28,fork,bark,7,thick*.84)
    g.cyl(0,0,.032*h,thick*1.69,.064*h,bark,7,thick*1.17)
    mid=(x,y,h*.595)
    g.beam((0,0,fork-thick*.32),mid,thick*.76,bark,6)
    g.beam(mid,(0,0,h*.884),thick*.47,bark,5)
    bound=None if (park or pine) else .369*h
    # Lateral limbs grow in a spiral. Pine sprays flatten towards the tips.
    for i in range(6):
        t=phase+i*2.4+rnd.uniform(-.26,.26)
        level=i/5
        if pine:
            z=h*(.415+.397*level+rnd.uniform(-.038,.038))
            span=h*(.194-.103*level)
            reach=h*(.182-.07*level)
            depth=h*rnd.uniform(.099,.14)
            joint=min(.95,level*1.2)
        else:
            z=h*(rnd.uniform(.524,.61)+.16*level)
            span=h*rnd.uniform(.19,.251)*(.94 if not park else 1.18)
            reach=h*rnd.uniform(.125,.21)*(1.2 if park else 1)
            depth=h*rnd.uniform(.157,.214)
            joint=level*.36
        tip=(reach*cos(t),reach*sin(t),z)
        base=(x*joint,y*joint,fork+(.595*h-fork)*joint)
        kink=t+rnd.uniform(-.3,.3)
        elbow=(reach*.76*cos(kink),reach*.76*sin(kink),base[2]+(z-base[2])*.51)
        g.beam(base,elbow,thick*.51,bark,4)
        g.beam(elbow,tip,thick*.32,bark,4)
        foliage(g,rnd,*tip,span,span*rnd.uniform(.78,1.11),depth,pal,
                rnd.choice((-1,0,0)) if i<3 else 0,n=6,limit=bound)
    top=.16*h if pine else .22*h
    foliage(g,rnd,0,0,h-top,.94*top,1.12*top,top,pal,0,n=8,limit=bound)


def bush(g,idx,r=1.2):
    """Low clipped greenery, total height r."""
    rnd=Random(f'{idx}.bush')
    pal=rnd.choice(LEAVES)
    phase=tau*rnd.random()
    for i in range(3):
        t=phase+tau*i/3
        h=r*(1 if not i else rnd.uniform(.66,.94))
        foliage(g,rnd,.38*r*cos(t),.38*r*sin(t),h*.42,
                r*.59,r*.59,h*.58,pal,0 if not i else -1,n=7)

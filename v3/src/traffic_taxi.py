"""Distinctive fittings read on the December 2017 Hongqiao taxi."""
from traffic_forms import *
from mesh import glyph

CREAM='plastic:#e7bf7c'
AD='plastic:#34749d'
INK='paint:#63372b'
TEXT='paint:#f1d496'
IVORY='paint:#ede4cf'
CARD='paper:#597394'
MAROON='paint:#863737'

def lettering(g,words,pos,wide,high,haxis,vaxis,tone):
    # Keep glyphs on the inclined rooftop sign instead of floating above it.
    step=wide/len(words)
    for j,ch in enumerate(words):
        for tri in glyph(ch):
            pts=[pos+((u/1000+j)*step-wide/2)*haxis+high*(v/1000-.38)*vaxis for u,v in tri]
            g.face(pts,tone)

def roofbox(g,c):
    near=c.level>=2
    center=np.array([-.327,0.,1.391])
    tilt=-.029
    def plane(height,w,d,r):
        xy=loop2((w,d),r,5)
        return center+np.column_stack([xy,height+xy[:,0]*tilt])
    plinth=[plane(*row) for row in [(-.025,.871,.489,.047),(-.015,.979,.609,.04),
                                     (.004,1.001,.64,.039),(.022,.994,.638,.047)]]
    sheet(g,plinth,DARK,True)
    rows=[plane(*row) for row in [(.018,.987,.63,.047),(.029,.985,.63,.043),
                                   (.285,.804,.47,.041),(.297,.799,.465,.043),(.304,.782,.449,.05)]]
    p=sheet(g,rows,CREAM,True)
    g.face(p[-1].tolist(),CREAM)
    if near:
        line(g,rows[1],.0034,SILVER,6,loop=True)
        line(g,rows[-1],.0036,CREAM,6,loop=True)
    for s in (-1,1):
        x=unit([-s,0.,-s*tilt])
        v=np.array([0.,-s*.3125,1.])
        n=s*Y
        o=center+np.array([.002,s*.276,.166])
        g.face([o+i*.312*x+j*.118*v for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]],AD)
        if near:
            lettering(g,'文明江阴我有责',o+.0025*n,.535,.068,x,unit(v),TEXT)
            for i in (-1,1):
                for j in (-1,1):
                    bead(g,o+n*.002+x*i*.302+v*j*.109,.0048,AL,8)
                a=rows[1][0]+Z*.001
                g.beam(o+n*.001+x*.32*i-v*.116,o+n*.001+x*.32*i+v*.116,.0058,CREAM)
        if not near:continue
        # The end faces are foreshortened in E17. A narrow illuminated insert
        # is visible on a second cab. No extra advertising claim is supplied.
        o=center+np.array([s*.451,0.,.157+tilt*s*.451])
        v=np.array([-s*.351,0,1.])
        g.face([o+i*.183*Y+j*.081*v for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]],
               'plastic:#719064' if s<0 else CREAM)

def oval_badge(g,c,s,x,z,w,h,rings):
    # A shallow badge follows the painted metal on the door.
    t=np.arange(54)*tau/54
    loops=[]
    for k,f,color in rings:
        ring=c.side(s,x+np.cos(t)*w*.5*f,z+np.sin(t)*h*.5*f,k)
        if loops:sheet(g,[loops[-1],ring],color,True)
        loops.append(ring)
    g.face(loops[-1].tolist(),rings[-1][2])

def livery(g,c):
    roofbox(g,c)
    for s in (-1,1):
        oval_badge(g,c,s,-.548,.668,.482,.214,[(.009,1.,MAROON),
                    (.011,.961,IVORY),(.012,.943,MAROON),(.013,.891,MAROON)])
        if c.level<2:continue
        q=c.side(s,-.548,.668,.023)
        u=-s*X
        # Numerals and the small hotline caption in an oval, both legible on E17.
        lettering(g,'962022',q+.023*Z,.343,.115,u,Z,IVORY)
        lettering(g,'叫车热线',q-.061*Z,.174,.031,u,Z,IVORY)
        line(g,[q-u*.193+.003*Z,q-u*.199+.019*Z,q-u*.194+.032*Z],.0067,IVORY,6)
        x=.365
        q=c.side(s,x,.618,.014)
        lettering(g,'个体出租',q,.284,.052,u,Z,INK)
        lettering(g,'TAXI',q-.047*Z,.103,.033,u,Z,INK)
        for j in range(3):
            # Swept strokes of the dark cab emblem. The fine print is lost.
            a=np.linspace(0,1,17)
            points=q+(a[:,None]*.076+.071)*Z+((.03*np.sin(1.8*a+1.93)
                    +.041*(j-1)-.019*a)[:,None]*u)
            line(g,points,.0066*np.sin(np.linspace(.22,2.91,len(a))),INK,6)
        oval_badge(g,c,s,.728,.767,.138,.078,[(.004,1.,CARD),(.006,.91,IVORY),(.007,.855,CARD)])
        q=c.side(s,.728,.767,.012)
        for j in range(3):
            line(g,[q-u*.023+j*.011*Z,q+u*.031+j*.011*Z],.0024,IVORY,5)
        bead(g,q-.014*Z,(.014,.003,.008),IVORY,9)
    if c.level>=2:
        # A short aerial ahead of the roof box and a passenger-side dash card.
        g.beam((.347,-.186,1.322),(.282,-.182,1.404),.0027,DARK,6)
        g.box(.573,-.409,.837,.092,.144,.004,CARD)

"""Zhongshan Park. Site coordinates are local ENU metres, paths and planting inferred.
See v2/research/garden.md for hierarchy of evidence and attribution.
"""
from pathlib import Path
from math import pi,tau,sin,cos,atan2,hypot,dist
import json
from random import Random
import os

OLD = os.environ.get("JIANGYIN_YEAR", "2025") == "2017"
from shapely import Point, Polygon, LineString, box, union_all, prepare
from shapely.affinity import rotate, translate
import trees
import heritage as h

BASE=Path(__file__).resolve().parents[2]/'references/江阴老城中心/map'
STONE='#b3ad9f'; PAVE='#cdc7bb'; INK='#3c4844'; WOOD='#784532'
A=-.148
def axis(u,v):
    return 57.2+u*cos(A)-v*sin(A), -2.1+u*sin(A)+v*cos(A)

def site():
    f=next(f for f in json.loads((BASE/'fieldwork/districts.geojson').read_text())['features']
           if f['properties'].get('name')=='中山公园')
    return Polygon([((x-120.266511)*94585,(y-31.9082347)*110885) for x,y in f['geometry']['coordinates'][0]])

def arr(x,y,w,d,a=0):
    return translate(rotate(box(-w/2,-d/2,w/2,d/2),a,use_radians=True),x,y)

def smooth(pts,n=2,loop=False):
    for _ in range(n):
        p=[] if loop else [pts[0]]
        for (x,y),(u,v) in zip(pts,pts[1:]+pts[:int(loop)]):
            p.extend([(x*.78+u*.22,y*.78+v*.22),(x*.22+u*.78,y*.22+v*.78)])
        pts=p if loop else p+[pts[-1]]
    return pts

def curved(points):return Polygon(smooth(points,2,True))
def path(w,*points):return LineString(smooth(list(points))).buffer(w/2,quad_segs=4)
def lane(w,*p):return LineString(p).buffer(w/2,quad_segs=3)

# Water bodies are schematic, separately fitted to the park and street boundaries.
def waters():
    lake=curved([(25,88),(33,80),(45,109),(48,139),(44,153),(61,161),(77,156),
                 (95,160),(111,156),(115,165),(76,168),(53,179),(49,189),(26,189),(32,166),(20,159),(17,129),(26,127)])
    lake=lake.difference(Point(34,174).buffer(4.4))
    lotus=curved([(27,185),(48,184),(57,204),(67,214),(70,232),(59,240),(39,255),(24,255),(16,240),(30,228),(35,214)])
    river=path(9,(36,244),(17,249),(12,277),(19,302),(83,313),(126,319),(164,307),(213,273),(220,267))
    eastern=curved([(124,158),(132,154),(145,168),(162,163),(171,143),(179,120),(154,109),
                    (137,114),(136,137),(150,145),(143,156),(126,152),(111,165),(114,168)])
    pool=curved([(128,176),(138,168),(154,170),(159,183),(144,187),(132,186)])
    return [lake,lotus,river,eastern,pool]

def terrain(g):
    """Terraced historic hill. Rings share matching vertices for the walking slopes."""
    hills=[(70,279,45,22,13),(109,284,29,22,7.2),(153,274,34,19,8.1),(147,46,27,16,3)]
    for x,y,rx,ry,height in hills:
        loops=[]
        for i,(r,z) in enumerate([(1,0),(.85,.18),(.71,.38),(.59,.60),(.36,.86),(.235,1)]):
            ring=[]
            for j in range(36):
                t=j*tau/36
                bulge=1+.035*sin(4*t+.4*i)+.052*cos(5*t)
                ring.append((x+rx*r*cos(t)*bulge,y+ry*r*sin(t)*bulge,.046+height*z))
            if loops:
                b=loops[-1]
                for k in range(len(b)):
                    g.face([b[k-1],b[k],ring[k],ring[k-1]],['#758e54','#788e55','#869557'][k%3])
            loops.append(ring)
        g.face(loops[-1],'#a7a56c')
    return hills

def bridge(g,a,b,width,stage,leaf=False,rise=.35):
    L=dist(a,b)
    with g.at(*a,.09,atan2(b[1]-a[1],b[0]-a[0])):
        n=round(L/.21) if stage>=3 else 18
        def z(t):return .08+rise*sin(pi*t)
        def side(t):return width/2*(1+1.35*sin(t*pi)**1.1 if leaf else 1)
        for i in range(n):
            t=(i+.5)/n
            g.box(t*L,0,z(t)-.083,L/n+.007,side(t)*2,.16,('#916449' if i%4 else '#b18a66') if leaf else STONE)
        for s in [-1,1]:
            prev=None
            for i in range(int(L/1.3)+1):
                t=i/int(L/1.3)
                x,y=t*L,s*side(t)
                g.box(x,y,z(t)+.36,.115,.115,1.05,INK)
                if prev:
                    for h0 in [.42,.86]:
                        g.beam((*prev[:2],prev[2]+h0),(x,y,z(t)+h0),.056,INK,5)
                if not i%4:g.box(x,y,z(t)*.5-.04,.26,.25,z(t)+.18,STONE)
                prev=x,y,z(t)

def lamp(g,x,y,z=.09):
    g.cyl(x,y,z+1.55,.054,3.1,INK,7)
    g.cyl(x,y,z+.28,.11,.56,INK,7,.075)
    g.cyl(x,y,z+3.11,.24,.22,'#f2e7c8',10,.36)
    g.cyl(x,y,z+3.28,.47,.12,INK,10,.19)

def fence(g,a,b,z):
    with g.at(*a,z,atan2(b[1]-a[1],b[0]-a[0])):
        length=dist(a,b)
        for z in [.11,.56]:
            g.box(length/2,0,z,length,.04,.04,'#425441')
        count=round(length/.21)
        for i in range(count+1):
            r=.08 if i%8==0 else .024
            g.box(length*i/count,0,.31,r,r,.66,'#3a543e')

def stairs(g,x,y,a,z,w,height,depth,n):
    with g.at(x,y,z,a):
        for i in range(n):
            h1=(i+1)*height/n
            g.box(0,(i+.5)*depth/n,h1*.5,w,depth/n+.005,h1,STONE if i%2 else PAVE)

def entrance(g,stage,m):
    # P09 catches the contrast of the raised landing and three granite treads.
    with g.at(*axis(0,0),.08,A):
        m.tiankai(g,stage)
        g.box(0,19,.225,21,34,.45,'#baa998')
        g.box(0,18,.445,10,32,.03,'#bcb8b0')
        for s in (-1,1):
            g.box(13.5*s,31.7,.225,6,9,.45,STONE)
            for i in range(3):
                g.box(s*(10.7+i*.37),14,.075*(3-i),.37,23,.15*(3-i),PAVE)
        stairs(g,0,37.4,pi,0,19,.45,1.4,3)
        with g.at(0,32,.45):m.yimen(g,stage)
        for s in (-1,1):
            with g.at(22*s,2):m.bell(g,stage,drum=s<0)
        if stage<2:return
        for s in (-1,1):
            for y in (7,16,25):
                lamp(g,s*8.3,y,.45)
                g.cyl(s*4.3,y,.463,.15,.014,'#827a6f')
                g.cyl(s*4.3,y,.472,.095,.01,'#fff1cd')
            for j in range(3):
                g.cyl(s*(2.1+j*1.55),23,.77,.19,.62,STONE,10,.16)
            for j in range(4):
                # A03 and N01. Finely scored piers among warm flower beds.
                x=s*(12+j*2.1); y=5.3+.32*j; ht=3.7+(j%3)*.65
                g.box(x,y,ht*.5,.74,.74,ht,'#afa28a')
                g.box(x,y-.375,ht*.57,.48,.03,1.48,'#61503e')
                for k in range(4):g.box(x,y,ht-.24-k*.12,.78,.78,.046,'#71624d')
            g.box(s*15.25,5.7,.23,9.1,3.6,.45,'#6d8651')
            for j in range(18):
                for k in range(6):
                    g.ball(s*(11.2+.48*j),4.42+k*.52,.57,.29,.29,.19,
                           '#eaaa3e' if k in [0,5] or (j+k)%6==0 else '#b93330',5)
            # Brick fields outside the light stone walk.
            g.box(7.8*s,14,.46,5.2,23.7,.026,'#a65f4f')
            if stage>=3:

                for k in range(96):
                    for j in range(10):
                        g.box(s*(5.44+.5*j),2.31+.244*k,.477,.461,.212,.012,
                              ['#ac6a50','#ad705a','#a5604c'][(j+k)%3])
        if stage>=3:
            for j in range(48):
                u=(j%12-5.5)*1.12
                y=-5.52+(j//12)*1.45
                g.box(u,y,.002,1.092,1.422,.014,['#b9b4ac','#b1afa7','#aaa7a1'][(j*7)%3])
            # Stone apron and cross strip visible at the bottom of P02.
            for k in range(5):
                for j in range(19):
                    g.box((j-9)*1.065,14.29+k*.91,.495,1.05,.896,.022,
                          ['#797670','#87857f','#827c77','#756f6b'][(j*7+k*j)%4])
            for x in (-10.1,-8.79):
                g.cyl(x,27.86,.91,.298,.86,'#d7d6d3',14,.407)
                g.cyl(x,27.86,1.33,.426,.106,'#dcdad0',14)
                with g.at(x,27.86,1.39):trees.bush(g,404+int(x),.864)
            for k in range(37):g.box(0,2+k*.68,.469,9.94,.015,.01,'#8f897f')
            for k in range(-4,5):g.box(k,14.5,.47,.012,25,.008,'#8f897f')
            # F04, F06, F08: flush footprint readings, no standing replica.
            for y,w,d,z in ((11,8.2,2.4,.48),(46,6,2.85,.088)):
                for sign in [-1,1]:
                    g.box(0,y+sign*d/2,z,w,.11,.008,'#8a7c69')
                    g.box(sign*w/2,y,z,.11,d,.008,'#8a7c69')
            for s in (-1,1):
                for j in range(5):
                    g.box(14.1*s,41+3.1*j,.09,3.1,2.75,.025,'#a39c8c')
                for k in range(5):
                    g.box(2.18*s,39+k*3.1,.086,1.38,2.78,.012,'#aea899')
        for s in (-1,1):
            fence(g,(s*3.55,38),(s*3.55,55),0)
            for k in (39,46,53):
                lamp(g,s*3.91,k,0)

def courtyard(g,stage,m):
    with g.at(*axis(0,66.5),.08,A):
        g.box(0,0,.35,20,15.6,.7,STONE)
        if stage>=2:
            for i in range(15):
                for j in range(10):
                    g.box((j-4.5)*1.93,i-7,.704,1.886,.968,.011,'#bfb8a8' if (i+j)%4 else '#beb5a1')
        stairs(g,0,-10.1,0,0,8,.7,2.3,5)
        stairs(g,0,10.1,pi,0,8,.7,2.3,5)
        with g.at(0,0,.7):m.datang(g,stage)
    with g.at(*axis(0,96),.08,A):
        m.stele(g,stage)
        if stage>=2:
            for s in (-1,1):
                for k in range(5):g.box(s*(4+k*2.65),0,.017,2,3,.035,'#7b7870')
                for j in range(4):
                    with g.at(s*7,10+j*13,0,-s*1.57):
                        m.scholar(g,stage,j+(4 if s>0 else 0))
    with g.at(126,-20,.08,-.29):m.fangbang(g,stage)
    with g.at(111,165,.08,-.14):
        g.box(0,0,-.02,13,1.96,.078,STONE)
        with g.at(0,0,.02):m.oldgate(g,stage)
    with g.at(96.7,246,.08,A):
        for i in range(4):g.cyl(0,0,.08+i*.16,10.3-i*.58,.16,PAVE,48)
        with g.at(0,0,.64):m.tower(g,stage)

def wisteria(g,stage,m):
    # Open south arc and two split side entries, rectangular rafters, raised deck.
    with g.at(113,190,.08,-.06):
        g.cyl(0,0,.97,5.3,1.94,'#8c8675',16,4.9)
        stairs(g,0,-9,0,0,4.6,1.91,4.5,12)
        with g.at(0,0,1.94):m.zhongbang(g,stage)
        if stage<1:return
        rnd=Random(124)
        for i in range(24):
            a=tau*i/24
            with g.at(12*cos(a),12*sin(a),0,a):
                if i in (5,6,7):continue
                # W01 records replacement of the flagstones by raised timber before April 2020.
                if OLD:
                    g.box(0,0,.021,4.52,3.28,.049,'#988b7b')
                    for j in range(5):
                        for k in range(7):
                            g.box((k-3)*.644,(j-2)*.652,.05,.623,.632,.024,
                                  ['#b2a79a','#c0b6a9','#b1a398'][(k+2*j)%3])
                else:
                    g.box(0,0,.14,4.52,3.28,.28,'#8e654f')
                    for j in range(-7,8):
                        g.box(0,j*.217,.281,4.52,.20,.024,'#a27859')
                if i not in (0,12,18):
                    for s in (-1,1):
                        g.box(1.88*s,0,1.826 if OLD else 1.87,.28,.28,3.582 if OLD else 3.48,'#77665a')
                        g.box(1.88*s,0,3.65,.21,3.88,.28,'#6a5142')
                        if not OLD:
                            g.box(s*2.18,0,.97,.09,3.28,.13,WOOD)
                            for j in range(-5,6):
                                g.box(s*2.18,j*.30,.59,.06,.06,.85,WOOD)
                g.box(0,0,3.48,4.72,.25,.32,'#7c6756')
                for j in range(-4,5):g.box(0,j*.37,3.86,4.76,.12,.19,'#695042')
                if stage>=2:
                    for k in range(7):
                        x,y=rnd.uniform(-2,2),rnd.uniform(-1.6,1.6)
                        g.ball(x,y,4.1,1.27,.94,.48,rnd.choice(['#4f743e','#678746','#84994f']),6)
                    if i%3==0:
                        g.box(0,0,3.05,.32,.32,.54,'#b53e2d')
                        g.box(0,0,2.78,.31,.31,.06,'#ddaf67')
                    if i in (1,4,9,14,16,21):
                        p=(1.5,0,.035 if OLD else .28)
                        for j in range(12):
                            q=(1.32*cos(j*.37),sin(j*.44),.59+.33*j)
                            g.beam(p,q,.24-.009*j,'#4c3c32',6);p=q
        for k in range(6):
            g.ball(-2.47+.45*sin(k*4),-9.17,.69+.42*k,.83,.75,.91,'#888477',6)

def historic_hall(g,x,y,a,w,d,name,stage,double=False):
    with g.at(x,y,.09,a):
        if double:
            g.box(0,0,2.08,w,d,4,'#603a2a')
            g.box(0,-.82,4.1,w+2,d+3,.34,'#78624d')
            if stage:
                for i in range(12):
                    u=w*(i/11-.5)
                    g.cyl(u,-d/2-1.8,2.05,.19,4.1,WOOD)
                    g.box(u,-d/2-.09,2.1,1.8,.19,3.48,'#82513b')
                    for j in range(7):g.box(u-.81+j*.27,-d/2-.23,2.49,.036,.04,2.55,'#452d22')
                    g.box(u,-d/2-2.17,4.91,.11,.11,1.5,WOOD)
                g.box(0,-d/2-2.17,5.47,w,.18,.16,WOOD)
        with g.at(0,0,4.17 if double else 0):
            h.hall(g,w,d,4.6,stage,main=double)
            if stage>=2:h.panel(g,name,4.73,-d/2-.49,3.55)

def waterside(g,stage,m):
    # West lake and lotus crossing, east courtyard and riverside book hall.
    historic_hall(g,57,252,-.364,11,7,'荷花厅',stage)
    historic_hall(g,60,200,-.062,12,6,'桐梓堂',stage)
    historic_hall(g,146,189.5,-.1,15,6,'心经碑殿',stage)
    historic_hall(g,192,144,-1.414,35,17,'二侯祠书场',stage,True)
    with g.at(143,165,.13,-.14):m.mohua(g,stage)
    # Permeable timber galleries, distinct from the inscribed Mo Hua Xie.
    for x,y,a,width in ((177,143,-1.414,25),(38,157,0,22)):
        with g.at(x,y,.06,a):
            g.box(0,0,.55,width,3.8,.32,'#bdb6a5')
            for k in range(8):
                u=(k/7-.5)*(width-.35)
                for side in [-1,1]:
                    g.cyl(u,side*1.52,.28,.21,.61,'#c2bda9',8)
                    g.cyl(u,side*1.52,2.09,.124,3.1,'#543b2d',8)
                if k<7:
                    g.box(u+width/14,-1.53,1.09,width/7,.42,.12,WOOD)
                    g.box(u+width/14,-1.6,1.68,width/7,.078,.076,WOOD)
            h.roof(g,width+1.58,5.54,3.85,1.35,stage)
    with g.at(143,165,.08,-.14):g.box(0,0,.08,19,5,.16,STONE)
    for x,y in ((18,161),(63,218),(149,127)):
        with g.at(x,y,.09):h.pavilion(g,stage)
    for a,b,w,leaf,rise in [
        ((23,187),(53,187),3.6,True,.34),((23,90),(46,96),4.2,False,.12),
        ((80,152),(82.7,170),6,False,.08),((110,156),(111,165),3.9,False,.1),
        ((171,127),(163,124),2,False,.08),((163,124),(157,128),2,False,.08),
        ((157,128),(152,127),2,False,.08),((25,238),(23,259),2.4,False,1.18)]:
        bridge(g,a,b,w,stage,leaf,rise)
    for x,y in ((149,127),(18,161),(63,218)):
        g.cyl(x,y,.07,5.2,.1,STONE)
    if stage>=2:
        for i in range(12):
            x=22+1.77*i
            for j in range(3):
                g.box(x,147+j,.35+.19*j,1.75,1.58,.59+.36*j,'#9d9b8b')
                g.box(x,146.22+j,.34+.19*j,1.74,.09,.58+.36*j,'#9fbdc1')
        for x,y in ((25,133),(36,128),(42,140)):
            for k in range(4):
                g.box(x+k%2*1.54,y+k//2*1.6,.5+k*.12,1.5,1.57,.97+k*.25,'#b7b3a1',.09*k)
        for k in range(7):
            g.cyl(24.8+2.4*k,245+sin(k)*.7,.18,.92,.36,STONE,7)

def paving():
    # Irregular entry terraces and cross-axis paths fitted to the actual block.
    p=[Polygon([(11,4),(141,-39),(148,-3),(136,7),(123,3),(95,11),(87,23),(31,31),(13,21)]),
       arr(*axis(0,26),35,21,A),arr(*axis(0,67),36,17,A),arr(*axis(0,96),59,8,A),
       arr(16,190,23,53),arr(72,187,42,16,-.12),arr(113,190,31,31),
       curved([(75,188),(113,205),(124,221),(140,240),(105,258),(77,250),(61,215)]),
       arr(96.7,246,24,23,A),arr(180,145,15,47,.155),arr(196,147,29,54,.155),
       arr(144,178,42,28,-.08),arr(203,71,27,51,-.2),arr(144,45,27,16,-.06),
       lane(6.3,axis(0,20),axis(0,252)),lane(4.5,(3,89),(23,91),(46,96),axis(0,96),(116,87)),
       lane(4.5,(6,158),(41,157),(109,146)),lane(4.2,(12,187),(84,187)),
       path(5,(5,19),(38,19),(40,79),(53,122),(51,158),(52,190)),
       path(4,(83,6),(89,45),(88,81),(101,104),(112,139),(110,165),(113,191)),
       path(5,(104,0),(98,26),(91,53),(113,84),(128,94),(168,104),(205,111),(222,92)),
       path(4,(94,50),(132,87),(167,88),(204,73),(187,24),(175,5),(112,4)),
       path(4,(111,140),(129,144),(128,115),(108,92)),
       path(4,(124,137),(126,159),(159,161),(169,172),(182,169)),
       path(3,(199,95),(186,166),(149,195),(107,204),(93,223)),
       path(4,(139,109),(152,104),(180,111),(187,127)),
       path(3,(10,209),(21,212),(12,238),(38,262),(62,259),(84,247)),
       path(3,(19,219),(20,237),(15,243)),
       path(3,(90,245),(117,259),(148,252),(182,248),(227,263),(237,261)),
       path(3,(26,260),(18,281),(29,296),(87,305),(138,308),(186,283),(206,266),(225,261)),
       path(3,(95,252),(96,276),(91,307)),path(3,(184,247),(189,273),(176,291)),
       path(3,(83,181),(102,171),(144,165)),path(3,(124,127),(151,102),(175,111)),
       lane(3,(78,180),(64,200),(66,220),(71,236),(61,246)),
       lane(4,(16,93),(16,68),(28,35),(27,18)),
       lane(3,(205,110),(213,59),(187,38),(160,45),(145,47)),
       lane(3,(145,47),(123,54),(103,60)),lane(3,(108,69),(100,49),(117,30),(113,11)),
       lane(3,(58,200),(50,203),(50,186))]
    for s in [-1,1]:
        p.extend([lane(3,axis(0,31),axis(s*17,31),axis(s*17,67),axis(0,67)),
                  lane(2.2,axis(0,46),axis(s*17,46)),lane(2.5,axis(s*17,56),axis(s*22,96))])
    for i in range(8):p.append(lane(1.6,axis(-24,102+i*7),axis(26,102+i*7)))
    return union_all(p)

def east(g,stage):
    # P33 gives two non-identical play areas. Equipment types are generic.
    for x,y,z in ((146,46,3.05),(204,76,.09)):
        with g.at(x,y,z):
            g.cyl(0,0,.03,6.33,.05,'#c48a67',22)
            g.cyl(-1.2,.12,.061,4.3,.016,'#d9ab70',25)
            if stage<2:continue
            for s in [-1,1]:
                for j in [-1,1]:
                    g.cyl(1.3+.9*s,.92*j,1.55,.079,3,'#8e553a')
                    g.beam((-2.9,s*1.35,0),(-3,s*1.35,2.45),.07,'#467b69')
                g.beam((-3,s*.85,2.45),(-3,s*.85,.64),.028,INK)
            g.box(-3,0,2.45,.17,3,.15,'#638576')
            g.box(-3,0,.65,.69,1.77,.12,'#c65236')
            g.box(1.3,0,1.54,2.13,2.15,.18,'#519584')
            g.cyl(1.3,0,3.43,1.84,1,'#b65539',4,.17)
            for s in (-1,1):g.beam((1.3+.55*s,-1,1.6),(1.3+.55*s,-4.6,.21),.12,'#e39942')
            g.face([(.75,-1,1.6),(.75,-4.6,.21),(1.85,-4.6,.21),(1.85,-1,1.6)],'#ebb459')
    with g.at(190,32,.08):
        g.cyl(0,0,.02,9.4,.042,'#a89f91',48)
        for i in range(4):
            g.cyl(0,0,.05+.012*i,8.7-1.7*i,.01,PAVE if i%2 else STONE,40)
            for j in range(8*(4-i)):
                a=j*tau/(8*(4-i))
                g.cyl((8.38-1.7*i)*cos(a),(8.38-1.7*i)*sin(a),.1,.11,.035,'#586566',6)
    # Additional service volumes in the south-east grouping, their uses are provisional.
    for x,y,w,d,a in [(118,15,11,8,-.26),(122,27,8,9,-.15),(145,79,18,4,.29),(173,51,16,7,pi/2)]:
        with g.at(x,y,.06,a):
            g.box(0,0,2.17,w,d,4.32,'#eee5d6')
            h.roof(g,w+1.66,d+1.42,4.41,1.86,stage)
            for i in range(5):
                g.box((i-2)*w/5,-d/2,1.7,w*.16,.15,2.77,'#593d2b')
                g.box((i-2)*w/5,-d/2-.09,2.01,w*.13,.06,1.64,'#4b5657')

def hill_walk(g,m,hills,stage):
    for i,(x,y,r,d,ht) in enumerate(hills[:3]):
        # Steps follow the six elevation bands on the southern approach.
        with g.at(x,y,.06):
            profile=[(1.07,.0),(.91,.20),(.76,.42),(.63,.63),(.395,.904),(.224,1)]
            for (r0,z0),(r1,z1) in zip(profile,profile[1:]):
                stairs(g,0,-d*r0,0,ht*z0,2.65,ht*(z1-z0),d*(r0-r1),round(ht*(z1-z0)/.177))
            g.cyl(0,0,ht-.27,5.6,.62,STONE,24)
            with g.at(0,0,ht+.04):
                if i==0:m.wanshou(g,stage)
                else:h.pavilion(g,stage)
    if stage>=2:
        for x,y in ((48,292),(70,256),(25,275),(137,249),(147,305),(205,271)):
            lamp(g,x,y)
    # A translucent-roofed bank-side walk is reported in N07. Model as frosted panels.
    with g.at(68,319,.04,.158):
        for j in range(-4,5):
            for d in (-1,1):g.box(j*3,d,1.37,.125,.128,2.74,INK)
            for d in (-1,1):
                g.face([(j*3+i,j0,2.85-.28*abs(j0)) for i,j0 in [(-1.5,0),(-1.5,d*1.4),(1.5,d*1.4),(1.5,0)]],'#b9c9bf')
                g.box(j*3,d,2.6,3,.11,.13,INK)

def props(g):
    for x,y,a in ((14,182,1.57),(14,193,1.57),
                  (61,242,-.3),(55,241,-.3),(35,298,.2),(106,303,.1),(153,300,-.35),
                  (100,218,1.57),(100,228,1.57),(107,212,-.07),(132,114,-.9)):
        with g.at(x,y,.09,a):
            for s in (-1,1):
                g.box(s*.75,0,.19,.09,.45,.38,INK)
                g.box(s*.75,.24,.45,.08,.08,.82,INK)
            for i in range(5):
                g.box(0,.1*i-.2,.4,2.18,.093,.08,WOOD)
                if i>1:g.box(0,.19,.45+.1*i,2.18,.07,.087,WOOD)
            lamp(g,1.45,.31,0)
    for s in (-1,1):
        for i in range(12):
            x,y=axis(s*3.35,80+i*9)
            if not 150<y<169:lamp(g,x,y)
    # Two broad flights facing the west sidewalk.
    for y in (174,202):
        stairs(g,9,y,-pi/2,0,10,.54,5,4)
        stairs(g,21,y,pi/2,0,10,.54,5,4)
        g.box(15,y,.27,2,10,.54,STONE)
        for s in (-1,1):g.box(15,y+s*5,.5,12,.29,.97,STONE)
    # Inlaid paving lines, timber seats and paving bands demarcate the courts.
    for x,y,w,d,a in ((126,-20,21,13,-.29),(85,217,22,31,-.18),(145,165,35,10,-.12)):
        with g.at(x,y,.083,a):
            for i in range(int(w/1.25)):g.box(i*1.25-w/2,0,.0025,.024,d,.005,'#998b77')
            for j in range(int(d/1.25)):g.box(0,j*1.25-d/2,.003,w,.024,.006,'#998b77')
            for v in (-1,1):
                g.box(v*w/2,0,.004,.28,d,.008,'#998b77')
                g.box(0,v*d/2,.004,w,.28,.008,'#998b77')
    for j in range(4):
        with g.at(68+j*3.5,306,.12,.1):
            g.box(0,1.9,.09,3.6,4.35,.18,WOOD)
            g.box(0,4,.86,3.6,.1,.1,INK)
            g.box(0,4,.53,3.6,.1,.1,INK)
            g.box(1.7,4,.5,.12,.12,1,INK)

def shore(g,water,rnd,stage):
    # Natural riprap in broken clusters, light ripples and pads local to the lotus basin.
    clear=union_all([box(75,148,87,175),box(105,152,117,169),box(129,159,156,168),
                     box(14,83,46,102),box(148,121,179,131),box(58,211,68,224),
                     box(19,236,29,261),box(56,163,84,167),box(11,154,26,168)])
    prepare(clear)
    for w in water:
        if w.is_empty:continue
        bank=w.exterior
        n=int(bank.length/1.3)
        for j in range(n):
            if sin(j*.091)+rnd.random()<.36:continue
            p=bank.interpolate(j/n,normalized=True)
            if (p.x<26 and 88<p.y<124) or 184<p.y<190 or 243<p.y<247:continue
            if clear.contains(p):continue
            scale=rnd.uniform(.31,1.19)
            g.ball(p.x,p.y,.04,scale,.74*scale,.86*scale,rnd.choice(['#948e80','#aba797','#989684','#867e70']),6)
    for k,w in enumerate(water):
        core=w.buffer(-1.4)
        xmin,ymin,xmax,ymax=w.bounds
        for j in range(round(w.area/1.5)):
            x,y=rnd.uniform(xmin,xmax),rnd.uniform(ymin,ymax)
            if not core.contains(Point(x,y)):continue
            if k==1 and sin(x*.26)+cos(y*.31)>.51:
                g.cyl(x,y,.084,rnd.uniform(.22,.53),.022,rnd.choice(['#789a56','#658e4f','#87a75b']),7)
                if rnd.random()<.077:
                    g.beam((x,y,.07),(x,y,.51),.021,'#6b834a',4)
                    for a in range(6):g.ball(x+.1*cos(a),y+.1*sin(a),.52,.087,.083,.125,'#ee9eab',5)
            elif stage>=3:
                g.face([(x-1,y,.069),(x,y-.05,.069),(x+.76,y,.069),(x+.1,y+.05,.069)],
                       rnd.choice(['#799d92','#699385','#559085']))

def planting(g,cover,hills,stage):
    rnd=Random(607)
    pts=[]
    edge=site(); wet=union_all(waters()).buffer(1.4); prepare(wet)
    def plant(x,y,height,kind='park',z=.054):
        if wet.contains(Point(x,y)):return
        height=min(height,edge.boundary.distance(Point(x,y))*1.52)
        with g.at(x,y,z):
            trees.tree(g,'south park '+str(len(pts)),height,kind)
            if stage>=3 and kind!='pine':
                g.cyl(0,0,.65,.028*height,1.3,'#d4cfba',7,.022*height)
        pts.append((x,y))
    # Marked avenue and shaded quadrangle in A04 and P14.
    for s in (-1,1):
        for y in (15,23,43,50,56,79,87,110,122,135,147):
            x0=14.6 if y<30 else 6.7 if y<72 else 12.2
            x,b=axis(x0*s,y)
            if 145<b<170:continue
            plant(x,b,rnd.uniform(9.6,13.4),'pine' if y in (23,87) else 'park')
        for y in (41,48,54):
            plant(*axis(s*13.4,y),rnd.uniform(10.8,14.3))
    # P02 has a continuous high canopy above the ridge. Flank the through path.
    for side in (-1,1):plant(*axis(side*4.35,38.4),15.8+side*.6)
    # Additional shade along broad paved courts. A20, M20 and P24 show tree wells.
    for x,y in [
        (44,7),(73,3),(25,8),(31,16),(89,2),(95,7),(103,4),(108,-7),(112,-14),
        (90,32),(98,37),(49,44),(48,64),(51,74),(84,67),(90,79),(58,83),
        (21,168),(34,174),(50,172),(42,151),(51,151),(68,173),
        (56,177),(82,180),(72,198),(91,202),(96,203),(110,210),(116,217),
        (75,209),(71,225),(77,233),(112,237),(117,229),(103,255),(89,254),
        (79,247),(81,254),(97,256),(49,244),(57,242),(69,238),(13,186),
        (16,197),(18,211),(26,218),(19,223),(14,168),(12,133),(16,125),
        (129,172),(129,183),(157,172),(164,167),(172,108),(201,94),(218,73),
        (192,86),(197,60),(187,67),(213,55),(205,103),(189,113),(175,167)]:
        if wet.contains(Point(x,y)) or min(hypot(x-a,y-b) for a,b in pts)<4:continue
        plant(x,y,rnd.uniform(9.8,15.9),'pine' if x in (98,103,12,49,69) else 'park')
        if stage>=3:
            g.box(x,y,.15,2.18,2.18,.2,'#948e82')
            g.box(x,y,.254,1.85,1.85,.016,'#677b48')
    for x in range(151,185,7):
        for y in (91,98):
            if cover.contains(Point(x,y)):plant(x,y,11+rnd.random()*3.4)
    # Individual hillside trees are sunk at the base to follow the uneven ground.
    for x,y,rx,ry,ht in hills[:3]:
        for j in range(29):
            t=tau*(j+rnd.random())/29
            if abs(cos(t))<.21 and sin(t)<0:continue
            q=rnd.uniform(.31,.96)
            p,u=x+rx*cos(t)*q,y+ry*sin(t)*q
            if min((hypot(p-a,u-b) for a,b in pts),default=10)<4:continue
            z=max(.04,ht*min(.96,(1-q)*1.42)-1.4)
            plant(p,u,rnd.uniform(8,13),'pine' if j%3==0 else 'park',z)
    # Preserve view corridors, entry plazas, pools and the street behind the park edge.
    lawns=cover.buffer(-1.5)
    prepare(lawns)
    for _ in range(13500):
        x,y=rnd.uniform(10,222),rnd.uniform(-21,320)
        if not lawns.contains(Point(x,y)):continue
        H=rnd.uniform(6.9,14.8)
        if min(hypot(x-a,y-b) for a,b in pts)<(3.7+.105*H):continue
        plant(x,y,H,'pine' if rnd.random()<.17 else 'park')
    shrubs=0
    if stage>=3:
        prepare(cover)
        for j in range(800):
            x,y=rnd.choice(pts)
            for i in range(rnd.randint(1,4)):
                x+=rnd.uniform(-2,2);y+=rnd.uniform(-2,2)
                if not cover.contains(Point(x,y)):continue
                with g.at(x,y,.05):trees.bush(g,shrubs,rnd.uniform(.54,1.42))
                shrubs+=1
    return len(pts),shrubs

def build(g,stage):
    import monuments as m
    park=site()
    def group(key):g.group('中山公园 · '+key)
    group('园界与万寿山')
    g.paving(park,.039,'#94a56d')
    hills=terrain(g)
    water=[w.intersection(park) for w in waters()]
    wet=union_all(water)
    paved=paving().intersection(park).difference(wet)
    group('水面与园路')
    g.paving(wet.simplify(.005),.062,'#4b837d')
    g.paving(wet.buffer(-1.7),.063,'#447772')
    # Ignore sub-square-centimetre slivers at the branch/path intersections.
    from mesh import triangles
    for p,q,r in triangles(paved.simplify(.005)):
        area2=(q[0]-p[0])*(r[1]-p[1])-(q[1]-p[1])*(r[0]-p[0])
        if abs(area2)>.0002:g.face([(*v,.08) for v in (p,q,r)],PAVE)
    g.paving(paved.buffer(-.35),.081,'#b9b5a9')
    group('南口 · 石坊与仪门')
    entrance(g,stage,m)
    group('学政遗址与纪念轴')
    courtyard(g,stage,m)
    group('水院亭桥与书场')
    waterside(g,stage,m)
    group('忠邦亭与古藤架')
    wisteria(g,stage,m)
    group('山路与亭阁')
    hill_walk(g,m,hills,stage)
    group('东南庭院与游乐场')
    east(g,stage)
    n=s=0
    if stage>=2:
        group('驳岸与荷花')
        shore(g,water,Random(21),stage)
        if stage>=3:
            group('临水坐凳与园灯')
            props(g)
        group('乔灌木')
        reserved=[box(12,90,26,124),box(11,2,89,38),box(97,174,129,207),
                  box(45,148,72,161),box(41,192,74,205),box(38,245,65,260),
                  box(125,158,163,196),box(105,-23,144,37),box(133,70,161,86),
                  box(165,39,182,61),box(178,20,204,42),box(170,114,210,173),
                  box(9,157,27,168),box(43,208,70,226),arr(*axis(0,44),31,58,A)]
        reserved+=[box(x-rx,y-ry,x+rx,y+ry)for x,y,rx,ry,ht in hills]
        cover=park.buffer(-2.6).difference(union_all([wet.buffer(1.2),paved.buffer(.55),*reserved]))
        n,s=planting(g,cover,hills,stage)
    return dict(trees=n,bushes=s,ponds=len(water),area_m2=round(park.area,1))

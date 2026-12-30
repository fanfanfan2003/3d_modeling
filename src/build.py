"""Jiangyin. Run from project root; integer stage from 0 to 3."""
import math,random,json,sys
from math import sin,cos,pi,hypot,atan2
from shapely.geometry import Polygon, LineString,Point,box
from shapely.ops import unary_union
from shapely import affinity
from mesh import Mesh,triangles
import heritage,shops

stage=int(sys.argv[1])
assert stage in range(4)
if stage>=2:import trees
if stage>=3:import life
g=Mesh()
D=json.load(open('data/layout.json'))
area=box(*D['bounds_m'])
garden=Polygon(D['garden'])
stats=dict(lots=0,infill=0,trees=0,storefronts=0)
roads=[(name,w,LineString(pts)) for name,w,pts in D['roads']]
car=[r for r in roads if r[0] not in ('人民路步行街','福地商业街')]
def band(rows,extra=0):
    return unary_union([ls.buffer(w/2+extra,quad_segs=4) for name,w,ls in rows])&area

def xy(line,d):
    p=line.interpolate(d)
    q=line.interpolate(d+.01)
    return p.x,p.y,atan2(q.y-p.y,q.x-p.x)

def slab(poly,z,h,c,top=None):
    g.paving(poly,z+h,top or c)
    for a,b in zip(poly.exterior.coords,list(poly.exterior.coords)[1:]):
        g.face([(*a,z),(*b,z),(*b,z+h),(*a,z+h)],c)

def tile(x,y,w,d,h,c,z=0):
    g.box(x,y,z+h/2,w,d,h,c)

def terrain():
    g.group('00 · 街区基座')
    tile(40,76.5,610,557,8,'#a7a79b',-8.25)
    tile(40,76.5,610,557,.20,'#cdc6b8',-.25)
    g.paving(area,-.045,'#c9c4b8')
    g.group('01 · 道路')
    g.paving(band(roads,3.1),-.036,'#ded8c9')
    g.paving(band(car),-.026,'#727978')
    if stage:
        for name,w,line in car[:4]:
            for i in range(3,int(line.length)-4,6):
                x,y,a=xy(line,i)
                if not area.buffer(-2).contains(Point(x,y)):continue
                if any(other!=name and l.distance(Point(x,y))<ww*.5+5 for other,ww,l in roads):continue
                with g.at(x,y,-.02,a):
                    for off in ([-.16,.16] if w>15 else [0]):
                        g.box(0,off,0,6.1 if w>15 else 3,.13,.01,'#f7c563')
                    for s in (-1,1):
                        g.box(0,s*(w/2-.35),0,6.1,.16,.01,'#f8f4e3')
                        if w>15:g.box(0,s*w/4,0,3.1,.13,.01,'#f8f4e3')
        for x,y,a,w in [(-183,53,0,22),(-186,9,0,22),(-207,38,1.3,16),(259,-122,1.19,14),(155,-108,0,11),(-202,-138,0,22)]:
            with g.at(x,y,-.012,a):
                for k in range(-w//2+1,w//2):g.box(k,0,0,.5,4.8,.012,'#faf5e9')
    for k in [2,5]:
        name,w,ls=roads[k]
        g.group('02 · '+name)
        walk=ls.buffer(w/2+.8,cap_style=2)
        if k==2:walk=walk.difference(roads[0][2].buffer(10.9))
        g.paving(walk,-.009+k*.001,'#e3d6bf' if k==2 else '#c5b59f')
        if not stage:continue
        for off in (-w*.33,-w*.3,w*.3,w*.33):
            g.paving(ls.offset_curve(off).buffer(.12)&walk,.003,'#8d8275')
        for i in range(15,int(ls.length)-2,4):
            x,y,a=xy(ls,i)
            with g.at(x,y,.007,a):
                g.box(0,0,0,.09,w,.006,'#a59c8e')
                if i%16==15:
                    for j,c in enumerate(('#988872','#efe2cb','#b0987b')):
                        g.box(0,0,.005+j*.004,3.6-j*.67,3.6-j*.67,.004,c,pi/4)
    g.group('03 · 中山公园 · 拟合范围')
    g.paving(garden,-.015,'#90a365')

def lot(p,q,d):
    x,y=p;dx,dy=q[0]-x,q[1]-y
    w=hypot(dx,dy);a=atan2(dy,dx)
    poly=Polygon([p,q,(q[0]-sin(a)*d,q[1]+cos(a)*d),(x-sin(a)*d,y+cos(a)*d)])
    return w,a,poly
def lots():
    occ=[]
    for idx,(name,p,q,d,n,style,names) in enumerate(D['lots']):
        if idx<6 or idx==8 or idx==7 or idx==23 or idx==24:p,q=q,p
        w,a,poly=lot(p,q,d)
        conflicts=sum(t.intersection(poly).area for t in occ)
        clash=band(roads).intersection(poly).area
        if conflicts>1 or clash>1 or not area.contains(poly):raise ValueError('check',name,round(conflicts),round(clash),round(poly.area-area.intersection(poly).area))
        occ.append(poly)
        g.group('10 · '+name)
        with g.at((p[0]+q[0])/2,(p[1]+q[1])/2,0,a):
            building(idx,name,w,d,n,style,names.split())
        stats['lots']+=1
    return unary_union(occ)

def building(idx,name,w,d,n,style,names):
    h=4.4+(n-1)*(4.15 if style=='mall' else 3.45)
    wall=['#e7dfcf','#d1b898','#dad4c5','#b38867','#e1d4ba'][idx%5]
    if style=='fudi':wall='#faf4e6'
    tile(0,d/2,w,d,h,wall)
    if stage:facade(idx,name,w,d,h,n,style,names,wall)

def infill(taken):
    rand=random.Random(552)
    remain=area.buffer(-3).difference(unary_union([band(roads,3.8),garden.buffer(5),taken.buffer(3)]))
    g.group('20 · 周边推定体量')
    # Pack small residential courtyards and hospital wings in the uncovered blocks.
    for k in range(3):
        for j in range(30):
            for i in range(23):
                x=-247+i*28+k*7
                y=-189+j*18+k*5
                if y<110 and -23<x<150: a=-.295
                else:a=-.055
                if k==0 and x>110 and y>215:
                    w,d=49,22
                else:w,d=[(47,14),(24,12),(15,9)][k]
                p=affinity.rotate(box(x-w/2,y-d/2,x+w/2,y+d/2),a,origin=(x,y),use_radians=True)
                if not remain.contains(p):continue
                remain=remain.difference(p.buffer(2.4,join_style=2))
                stats['infill']+=1
                n=rand.choice([4,5,6,6,7,8]) if k<2 else rand.choice([2,3,4])
                if d==22:n=rand.choice([6,10,12])
                wall=rand.choice(['#d1c3ae','#d9c8b2','#eee7d7','#d6b99c','#e7dcd2'])
                h=n*3.1
                with g.at(x,y,0,a):
                    tile(0,0,w,d,h,wall)
                    if stage:background(w,d,h,n,rand)
    return remain

def park_base():
    g.group('30 · 学政衙署仪门与示意院落')
    with g.at(-117.18,17.14):heritage.build(g,stage)
    g.group('31 · 园亭')
    for x,y in [(-35,164),(-133,271)]:
        with g.at(x,y):heritage.pavilion(g,stage)
    if stage>=2:park_detail()

def main():
    terrain()
    occupied=lots()
    infill(occupied)
    park_base()
    if stage>=2:street_detail()
    g.save('model/jiangyin.glb' if stage==3 else f'work/s{stage}.glb')
    print(stats)

GLASS=['#405d69','#54727a','#66848b','#749195','#52696c','#39494c']
TILE='#4c5557'
def hip(w,d,h,rise,c=TILE):
    l=max(w/2-d*.28,w*.24)
    for s in (-1,1):
        g.face([(-w/2,s*d/2,h),(w/2,s*d/2,h),(l,0,h+rise),(-l,0,h+rise)][::-s],c)
        g.face([(s*w/2,-d/2,h),(s*w/2,d/2,h),(s*l,0,h+rise)][::s],c)
        g.box(0,s*d/2,h,w+.24,.26,.25,c)
    g.box(0,0,h+rise,2*l+.65,.31,.35,c)

def facade(idx,name,w,d,h,n,style,names,wall):
    rand=random.Random(252+idx)
    mall=style=='mall'
    cn=style=='fudi'
    frame='#654537' if cn else ['#cdc1ab','#f6ebdb','#ab8764','#e1dcd0'][idx%4]
    eave=TILE if cn else frame
    bays=round(w/6.8)
    signs={round((i+1)*bays/(len(names)+1)-.5):nm for i,nm in enumerate(names)}
    slots={1:[1],2:[3],4:[2],6:[3,6,7],13:[2],15:[4,5],17:[0],20:[2],21:[5]}.get(idx)
    if slots:signs=dict(zip(slots,names))
    for i in range(bays):
        with g.at((i+.5-bays/2)*w/bays,0):
            shops.shop(g,w/bays,signs.get(i,''),idx*37+i,stage)
            stats['storefronts']+=1
    for side,(x,y,a,length) in enumerate([(0,0,0,w),(w/2,d/2,pi/2,d),(0,d,pi,w),(-w/2,d/2,-pi/2,d)]):
        with g.at(x,y,0,a):
            if side:
                g.box(0,-.08,2.14,length,.2,4.27,'#a49a8c')
                g.box(0,-.22,2.04,length*.94,.14,2.92,GLASS[1])
            g.box(0,-.27,4.38,length+.34,.77,.32,eave)
            g.box(0,-.26,h,length+.35,.77,.45,eave)
            count=max(3,round(length/(4.1 if mall else 3.35)))
            step=length/count
            fh=(h-4.4)/(n-1)
            for f in range(n-1):
                z=4.4+fh*(f+.49)
                if not side or mall:g.box(0,-.13,z-fh*.49,length,.32,.23,frame)
                for i in range(count):
                    dx=-length/2+(i+.5)*step
                    ww=step*(.94 if mall else .71)
                    if mall and idx%2 and i%5 in (1,2) and f>0:continue
                    glass=rand.choice(GLASS)
                    g.box(dx,-.078,z,ww,.2,fh*.61,glass)
                    if side==0 or side%2 and stage>=2:
                        g.box(dx,-.21,z-fh*.32,ww+.27,.41,.14,frame)
                        g.box(dx,-.19,z,ww,.065,.087,frame)
                        for t in ([-.35,-.175,0,.175,.35] if cn else [-.19,.19]):
                            g.box(dx+t*ww,-.194,z,.078,.09,fh*.62,frame)
                        if stage==3 and not mall and not cn and i%4==1:
                            g.box(dx,-.47,z-fh*.4,1.04,.56,.58,'#d7d2c3')
                            g.beam((dx-.18,-.75,z-fh*.4),(dx-.18,-.79,z-fh*.4),.21,'#716a62')
            for i in range(count+1):
                if i%2==0 or mall or i==count:
                    g.box(i*step-length/2,-.24,h/2+2.25,.31 if mall else .36,.5,h-4.4,frame)
            if cn:
                g.box(0,-.75,4.34,length+1,1.6,.23,TILE)
                for i in range(count):
                    g.box((i+.5-count/2)*step,-.69,4.05,.19,1.36,.24,frame)
                for i in range(1,count,2):
                    xx=(i-count/2)*step
                    g.beam((xx,-1.3,4.21),(xx,-1.3,3.65),.034,frame)
                    g.ball(xx,-1.3,3.64,.31,.31,.39,'#c83923')
                    g.cyl(xx,-1.3,3.22,.07,.24,'#e7ac3c')
            if not side and mall:
                width=min(w-.6,len(name)*2.4+3)
                g.box(0,-.64,h-2.65,width,.54,3.74,'#37474b' if idx%2 else '#7d4338')
                g.text(name,0,-.937,h-2.63,width-2,2.21,'#ffdda0')
                g.box(0,-1,4.31,w,2,.17,'#555d60')
                for j in range(bays+1):
                    dx=(j/bays-.5)*w
                    g.beam((dx,-.1,5.63),(dx,-2,4.36),.045,'#8a8571')
    if cn:
        for i in range(2):
            with g.at(0,d*(i+.5)/2):
                hip(w+1,d/2+.67,h+.22,2.7)
                if stage==3:
                    for j in range(-int(w*.86),int(w*.86)+1):
                        x=j*.54
                        for s in [-1,1]:
                            g.beam((x,s*(d/4+.33),h+.26),(x*.8,0,h+2.95),.061,'#64696a',5)
    else:
        tile(0,d/2,w-.6,d-.6,.25,'#948e82',h)
        tile(-w*.21,d*.68,w*.27,d*.26,2.7,wall,h)
        for s in (-1,1):
            g.box(0,d/2*(1+s),h+.38,w,.28,.86,wall)
            g.box(s*w/2,d/2,h+.38,.28,d,.86,wall)
        if stage>=2:
            for i in range(2+int(mall)*2):
                x=(i-1)*2.8
                tile(x,d*.34,2,3,1.45,'#d8d8ce',h+.25)
                for sy in (-.64,.64):g.cyl(x,d*.34+sy,h+1.73,.53,.1,'#49585e',10)

def background(w,d,h,n,rand):
    for s in [-1,1]:
        for i in range(round(w/4)):
            x=(i+.5-round(w/4)*.5)*w/round(w/4)
            for j in range(n):
                z=1.61+3.1*j
                g.box(x,s*d*.5,z,2.21,.22,1.67,rand.choice(GLASS))
                if j and i%3==1 and s==-1:
                    g.box(x,s*(d/2+.44),z-.77,3.14,1.39,.26,'#ece6da')
                    g.box(x,s*(d/2+1.06),z-.3,3.1,.12,.79,'#959b95')
        for j in range(n):
            g.box(s*w/2,0,1.61+3.1*j,.22,1.32,1.6,'#68787a')
    if n<=6 and d<17:
        hip(w+.6,d+.65,h,2.3,rand.choice(['#77665d','#996859','#596367','#616667']))
    else:
        tile(0,0,w+.31,d+.31,.38,'#b6b6ad',h)
        tile(0,0,w-.82,d-.82,.13,'#878987',h+.38)
        tile(-w*.24,0,6,4.3,2.8,'#e1ddd4',h+.5)
        if d>17:
            tile(0,0,w*.58,d*.63,3.8,'#d9d2c4',h+1)
            for x in (-4,0,4):g.cyl(x,0,h+6.1,1.46,2.7,'#bac1be')

def put_tree(x,y,h,kind='street'):
    with g.at(x,y):
        trees.tree(g,stats['trees'],h,kind)
    stats['trees']+=1

def curve(pts,count=3):
    for _ in range(count):
        tmp=[pts[0]]
        for (x,y),(u,v) in zip(pts,pts[1:]):
            tmp.extend([(.75*x+.25*u,.75*y+.25*v),(.25*x+.75*u,.25*y+.75*v)])
        pts=tmp+[pts[-1]]
    return LineString(pts)

def park_detail():
    r=random.Random(45)
    g.group('32 · 假设景观 · 水岸石桥')
    lake=Polygon([(-89,188),(-77,163),(-62,167),(-51,178),(-31,181),(-22,193),(-30,211),(-49,208),(-62,223),(-98,211),(-113,223),(-114,206)]).buffer(8).buffer(-9)
    g.paving(lake.buffer(1.3),.002,'#b2ac91')
    g.paving(lake,.018,'#629d98')
    for i in range(int(lake.length/1.2)):
        x,y,a=xy(lake.exterior,i*1.2)
        g.ball(x,y,.19,r.uniform(.44,1.5),r.uniform(.6,1.5),r.uniform(.39,1.18),r.choice(['#746f63','#8a8879','#8d8b7a','#a6a093']),5)
    for i in range(270):
        x,y=r.uniform(-108,-24),r.uniform(167,222)
        if lake.contains(Point(x,y)):g.box(x,y,.026,r.uniform(.5,2.2),.085,.006,'#a6c9b9')
    with g.at(-68,194):
        for s in (-1,1):
            for k in range(-11,12):
                z=2.23-2*(k/11)**2
                g.box(1.86*s,k*2.86,z+.44,.19,.19,1.09,'#b0aca2')
                if k<11:g.beam((1.86*s,k*2.86,z+.9),(1.86*s,(k+1)*2.86,3.13-2*((k+1)/11)**2),.115,'#ddd6be')
        for k in range(-33,34):
            z=2.23-2*(k/33)**2
            g.box(0,k*.95,z-.23,4.1,1,.46,'#d8d1c0')
            if k%12==0:g.box(0,k*.95,z/2,3.8,.86,z,'#a4a08d')
    g.group('33 · 假设景观 · 游径')
    lines=[
      [(-117,98),(-117,132),(-92,163),(-68,162),(-35,164),(-12,148),(11,156)],
      [(-181,194),(-148,197),(-146,154),(-117,132),(-78,123),(-69,87),(-32,64),(-26,-10)],
      [(-117,132),(-150,143),(-155,197),(-132,228),(-135,279),(-120,346)],
      [(-132,228),(-104,245),(-68,225),(-55,241),(-28,224),(-16,194),(-35,164),(-46,130),(-29,73),(-4,96)],
      [(-133,271),(-102,304),(-56,305),(-38,264),(-55,241),(-68,225)],
      [(-68,225),(-94,261),(-79,277),(-52,276),(-34,253),(16,235)],
      [(-117,35),(-146,26),(-158,56),(-152,116),(-117,132)],
      [(-117,35),(-73,27),(-43,40),(-69,87),(-76,119),(-35,164)],
      [(-68,162),(-68,144),(-78,123)]]
    path=unary_union([curve(pts).buffer(2.4 if i<2 else 1.46) for i,pts in enumerate(lines)])
    path=path.union(Point(-117,26).buffer(16)).union(Point(-68,225).buffer(8))
    path=path.union(Point(-133,271).buffer(9)).union(Point(-35,164).buffer(8))
    g.paving(path.buffer(.4)&garden,.005,'#b3a387')
    g.paving(path&garden,.011,'#e1d7bd')
    g.group('34 · 园林 · 树冠示意')
    free=garden.buffer(-4).difference(unary_union([path.buffer(2),lake.buffer(3),box(-145,14,-89,102),box(-124,72,-110,132),box(-178,35,-158,64)]))
    for j in range(35):
        for i in range(23):
            x=-165+i*8.5+r.uniform(-2.5,2.5)
            y=30+j*8.7+r.uniform(-2.7,2.7)
            if not free.contains(Point(x,y)):continue
            if r.random()<.71:
                put_tree(x,y,r.uniform(6,15),'pine' if r.random()<.16 else 'park')
            else:
                with g.at(x,y):trees.bush(g,i+j*32,r.uniform(1,3.1))
    if stage==3:
        for i in range(0,360,12):
            x,y,a=xy(lake.exterior,i%lake.length)
            with g.at(x,y):trees.bush(g,i,1.6)
        for j,pts in enumerate(lines):
            l=curve(pts)
            for i in range(13,int(l.length)-4,26):
                x,y,a=xy(l,i)
                if not garden.buffer(-4).contains(Point(x,y)):continue
                with g.at(x,y,.02,a):
                    with g.at(0,2.5 if j>1 else 3.2):
                        if i%4==1:life.bench(g)
                        else:life.lamp(g,True)
                    with g.at(3,0,0,-pi/2):life.person(g,i+19*j)

def street_detail():
    g.group('40 · 行道树与树池')
    r=random.Random(330)
    for k in (2,5,0,7,3,6):
        name,w,ls=roads[k]
        step=16 if k!=5 else 18
        for i in range(24,int(ls.length)-8,step):
            x,y,a=xy(ls,i)
            for side in [-1,1]:
                off=side*({2:7.5,5:4.4}.get(k,w/2+1.68))
                u,v=x-off*sin(a),y+off*cos(a)
                pt=Point(u,v)
                if not area.buffer(-3.4).contains(pt) or -133<u<-100 and 3<v<29:continue
                if any(j!=name and l.distance(pt)<ww/2+4 for j,ww,l in roads):continue
                if k==0 and side==-1 and 42<v<66:continue
                with g.at(u,v,0,a):
                    tile(0,0,2.36,1.92,.29,'#b7a994')
                    tile(0,0,2.04,1.6,.31,'#776a4d')
                    tile(0,0,1.92,1.51,.35,'#73854c')
                    put_tree(0,0,r.uniform(6.8,9.5) if k!=5 else r.uniform(5.2,6.5))
                    if stage==3:
                        for j in (-1,1):
                            with g.at(j*.73,0,.29):trees.bush(g,i+j,.69)
                        with g.at(0,0,0,pi if side<0 else 0):
                            if k in (2,5):
                                with g.at(2.66,0):life.bench(g)
                            with g.at(-1.59,0):life.lamp(g,k==5)
    if stage==3:street_life()

def car_model(idx):
    paint=['#f7f3e8','#336276','#ccc7bb','#973f37','#3a424d','#f0ece4','#84a6a3'][idx%7]
    g.box(0,0,.67,4.42,1.84,.68,paint)
    g.box(0,0,.37,4.49,1.86,.17,'#303230')
    g.box(-.21,0,1.2,2.66,1.68,.52,'#344758')
    g.box(-.21,0,1.5,2.61,1.66,.1,paint)
    for s in (-1,1):
        x=-.21+s*1.31
        g.face([(x,-.84,1.49),(x,.84,1.49),(x+s*.53,.84,1),(x+s*.53,-.84,1)],'#4b6472')
        g.box(0,s*.85,1.2,.089,.05,.55,paint)
        for j in (-1,1):
            g.beam((s*1.38,j*.79,.34),(s*1.38,j*.977,.34),.344,'#2a2b2c',12)
            g.beam((s*1.38,j*.979,.34),(s*1.38,j*.989,.34),.19,'#a2a8a6')
            g.box(s*2.23,j*.61,.83,.058,.43,.17,'#ffefe1' if s>0 else '#b23229')
        g.box(s*2.24,0,.56,.055,.42,.15,'#33868d')

def guide(name):
    g.cyl(0,0,1.83,.081,3.66,'#465057')
    for a in (0,pi):
        with g.at(0,0,0,a):
            g.box(0,-.079,3.18,2.85,.16,.82,'#165669')
            g.text(name,0,-.168,3.23,2.43,.438,'#fff8ec')
            g.box(0,-.17,2.89,2.69,.02,.034,'#e4e9ce')

def street_life():
    g.group('41 · S1 中山公园站 · 出入口示意')
    with g.at(-164,55):life.metro(g)
    g.group('42 · 街名导向')
    for x,y,a,txt in [(-164,26,-.345,'人民路步行街'),(167,-80,0,'福地商业街'),(148,-99,0,'青果路'),(253,-97,-.34,'高巷路'),(-202,46,pi/2,'虹桥北路')]:
        with g.at(x,y,0,a):guide(txt)
    # Localised name markers, no attempt at reproducing a facade photograph.
    with g.at(132,-63.73,0,-.33):
        g.box(0,0,7.98,13,.6,2.53,'#663d30')
        g.text('澄江福地',0,-.32,8,10.8,1.84,'#ffda94')
    g.group('43 · 行人及停放车辆')
    r=random.Random(808)
    for k,num in [(2,131),(5,44),(6,14),(7,8)]:
        title,w,l=roads[k]
        for i in range(num):
            x,y,a=xy(l,r.uniform(14,l.length-10))
            d=r.uniform(-w*.24,w*.24) if k!=6 else r.choice((-1,1))*(w/2+.9)
            if abs(x+117)<7 or abs(x-125)<4 or abs(y+55)<3 and k==5:continue
            with g.at(x-sin(a)*d,y+cos(a)*d,.024,a+r.choice([-1,1])*pi/2+r.uniform(-.41,.41)):
                life.person(g,i+33*k)
                if i%6==0:
                    with g.at(.81,.13):life.person(g,102+i)
    for j in range(16):
        with g.at(-117+r.uniform(-4,4),r.uniform(21,39),.091,r.uniform(0,6)):
            life.person(g,j)
    for x,y,a in [(-165,37,0),(76,-50,-.34),(216,-99,-.34),(147,-138,pi/2),(-163,-1,1.44),(305,78,1.44)]:
        for j in range(6):
            with g.at(x+j*.94*cos(a),y+j*.94*sin(a),0,a+1.19+r.uniform(-.12,.12)):
                life.bike(g,j)
    g.group('44 · 道路车辆')
    for x,y,a in [(-168,16,0),(-199,50,pi),(-197,21,-pi/2)]:
        with g.at(x,y,0,a):
            g.cyl(0,0,3.25,.135,6.5,'#4a5152')
            g.box(-4,0,6.38,8,.18,.19,'#4a5152')
            for u in [-7.5,-3.8]:
                g.box(u,-.16,5.87,.48,.35,1.41,'#2d3435')
                for j,c in enumerate(['#569d79','#826c43','#dc4431']):
                    g.beam((u,-.34,5.43+.437*j),(u,-.38,5.43+.437*j),.156,c,10)

    for k in (0,1,3,6,7):
        name,w,l=roads[k]
        for j in range(9,int(l.length)-2,13):
            x,y,a=xy(l,j)
            if not area.buffer(-6).contains(Point(x,y)):continue
            if any(n!=name and other.distance(Point(x,y))<width/2+9 for n,width,other in roads):continue
            for s in (-1,1):
                if r.random()<.36:continue
                d=s*w*(r.choice([.13,.35]) if w>15 else .25)
                with g.at(x-d*sin(a),y+d*cos(a),-.022,a+(pi if s>0 else 0)):car_model(r.randrange(83))
    g.group('45 · 材料示意 · 广济泉四眼井栏')
    # Culture entry supplies the 4 mouths, profile and site area. Longitude is not known.
    with g.at(29,-12,0,-.32):
        g.box(0,0,.16,3.75,4.53,.32,'#aea394')
        for x in (-.77,.77):
            for y in (-.77,.77):
                g.cyl(x,y,.59,.69,.55,'#968d7c',8)
                for j in range(8):
                    a=j*pi/4
                    with g.at(x,y,0,a):
                        g.box(.567,0,.93,.21,.5,.26,'#c3baa5')
                g.cyl(x,y,.87,.484,.012,'#252828',32)

if __name__=='__main__':main()

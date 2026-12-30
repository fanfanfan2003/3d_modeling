"""Pedestrian mall and west/east junctions. Stationing measured from OSM's west node."""
from math import *
from random import Random
from shapely.geometry import box,Point
from shapely.affinity import rotate,translate
from architecture import *
from district import station
import trees,transit,life,hongqiao
from epoch import OLD

def car(g,idx):
    paint=['#dcdedc','#444a52','#425362','#dcd8cc','#5f2423','#8f979d','#d6dee0'][idx%7]
    g.box(0,0,.61,4.39,1.817,.68,paint)
    g.box(0,0,.36,4.47,1.854,.18,INK)
    g.box(-.19,0,1.202,2.5,1.65,.514,'#253341')
    g.box(-.19,0,1.464,2.54,1.69,.074,paint)
    for s in (-1,1):
        x=-.19+s*1.26
        g.face([(x,-.83,1.472),(x,.83,1.472),(x+s*.737,.83,.95),(x+s*.737,-.83,.95)],GL)
        for j in (-1,1):
            g.face([(x,j*.835,1.47),(x+s*.736,j*.835,.95),(x,j*.835,.95)],INK)
            g.beam((s*1.38,j*.79,.346),(s*1.38,j*.977,.346),.344,'#202122',16)
            g.beam((s*1.38,j*.979,.346),(s*1.38,j*.989,.346),.195,STEEL,12)
            g.box(s*2.2,j*.61,.783,.084,.49,.19,'#ffefe1' if s>0 else '#b23229')
        g.box(-.31,s*.84,1.22,.084,.059,.51,paint)
        g.box(s*2.24,0,.56,.055,.42,.15,'#28618d')
        g.box(.96,s*.945,.998,.221,.229,.103,paint)

def light(g,wing):
    c='#344947'
    g.cyl(0,0,3.57,.089,7.14,c,10)
    g.cyl(0,0,.41,.167,.82,c)
    if wing:
        g.cyl(0,0,5,.129,4,c)
        for s in (-1,1):
            pts=[(0,0,6.11),(s*.61,0,6.774),(s*1.69,0,7.32),(s*1.02,0,6.58)]
            g.face(pts,'#eeeeeb')
            for p,q in zip(pts,pts[1:]+pts[:1]):g.beam(p,q,.066,'#ebe9e2',6)
            for i in range(16):
                for j in [-1,1]:g.box(.057*j,s*.121,3.61+.139*i,.04,.029,.058,'#e7dec7')
    else:
        g.cyl(0,0,6.99,.236,.48,'#bfc6be',16,.68)
        g.cyl(0,0,7.24,.711,.071,STEEL,20)
        for i in range(4):
            t=i*pi/2
            g.beam((0,0,6.1),(.66*sin(t),.66*cos(t),7.19),.023,c)

def seat(g,seed,h=8,scale=1):
    r=1.61*scale
    g.box(0,0,.14,2*r-.31,2*r-.31,.27,'#78834c')
    for i in range(4):
        with g.at(0,0,0,i*pi/2):
            for s in (-1,1):g.box(s*(r-.41),r,.25,.058,.38,.5,INK)
            for j in range(6):g.box(0,r-.235+.094*j,.497,r*2-.42+.18*j,.084,.074,'#915834' if j%2 else '#894b2c')
            g.box(0,r,.39,2*r,.36,.111,INK)
    trees.tree(g,seed,h,'street')
    g.cyl(0,0,1,.19,1.44,'#e5e0d2',10,.15)

def planter(g,k):
    g.box(0,0,.55,2.51,.95,.72,'#ebe9de')
    for s in (-1,1):g.box(.992*s,0,.13,.43,.94,.26,'#dddcd3')
    g.box(0,0,.916,2.26,.73,.1,'#666744')
    r=Random(k)
    for j in range(24):
        g.ball(r.uniform(-1,1),r.uniform(-.34,.34),1.04,.226,.165,r.uniform(.164,.32),r.choice(['#5d7839','#c6883c','#664e31','#9f2537','#b2466b']),5)

def shelter(g):
    for j in range(-12,13):
        x=j*.538;z=4.5-.025*x*x
        g.box(x,0,z,.56,5.75,.107,'#dddcd1')
        for s in (-1,1):g.box(x,2.84*s,z-.183,.57,.213,.42,'#edece3')
    for s in (-1,1):
        g.box(s*5.74,0,1.83,.35,.35,3.66,'#eceade')
        g.box(s*5.74,0,3.58,.22,5.56,.168,'#efeade')
        for k in range(-2,3):
            with g.at(2.79*k,3.54*s):planter(g,k+31)
        for j in range(-1,2):
            with g.at(2.32*j,s*.496,0,pi if s>0 else 0):life.bench(g)

def stele(g):
    g.cyl(0,0,.34,4.22,.68,'#eee9df',40)
    g.cyl(0,0,.698,3.99,.126,'#80903d',40)
    g.box(0,0,1.77,6.36,.67,1.89,'#853d2c')
    g.text('人民路步行街',0,-.348,1.86,5.9,.84,'#edbf68')
    g.box(3.11,0,2.29,.61,.81,3.2,'#91c7bd')
    for j in range(9):g.box(0,.361,1.244+.147*j,4.93-(j%3)*.61,.022,.041,BRASS)
    for j in range(6):
        x=-3+.94*j;h=3.18+.64*sin(j*.71)
        g.box(x,.706,h/2,.132,.22,h,'#e4eee4')
        g.box(x+.434,.706,h,.96,.22,.13,'#eef3e9')
    r=Random(428)
    for j in range(167):
        x=r.uniform(-3.42,3.42);y=r.uniform(-3.41,-.39)
        if hypot(x,y)<3.87:g.ball(x,y,.988,.261,.25,.256,r.choice(['#a0af57','#f3ae36','#f6bd3e','#bad158']),5)

def sidewalk(g,stage):
    g.group('12 · 步行街 · 花岗岩铺地')
    if not stage:return
    r=Random(285)
    for start,end in [(5,144.44),(144.44,355.92),(355.92,370.94),(370.94,438.36)]:
        l=end-start
        x,y,a=station(start)
        with g.at(x,y,0,a):
            g.box(l*.5,0,-.003,l,34.98,.015,'#c6b9af')
            for s in [-1,1]:
                for d,w in [(4.86,.43),(5.41,.107),(9.45,.246),(15.14,.42)]:
                    g.box(l*.5,d*s,.014,l,w,.012,'#706e66')
            for i in range(1,int(l)):
                g.box(i,0,.01,.014,34.7,.006,'#797370')
                if i%8==0:g.box(i,0,.018,.166,33.7,.007,'#8a7b72')
            for j in range(-19,20):g.box(l*.5,j*.86,.011,l,.018,.005,'#8e8075')
            if stage>=3:
                for i in range(int(l)):
                    for j in range(-19,20):
                        if r.random()>.27:continue
                        g.face([(i+.015,.86*j+.018,.009),(i+.987,.86*j+.018,.009),(i+.987,.86*j+.844,.009),(i+.015,.86*j+.844,.009)],r.choice(['#bdb5ac','#ccbeb2','#c3b5a7','#c4b8ad']))
    for s in (38,111,185,288,390):
        x,y,a=station(s)
        with g.at(x,y,.017,a):
            for j,c in enumerate(['#79746f','#b9afa4','#827a73','#c7afa0']):
                g.cyl(0,0,j*.009,4-j*.246,.011,c,8)
    if stage<2:return
    g.group('13 · 步行街 · 遮棚与围凳')
    for d in ([] if OLD else [169,226,289]):
        x,y,a=station(d)
        with g.at(x,y,.032,a):shelter(g)
    for s in [-1,1]:
        for i in range(0,25):
            d=23+i*15.25
            if d<77 or abs(d-144)<9 or abs(d-355)<9 or d>395:continue
            x,y,a=station(d,s*8.31)
            with g.at(x,y,.036,a):
                h=r.uniform(7.3,10.3)
                if OLD:
                    g.cyl(0,0,.22,1.1,.42,'#b5ad95',14)
                    trees.tree(g,270+i+31*s,h,'street')
                    continue
                seat(g,270+i+31*s,h)
                if i%2==0:
                    with g.at(-4.17,0):light(g,120<d<319)
    for x,y in [(44,-11),(68,-16)]:
        with g.at(x,y,.039,-.19):seat(g,x,10.5)
    with g.at(63,-32,.035,-.3):seat(g,387,15.4,1.74)
    for j,(x,y,h) in enumerate([(47,-30,14.4),(49,-6,10.6),(26,-3,9.5)]):
        with g.at(x,y,.026,-.31):seat(g,16080+j,h,1.19)
    hongqiao.camphor(g,stage)
    if OLD:
        hongqiao.old_plaza(g,stage)
        return
    x,y,a=station(413)
    with g.at(x,y,.03,a+pi/2):stele(g)
    g.group('14 · 街景小品')
    for d in (81,133,262,337,384):
        x,y,a=station(d)
        with g.at(x,y,.03,a):
            for s in (-1,1):
                with g.at(0,.39*s,0,pi if s>0 else 0):life.bench(g)
    with g.at(342,-108,.05,-1.88):
        g.box(0,0,.106,3,1.3,.21,'#493f36')
        g.box(.19,0,1.16,1.92,.66,1.86,'#b7322a')
        arc(g,.19,-.06,2.08,.6,'#902d1f',.063)
        g.text('澄江福地',.2,-.346,1.37,1.68,.376,'#ffdf95')
        g.text('←',.22,-.351,.95,.8,.66,'#ffdf95')
        g.ball(-1,0,2.37,.19,.181,.21,BRASS)
        g.beam((-.97,0,2.21),(-1.26,0,1.47),.211,BRASS)
        for s in (-1,1):g.beam((-1.26,0,1.49),(-1.22+s*.45,0,.2),.094,BRASS)
    if stage==3:
        g.group('15 · 临时陈设 · 行人与电动车')
        for i in range(133):
            d=r.uniform(24,391)
            if d<90 or min(abs(d-k) for k in [133,169,226,289,262,337,384])<7:continue
            x,y,a=station(d,r.uniform(-5.8,5.8))
            with g.at(x,y,.024,a+r.choice([pi/2,-pi/2])):life.person(g,i)
        for j in range(9):
            with g.at(7,23+j*1.16,.02,-.42):life.bike(g,j)

def build(g,stage):
    parcels=[]
    def place(name,x,y,a,w,d,func,*args):
        parcels.append(translate(rotate(box(-w/2,0,w/2,d),a,use_radians=True,origin=(0,0)),x,y))
        g.group('20 · '+name)
        with g.at(x,y,0,a):func(g,*args,stage)
    # Most public block footprints are partial roof traces. Frontage constraints take priority here.
    x,y,a=station(98,-25.5)
    place('华联商厦',x,y,a+pi,58,42,hualian)
    place('百乐城',25,-56,pi-.335,37,43,mall,37,43,5,'百乐城',0)
    place('人民商场',-64,42,-.249,65,54,mall,65,54,7,'人民商场',3)
    place('精品商厦',-71,-33,pi-.19,51,37,row,51,37,5,5)
    x,y,a=station(169,-19)
    place('进贤街东南',x,y,a+pi,37,32,row,37,32,4,1)
    x,y,a=station(216,-19)
    place('南街商铺',x,y,a+pi,51,30,row,51,30,4,2)
    x,y,a=station(259,-19)
    place('沿街零售',x,y,a+pi,29,22,row,29,22,3,3)
    x,y,a=station(316,-19)
    place('江阴国际购物中心',x,y,a+pi,78,51,mall,78,51,6,'江阴国际购物中心',1)
    place('暨阳大厦',388,-110,-.319,30,28,jiyang)
    place('暨阳商城巷口',364,-71,-pi/2-.096,54,12,row,54,12,3,4)
    place('八佰伴',470,-196,pi-.37,89,38,mall,89,38,6,'八佰伴',2)
    sidewalk(g,stage)
    if not OLD:transit.build(g,stage)
    return parcels

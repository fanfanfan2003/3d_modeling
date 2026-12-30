"""Hongqiao crossing in IMG-2017-01. All street furniture coordinates are inferred."""
from math import cos,sin,pi,tau
import trees, life
from epoch import OLD
from architecture import INK,STEEL,IVORY,GL,RED
def lantern_post(g):
    g.cyl(0,0,2.68,.069,5.36,INK)
    g.cyl(0,0,.59,.139,1.16,'#67594a')
    g.cyl(0,0,1.36,.131,.42,'#85683c',10,.07)
    g.cyl(0,0,5.28,.072,.59,'#d1bc8c',8,.334)
    g.cyl(0,0,5.607,.36,.081,INK,8,.072)
    for s in (-1,1):
        g.box(.33*s,0,4.346,.59,.08,.063,INK)
        g.box(.335*s,0,3.55,.52,.085,1.53,'#ae2423')
        for k in range(4):g.box(.335*s,-.047,3.93-.26*k,.117,.013,.112,'#fbdeb7',.14)

def taxi(g):
    paint='#d69b3f'
    b=[(-2.19,.78,.88),(-1.97,.871,.95),(-1.26,.865,.986),(-.846,.77,1.47),(.55,.772,1.46),(1.135,.853,.971),(2.15,.85,.827),(2.265,.76,.729)]
    for a,d in zip(b,b[1:]):
        x,r,h=a;u,w,z=d
        g.face([(x,-r,h),(u,-w,z),(u,w,z),(x,r,h)],GL if x in (-1.26,.55) else paint)
        for s in (-1,1):
            g.face([(x,s*r,h),(u,s*w,z),(u,s*w,.31),(x,s*r,.31)],paint)
    for s in (-1,1):
        g.face([(-1.2,s*.88,1.02),(-.815,s*.781,1.431),(.512,s*.787,1.421),(1.064,s*.86,1.01)],'#25333a')
        g.box(-.156,s*.869,1.21,.077,.038,.438,INK)
        g.box(0,s*.88,.46,4.42,.032,.253,'#b6aaa2')
        for x in (-1.46,1.46):
            g.beam((x,.76*s,.352),(x,.964*s,.352),.348,'#252521',24)
            g.beam((x,.968*s,.352),(x,.989*s,.352),.205,STEEL,16)
            for k in range(8):
                a=k*tau/8
                g.beam((x,.993*s,.352),(x+.16*sin(a),.993*s,.352+.16*cos(a)),.017,'#74716a',6)
        for x in (-.93,0,.968):g.box(x,s*.878,.734,.016,.024,.46,'#715332')
        g.box(.93,s*.944,.975,.173,.266,.108,paint)
        g.box(s*2.15,0,.516,.12,1.62,.48,paint)
        g.box(2.215,s*.563,.681,.12,.427,.16,'#ecead8')
        g.box(-2.224,s*.678,.701,.105,.271,.218,'#a72a25')
    g.box(-.07,0,1.576,1,.343,.218,'#e9dfba')
    g.box(-.07,0,1.6,.872,.349,.142,'#48707c')
    g.text('出租汽车',-.07,-.181,1.587,.62,.121,'#eed595')
    g.box(2.224,0,.494,.08,.42,.16,'#33547b')

def camphor(g,stage):
    g.group('16 · 学院广场 · 香樟')
    with g.at(32,-22,.035):
        # Both 2016 and 2026 accounts mention seating, but differ on its arrangement.
        trees.tree(g,'square camphor',18.8,'park')
        g.cyl(0,0,.185,2.57,.37,'#72723f',40)
        g.cyl(0,0,.36,2.59,.134,'#8b7b6c',40)
        g.cyl(0,0,1,.42,2,'#c9c8b3',14,.38)
        for j in range(32 if OLD else 24):
            angle=tau*j/(32 if OLD else 24)
            if not OLD and j%6 in (0,1):continue
            with g.at(0,0,0,angle):
                for k in range(6):
                    r=2.73+k*.084
                    g.box(0,-r,.509,2*r*(.096 if OLD else .129),.075,.059,'#854e2f' if k%2 else '#996648')
                g.box(0,-2.96,.25,.078,.48,.49,INK)
def old_plaza(g,stage):
    if stage<2:return
    g.group('17 · 2017 · 西口临时宣传亭与菱格护栏')
    with g.at(15,-9.4,.036,-1.338):
        g.box(0,0,1.84,12.6,2.51,3.68,'#dbd8ce')
        g.box(0,-1.29,3.39,12.84,.27,.823,'#ebe7d9')
        g.text('无偿献血',3.62,-1.435,3.46,3.43,.48,'#993731')
        g.box(0,0,3.79,12.96,2.77,.131,'#c4bfb3')
        for i in range(-4,5):
            g.box(i*1.23,-1.297,2.31,1.051,.131,.682,'#626866')
            g.box(i*1.23,-1.399,2.31,.042,.04,.7,IVORY)
        for i in (-1,1):
            with g.at(4.2*i,-2.3):trees.bush(g,i,1.47)
    for x,y in [(10,-13),(26,-6),(23,-21),(44,-17),(47,-37),(57,-24)]:
        with g.at(x,y,.044,-1.18):lantern_post(g)
    with g.at(5,-14,.045,-1.46):
        for k in range(6):
            x=(k-2.5)*2.81
            g.box(x+1.39,0,.54,.126,.132,1.08,'#e8e6d9')
            for z in (.58,.926):g.box(x,0,z,2.82,.077,.061,'#faf8ee')
            for j in range(10):
                d=x-1.37+j*.274
                for s in (-1,1):g.beam((d,0,.75+s*.17),(d+.261,0,.75-s*.17),.019,'#fffbef',5)
        g.box(.51,-.097,.602,5.51,.041,.838,'#982b22')
        for j in range(20):g.box(-1.98+j*.249,-.134,.629,.145,.036,.137,'#dfb860')
    if stage>=3:
        # Southbound lane; outer body and wheel faces sit above the asphalt.
        with g.at(-13.05,-12.17,-.055,-1.744):taxi(g)
        for j in range(15):
            with g.at(7+j%4,1.65-j*1.25,.01,.4+j*.72):life.person(g,603+j)

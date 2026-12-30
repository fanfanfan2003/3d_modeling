"""Commercial façades. Local x follows the frontage and y points into the building."""
from math import *
from random import Random
import shops
from epoch import OLD
GL='#385466';LITE='#97b4bb';STEEL='#aeb2b4';IVORY='#d7d0bc';INK='#24282b';BRASS='#cda35b';RED='#8b2025'
def disk(g,x,y,z,r,c,deep=.06,n=32):
    g.beam((x,y,z),(x,y-deep,z),r,c,n)
def sign(g,s,x,y,z,w,h,base,letters):
    g.box(x,y,z,w,.27,h,base)
    g.text(s,x,y-.147,z,w*.86,h*.72,letters)
def arc(g,x,y,z,r,c,t=.1):
    for j in range(24):
        a=j*pi/24;b=a+pi/24
        g.beam((x+r*cos(a),y,z+r*sin(a)),(x+r*cos(b),y,z+r*sin(b)),t,c,8)
def gable(g,x,y,z,w,h,c):
    g.face([(x-w/2,y,z),(x+w/2,y,z),(x,y,z+h)],c)
    for s in [-1,1]:g.beam((x+s*w/2,y,z),(x,y,z+h),.23,c)
def panelled(g,w,h,n,d,c,glass,step=3.6):
    g.box(0,d/2,h/2,w,d,h,c)
    for x,y,a,l in [(w/2,d/2,pi/2,d),(-w/2,d/2,-pi/2,d),(0,d,pi,w)]:
        with g.at(x,y,0,a):
            for i in range(n):
                z=(i+.54)*h/n
                g.box(0,-.055,z,l*.94,.14,2.18,glass)
                g.box(0,-.15,z-.65,l*.95,.13,.075,STEEL)
            k=round(l/step)
            for j in range(k+1):
                g.box((j/k-.5)*l,-.14,h/2,.67 if j%3==0 else .15,.23,h,c)
            g.box(0,0,h,l,.6,.48,c)
    g.box(0,d*.5,h+.04,w-.46,d-.5,.081,'#827f78')
    for x in (-1,1):g.box(x*(w/2-.13),d/2,h+.38,.27,d,.82,c)
    g.box(0,d-.13,h+.38,w,.27,.82,c)
    for j in range(3):
        g.box((j-1)*4,d*.65,h+1.15,3.3,4.2,2.2,'#d4cdc1')
        for i in [-1,1]:
            g.cyl((j-1)*4,d*.65+i,h+2.34,.88,.28,'#414645',16)
def base(g,w,names,idx,stage):
    if OLD:names=[]
    nb=max(len(names),round(w/7.6))
    for i in range(nb):
        with g.at((i+.5-nb/2)*w/nb,-.08,.35):
            shops.shop(g,w/nb,names[i] if i<len(names) else '',idx*13+i,stage)
    for k in range(3):
        g.box(0,-.56-k*.32,.325-k*.12,w+.12,.94,.12,'#b9b4ad')
    g.box(0,-1.05,4.76,w+1,2.45,.22,'#454542')
    for j in range(nb*2+1):
        g.beam(((j/2/nb-.5)*w,-.15,5.8),((j/2/nb-.5)*w,-2.19,4.8),.038,STEEL)
def clock(g,stage):
    stone='#b8b4a5';dark='#4c4b45'
    g.box(0,0,24,10,10,48,IVORY)
    for j in range(4):
        with g.at(0,0,0,j*pi/2):
            for k in range(10):g.box(0,-5.04,10+k*2.72,10.02,.094,.048,stone)
            for z in (11,15,20,25,31,34):
                for x in (-2.9,0,2.9):g.box(x,-5.06,z,1.14,.18,.46,GL)
            for z,w,depth in [(36.8,10.6,.54),(37.6,11.6,.36),(38.5,11.3,.85),(39.15,11.8,.32),(47.6,11.5,.49)]:
                g.box(0,-5,z,w,w-9.7,depth,stone)
            for x in (-4.57,-3.99,3.99,4.57):
                g.cyl(x,-5.38,43.52,.218,8.1,stone)
                g.box(x,-5.42,47.15,.78,.81,.44,IVORY)
            gable(g,0,-5.57,47.5,11.36,2.2,stone)
            disk(g,0,-5.24,43.51,3.68,dark,.14,52)
            disk(g,0,-5.39,43.51,3.44,'#eee6d4',.135,52)
            for i,letter in enumerate(['XII','I','II','III','IV','V','VI','VII','VIII','IX','X','XI']):
                a=i*pi/6
                g.text(letter,2.71*sin(a),-5.531,43.51+2.71*cos(a),.3*len(letter),.69,INK)
            for a,l in ((-.94,1.92),(.71,2.47)):
                g.beam((0,-5.56,43.51),(l*sin(a),-5.56,43.51+l*cos(a)),.106,INK,8)
            for i in range(60):
                a=i*pi/30
                disk(g,3.14*sin(a),-5.53,43.51+3.14*cos(a),.056,INK,.03,5)
    g.cyl(0,0,48.57,7.15,3,'#69675c',4,.08)
def hualian(g,stage):
    # IMG-2017-01. Bow front, five high arches, paired columns and four clock dials.
    if not stage:
        g.box(0,21,17,58,42,34,IVORY);g.box(22,7,24,10,10,48,IVORY);return
    # The 2017 photograph sees the clock to the RIGHT of the arched bays
    # from across Hongqiao Road. Chamfer the western corner to face this approach.
    from shapely.geometry import Polygon
    from district import fill
    boundary=[(-29,0),(13.6,0),(29,26.7),(29,42),(-29,42),(-29,0)]
    fill(g,Polygon(boundary),.005,34,IVORY,'#898782')
    for j,(p,q) in enumerate(zip(boundary,boundary[1:])):
        l=dist(p,q)
        with g.at((p[0]+q[0])/2,(p[1]+q[1])/2,0,atan2(q[1]-p[1],q[0]-p[0])):
            for z in (31.5,33,34,34.6):
                g.box(0,0,z,l+.38,1.2,.34,'#b5af9e')
            if j==1: continue
            num=ceil(l/3.61)
            for k in range(num):
                x=((k+.5)/num-.5)*l
                for f in range(1,8):
                    g.box(x,-.11,3.63*f+3.16,l/num-.39,.25,2.36,GL)
                    g.box(x,-.26,3.63*f+3.16,.11,.12,2.37,STEEL)
            for i in range(17):g.box(0,-.032,5+i*1.59,l,.084,.046,'#aba596')
            if j==0:base(g,l,[],11,stage)
    with g.at(24,27):clock(g,stage)
    with g.at(20,11,0,pi/3):
        bow(g,stage)
    for i in range(3):
        g.cyl(i*5-2,10,36.32,2.08,4.61,'#9dacc0',24)
        for z in (34.9,37.5,38.64):g.cyl(i*5-2,10,z,2.19,.23,STEEL,24)
    g.cyl(7,12,41,.086,12,'#677375')
def bow(g,stage):
    base(g,33,[],36,stage)
    R=29
    for j in range(30):
        a=(j-14.5)*.042
        x=R*sin(a);y=23.3-R*cos(a)
        with g.at(x-2,y,0,a):
            for k in range(7):
                g.box(0,.03,6.42+3.02*k,1.259,.32,2.99,GL if j%6 else '#435e68')
            g.box(.6,-.18,15.4,.08,.18,21.38,'#283d45')
            g.box(0,0,29.24,1.34,.74,6.35,IVORY)
            for z in [5.3,26.0,31.8,32.4]:g.box(0,-.25,z,1.38,.84,.34,'#b3aca1')
    if OLD:
        sign(g,'IWC',-6.17,-6.11,2.86,5.2,1.09,'#ece6dc','#2a2320')
        sign(g,'Cartier',.14,-6.17,2.86,5.21,1.086,'#462d27','#efd1a4')
        disk(g,6.3,-6.12,2.71,.942,BRASS)
        disk(g,6.3,-6.22,2.71,.797,'#dedad1')
        for x in [-.42,.43]:g.beam((6.3,-6.33,2.71),(6.3+x,-6.33,3.12),.031,INK)
    else:
        sign(g,'苏宁易购  Pro',-.71,-6.41,5.66,19.57,2.07,'#303038','#ffcd36')
        sign(g,'星巴克',10.1,-6.13,2.96,3.98,.879,'#135746','#fffbf2')
    for i,ch in enumerate('華聯商厦'):g.text(ch,-2,-6.14,22.9-4.28*i,3.19,3.28,'#e6bb61')
    for i in range(-2,3):
        a=i*.182
        with g.at(-2+R*sin(a),23.3-R*cos(a),0,a):
            g.box(0,-.58,28.18,3.17,.32,3.49,GL)
            disk(g,0,-.51,29.64,1.59,GL,.26)
            arc(g,0,-.83,29.64,1.68,'#a79c85',.16)
            for s in [-1,1]:g.cyl(s*1.73,-.83,27.98,.15,3.51,IVORY)
    for s in (-1,1):
        for x in [16.15]:
            g.box(s*x,-.27,28.65,4.93,.65,4.44,'#847c73')
            disk(g,s*x,-.72,28.72,1.46,'#b7afa3')
        g.cyl(s*14.3,-.88,14.9,.62,23,IVORY,16)
        for z in (4.2,5.1,24.9,25.4):g.cyl(s*14.3,-.88,z,.85,.27,'#b9af9b',16)
    gable(g,-2,-6,32.43,17.5,3.38,'#c8bda8')
    disk(g,-2,-6.13,33.21,1.23,'#756e65')
    for i in range(5):
        x=(i-2)*6.4
        for k in range(4):
            g.box(x+(k-1.5)*1.52,-5.88,2.28,1.45,.056,3.78,GL)
            g.box(x+(k-1.5)*1.52+.56,-5.93,1.83,.032,.11,.78,BRASS)
        g.box(x,-5.89,4.49,6.45,2.49,.27,STEEL)
        g.cyl(x-3.14,-6.7,2.17,.22,4.35,IVORY)
def mall(g,w,d,n,name,idx,stage):
    h=n*4.23
    wall=['#cebfb2','#9c6660','#cdc8be','#dedcce','#d6ccc2'][idx]
    if not stage:g.box(0,d*.5,h/2,w,d,h,wall);return
    panelled(g,w,h,n,d,wall,GL)
    base(g,w,['周大福','周六福','莱绅通灵','','','','',''] if idx==1 else [],idx,stage)
    count=round(w/2)
    for i in range(count+1):g.box(w*(i/count-.5),-.11,h*.5+.5,.067,.19,h-.94,'#b7a59a' if idx!=1 else '#674544')
    for j in range(int(h/1.55)):g.box(0,-.11,j*1.55,w,.18,.062,'#746d65')
    if idx in (2,3):
        r=27 if idx==2 else 19
        for i in range(-20,20):
            a=(i+.5)*1.68/40
            with g.at(r*sin(a),r*(.668-cos(a)),0,a):
                g.box(0,.25,h*.5,r*.046,.74,h,LITE if idx==2 else '#48646a')
                g.box(0,-.12,(h+1)*.5,.078,.27,h+1,STEEL)
                for j in range(1,n+1):g.box(0,-.18,j*h/n,r*.05,.44,.32,STEEL)
                if i%3==0:g.box(0,-.165,h*.5,.061,.15,h,IVORY)
        if idx==2:
            sign(g,name,0,-9.67,h-3.6,17.8,3.91,'#d3cbc0','#9c322a')
            g.box(0,-6.1,5.3,37,11,.37,IVORY)
            for i in (-1,1):g.box(i*16,-8,2.66,.89,1.3,5.32,IVORY)
        else:
            g.box(0,-6.65,h*.5,8,1.4,h+1,'#d4d5d6')
            for i,c in enumerate(name):g.text(c,0,-7.39,h-3.05-i*3.46,2.87,3.01,'#806e51')
            for j in range(33):g.box(-3.79+j*.24,-7.36,h/2,.045,.075,h,STEEL)
            if OLD:return
            # Silver corner tower and fluted brass fascia visible from S1 exit 2.
            with g.at(w*.5-3,2,0,pi/4):
                g.box(0,-3,h*.5,11,3.5,h+2,'#d2d5d7')
                for j in range(15):g.box((j-7)*.74,-4.8,h*.5,.048,.096,h+2,STEEL)
                for k in range(14):g.box(0,-4.82,h-.97-2*k,11,.086,.047,'#6d7d7b')
                for k,ch in enumerate(name):g.text(ch,1,-4.9,h-2.54-4*k,2.78,2.96,'#785a2c')
                for j in range(88):g.box((j-44)*.22,-5.07,8.5,.159,.31,4.54,'#e5b94e' if j%3 else '#bc9233')
                g.box(0,-5.35,5.89,20,.44,2.78,'#46382b')
                g.text('服饰大卖场',0,-5.61,5.89,16,1.61,'#bf392a')
            sign(g,'服饰大卖场',0,-7.48,5.21,23,2.29,'#a7854f','#b8312b')
    else:
        for j in range(1,n):
            for s in (-1,1):g.box(s*w*.385,-.29,j*4.22+2,w*.18,.31,2.33,GL)
        g.box(0,-.44,h*.54,w*.449,.6,h*.48,'#433d3a')
        g.box(0,-.79,h*.54,w*.433,.13,h*.452,'#242932')
        sign(g,'sunshine' if OLD and idx==0 else name,0,-.26,h-1.62,min(w*.77,len(name)*3.25),2.71,wall,'#fff2d5')
        if idx==1 and not OLD:
            with g.at(-w/2,d*.5,0,-pi/2):
                g.box(0,-.52,h*.521,d*.568,.45,h*.486,'#523e34')
                g.box(0,-.82,h*.521,d*.554,.21,h*.46,'#242932')
                sign(g,name,0,-.59,h-2.1,27.8,3.72,wall,'#e7cc98')
                for j in range(13):
                    g.box((j-6)*3.83,-.64,2.33,3.54,.53,4.66,GL)
                    g.box((j-6)*3.83,-.96,2.33,.106,.13,4.66,STEEL)
                g.box(0,-1.41,4.77,d,2.46,.27,INK)
def jiyang(g,stage):
    if not stage:
        g.box(0,18,35,30,28,70,IVORY);return
    panelled(g,30,70,18,28,'#a89e89',GL)
    g.box(0,-.33,37,30,.8,65,'#677885')
    for x in [-14.5,-11,-9,-7,-5,-4,4,5,7,9,11,14.5]:
        g.box(x,-1.19,38,.73,1.4,65.6,'#d9d3c2')
    for j in range(18):
        g.box(0,-.8,j*3.84+1,30,.23,.63,'#899299')
    for x in (-8,-6,6,8):
        for j in (-1,0,1):g.box(x+j*.22,-1.32,38,.11,.32,63,'#f0eae2')
    g.box(0,-1.23,34,7.6,.72,57,'#28536e')
    disk(g,0,-1.66,62,3.82,INK,.34)
    arc(g,0,-2.01,62,3.9,IVORY,.49)
    for i in range(18):
        a=(i+.5)*pi/18
        g.box(3.89*cos(a),-2-3.89*sin(a),60,.87,.21,2.1,'#e2dfd2',a-pi/2)
    for j in range(31):
        z=2.2+(.53*(15-abs(15-j)))
        g.box(j-15,.9,70+z/2,1.02,2.48,z,IVORY)
    sign(g,'暨阳大厦',0,-2.05,47,7.41,2.21,'#3d5968',IVORY)
    base(g,30,['鲍师傅','','',''],55,stage)
def row(g,w,d,n,idx,stage):
    h=n*3.9
    if not stage:g.box(0,d/2,h/2,w,d,h,'#c4b89c');return
    panelled(g,w,h,n,d,'#dbd3ba',GL)
    base(g,w,{1:['安踏','','',''],2:['老庙黄金','','',''],4:['恩施烧饼','','','']}.get(idx,[]),25+idx,stage)
    for j in range(1,n):
        count=round(w/3.5)
        for i in range(count):
            x=((i+.5)/count-.5)*w
            z=2.08+j*3.9
            g.box(x,-.15,z,2.24,.32,1.98,GL)
            g.box(x,-.32,z,.069,.07,2.03,STEEL)
            g.box(x,-.38,z-1.06,2.67,.64,.13,'#eee9d6')
            if idx==4:
                disk(g,x,-.077,z+.62,1.121,GL,.21)
                arc(g,x,-.34,z+.62,1.2,IVORY)
            if stage>=2 and i%2==1:
                g.box(x,-.6,z-1.51,1.07,.59,.7,'#cac6ba')
                disk(g,x-.14,-.9,z-1.52,.29,'#727b7a',.035,14)
        g.box(0,0,z+1.81,w+.6,.94,.21,'#eee6d4')
    if idx==4:
        for t in range(-1,2):gable(g,t*w*.31,-.33,h,w*.31,2.1,'#918574')

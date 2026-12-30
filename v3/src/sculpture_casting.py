"""Visible raised hair, wrapped head covering and separate bronze utensils."""
from math import sin,cos,pi,tau,atan2
import numpy as np
from sculpture_rig import (unit,smooth,loft,line,bead,colors,B,DARK,SKIN,HAIR,HIGH,RIM,BUFF,
                           GOLD,Z,frame,grid,TROUSER)
from sculpture_poses import PICKUP, YOKE, POSES
from fudi_forms import bevel

def locks(g,c):
    head=c.head
    x,y,z=c.face.T
    if c.role=='挑夫':return
    if c.role=='童子':
        # Q03: a polished little forelock winding back over the crown.
        for i in range(-4,5):
            t=np.linspace(0,1,20)
            q=(head+(i*.004+.016*np.sin(t*2.3+i*.13))[:,None]*x+
               (.073+.019*np.sin(t*2.16))[:,None]*y+(.063-.063*t)[:,None]*z)
            line(g,q,.0052*np.sin(np.linspace(.05,2.93,20)),BUFF if i%2 else GOLD,6)
        return
    plait=c.role=='浣衣者'
    center=head+.026*y-.005*z
    rx,ry,rz=(.094,.101,.119) if plait else (.105,.111,.123)
    def surface(a,t,delta=0.):
        forward=np.cos(a)
        left=np.sin(a)
        border=(-.519+.856*forward-.19*np.abs(left) if plait else (-.235+.275*forward))
        elevation=border+t*(pi*.5-border)
        u=np.cos(elevation)
        wave=(.0018*np.cos(19*a+2*t)+.001*np.sin(13*a-2*t)) if plait else (
            .0025*np.cos(t*29+2*np.sin(2*a)+1.5*forward)+.006*np.cos(t*14-3*a)*np.sin(t*pi))
        k=wave+delta
        return (center+((rx+k)*left*u)[...,None]*x+((ry+k)*np.sin(elevation))[...,None]*y
                +((rz+k)*forward*u)[...,None]*z)
    a=np.arange(56)*tau/56
    t=np.linspace(0,.998,28)[:,None]
    pts=surface(a,t)
    loft(g,pts,HAIR if plait else B)
    if not plait:
        # Turban, folded low band over the occiput and a tucked tail.
        for j in range(3):
            q=surface(a,.042*j+.034*np.sin(a+.84),.003)
            line(g,q,.006 if j==0 else .003,RIM if j<2 else DARK,8,loop=True)
        for j in range(3):
            b=np.linspace(-1.4,1.67,32)
            q=surface(b,.14+.062*j+.095*np.sin(b-.3),.004)
            line(g,q,.0054*np.sin(np.linspace(.01,3.13,len(b))),HIGH,8)
        q=surface(-.18,.184,.001)
        bead(g,q,(.033,.021,.016),RIM,c.face)
        return
    # Long hair combed into a low tie. The swept relief merges at the nape.
    knot=head-.105*y-.084*z
    for sign in (-1,1):
        for i in range(8):
            num=37
            u=np.linspace(0,1,num)
            t=.027+.078*i+.075*np.sin(u*6.37+.37*i)+.12*u
            a=sign*(.032+u*pi)
            q=surface(a,t,.003)
            w=np.clip((u-.63)/.37,0,1)**1.8
            q=q*(1-w[:,None])+w[:,None]*knot
            line(g,q,(.0036+.0027*np.sin(u*np.pi))*np.minimum(1.,u*22),RIM if i%4 else B,7)
    bead(g,knot,(.042,.036,.033),HIGH,c.face)
    q=smooth([knot,(1.269,1.112,1.226),(1.342,1.166,1.138),(1.438,1.234,.969),
              (1.493,1.264,.81),(1.532,1.261,.702),(1.548,1.251,.656)],102)
    u=np.linspace(0,1,len(q))
    spine=unit(np.gradient(q,axis=0))
    normal=unit(np.cross(spine,c.left))
    side=np.cross(normal,spine)
    for j in range(3):
        angle=tau*(u*6.3+j/3)
        a=.017*np.cos(angle)
        b=.0095*np.sin(2*angle)
        path=q+(a[:,None]*side+b[:,None]*normal)*(1-u[:,None]*.48)
        line(g,path,.0158-.006*u,HIGH if j!=1 else RIM,10)
        line(g,path+normal*(.009-.004*u)[:,None],.0028,BUFF if j==1 else B,6)
    for u in [3,4,96,97]:
        t=np.arange(25)*tau/25
        p=q[u]+(.031 if u<5 else .018)*(np.sin(t[:,None])*normal[u]+np.cos(t[:,None])*side[u])
        line(g,p,.0034,RIM,6,loop=True)
    for i in range(-3,4):
        p=q[-1]+c.left*.0046*i
        line(g,[p,p-.037*Z+.003*c.left*i,p-.068*Z-.008*c.front],np.array([.005,.005,.002]),HAIR,7)

def yoke(g):
    # Behind the back: broad flat pole, subtly arched in both directions.
    upper=(-1.982,-1.434,1.471)
    lower=(-2.324,-2.149,.393)
    pole=smooth([upper,(-2.082,-1.548,1.293),(-2.147,-1.696,1.111),
                 (-2.163,-1.833,.957),(-2.172,-1.912,.873),YOKE,lower],67)
    p=unit(np.gradient(pole,axis=0))
    wide=unit(np.cross(p,[1,0,0]))
    short=np.cross(p,wide)
    t=np.arange(20)*tau/20
    z=np.sin(t)
    s=np.cos(t)
    w=.026*(1.-.29*np.sin(np.linspace(0,2.52,len(pole)))**2)
    side=w[:,None]*np.sign(s)*abs(s)**.56
    flat=.0138*np.sign(z)*abs(z)**.568
    gridpts=pole[:,None,:]+side[...,None]*wide[:,None,:]+flat[:,None]*short[:,None,:]
    loft(g,gridpts,B,cap=True)
    line(g,gridpts[:,1],.0019,HIGH,6)
    for i in (0,-1):
        axes=np.column_stack((wide[i],short[i],p[i]))
        bead(g,pole[i],(.026,.015,.021),RIM,axes)
        for j in (1,2):
            q=gridpts[j if i==0 else -1-j]
            line(g,q,.0023,BUFF if i==0 else RIM,6,loop=True)
    # Eight-millimetre strands twist into the diagonal rope across the chest.
    path=[upper,(-2.167,-1.453,1.385),(-2.32,-1.476,1.323),
          (-2.382,-1.492,1.288),(-2.453,-1.536,1.19),
          (-2.451,-1.602,1.041),(-2.41,-1.67,.897),
          (-2.393,-1.755,.827),(-2.337,-1.915,.66),lower]
    cord(g,path,.0072,37,228)
    # Short tied bight below the centre fastening.
    line(g,[(-2.451,-1.603,1.048),(-2.437,-1.603,.977),(-2.414,-1.642,.922),
            (-2.432,-1.616,.903),(-2.438,-1.599,.933),(-2.438,-1.607,.982)],
          .0052,B,7,count=25)

def cord(g,path,r,turns,count):
    q=smooth(path,count)
    normal=unit(np.gradient(q,axis=0))
    x=unit(np.cross(normal,[0,1,0]))
    y=np.cross(normal,x)
    for i in range(3):
        a=tau*(np.linspace(0,turns,len(q))+i/3)
        offset=(np.cos(a[:,None])*x+np.sin(a[:,None])*y)*r*.694
        line(g,q+offset,r*.77,(RIM,B,HIGH)[i],6)

def bucket(g,x,y,z,r,h,handle,axis,held=False):
    theta=np.arange(80)*tau/80
    A=np.array([cos(axis),sin(axis),0])
    N=np.cross(Z,A)
    center=np.array([x,y,z])
    def ring(t,radius,lobe=0):
        size=r*(radius+lobe*np.cos(16*theta))
        return center+h*t*Z+size[:,None]*(np.cos(theta[:,None])*A+np.sin(theta[:,None])*N)
    p=[ring(*v) for v in [(0,.813),(.012,.834),(.033,.838),(.356,.898,.003),
                             (.841,.982,.003),(.961,.993),(1.,1.),(1.004,.98),
                             (1.003,.91),(.993,.899),(.926,.888),(.06,.744)]]
    loft(g,p,'bronze:#493d36',cap=True)
    # Separate staves and three thin binding hoops.
    for j in range(16):
        line(g,[row[j*5] for row in p[2:6]],.0016,B,6)
    for k in [.057,.48,.955]:
        a=.832+.169*k
        loop=[ring(k+e,a+m) for e,m in [(-.016,-.003),(-.012,.014),(-.008,.018),
                                        (.008,.019),(.012,.017),(.013,-.001)]]
        loft(g,loop,RIM)
        line(g,loop[2],.0013,HIGH,5,loop=True)
    # Top casts the dark surface, slightly rippled, not a transparent liquid.
    rows=[ring(.877,.884*(1-i/17))+.0014*Z*np.sin(theta[:,None]*4+i) for i in range(17)]
    loft(g,rows,RIM,cap=False)
    g.face(rows[-1],RIM)
    if handle is None:return
    for s in (-1,1):
        def tip(t):
            return center+s*A*r*(.893-.171*t)+Z*(h*.91+(handle-.91*h)*t)
        q=[tip(t) for t in (0,.033,.114,.47,.91,.98,1.)]
        t=np.arange(20)*tau/20
        points=[]
        for j,o in enumerate(q):
            u=.023 if j!=0 else .03
            v=[.038,.038,.036,.029,.032,.031,.028][j]
            points.append(o+u*(np.sign(np.cos(t))*abs(np.cos(t))**.52)[:,None]*A+
                          v*(np.sign(np.sin(t))*abs(np.sin(t))**.57)[:,None]*N)
        loft(g,points,B,cap=True)
        bead(g,q[-1],(.029,.025,.034),RIM)
        p=q[-1]+s*.024*A
        g.beam(p,p+s*.009*A,.014,HIGH,16)
        bead(g,p+s*.01*A,.011,B)
    q=[center+A*r*t+Z*(handle+(.002 if held else .013)*(1-t*t)) for t in
       [-.78,-.75,-.653,-.57,-.417,-.352,-.293,-.116,.042,.216,.336,.49,.595,.731,.762]]
    line(g,q,[.017,.017,.016,.017,.018,.019,.02,.02,.02,.02,.018,.017,.017,.017,.016],
         RIM if held else GOLD,16)
    for t in [-.584,.583]:
        p=center+A*r*t+Z*(handle+(.0015 if held else .008))
        g.beam(p-.006*A,p+.006*A,.019,HIGH,16)

def scene_objects(g):
    g.group('F3 · 古泉 · 木桶与扁担 · 圆雕')
    bucket(g,*PICKUP[:2],.026,.19,.349,PICKUP[2]-.026,atan2(.989,-.147),True)
    yoke(g)
    g.group('F3 · 古泉 · 汲水桶和短绳 · 圆雕')
    bucket(g,-.992,-.788,.136,.227,.376,.747,pi*.5)
    # Short free section between the hands. Neither photo shows a complete
    # descent into a specific well, so no hidden continuation is drawn.
    left,right=POSES[1].hands
    a,b=np.array(left.pivot),np.array(right.pivot)
    u,v=.04*unit(left.axis),.04*unit(right.axis)
    cord(g,[a+u,a,a-u,(a+b)/2-.033*Z,b-v,b,b+v],.0077,9,69)
    g.group('F3 · 古泉 · 浣衣盆 · 圆雕')
    bucket(g,.963,1.021,.136,.319,.224,None,-.64)
    g.group('F3 · 古泉 · 矮凳和搓衣板')
    with g.at(1.377,1.218,.1335,-.796):
        bevel(g,0,0,.153,.37,.295,.305,.012,TROUSER)
        bevel(g,0,0,.303,.396,.324,.047,.008,B)
    with g.at(.930,1.024,.331,-.752):
        bevel(g,0,0,.021,.212,.316,.042,.005,RIM)
        for i in range(10):
            t=i*.025-.113
            bevel(g,0,t,.043,.196,.014,.009,.003,HIGH)
    g.group('F3 · 古泉 · 浸湿的衣料 · 圆雕')
    p=np.linspace(-.084,.077,19)[:,None]
    t=np.arange(36)*tau/36
    q=np.array([.929,1.015,.399])
    r=.040+.009*np.cos(6*t+23*p)+.006*np.cos(63*p+1.3*np.cos(t*4))
    pts=q+p[...,None]*[.707,-.707,.0]+r[...,None]*(np.cos(t[:,None])*[.707,.707,0]+np.sin(t[:,None])*Z)
    loft(g,pts,B,cap=True)

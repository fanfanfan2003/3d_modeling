"""Two-wheelers in the edges of the E17 frame.

The front left violet rain hood, yellow runabout and step-throughs are
visible, but their hidden portion, number, wheelbase and poses are estimates.
"""
from math import tau,cos,sin
import numpy as np
from traffic_forms import X,Y,Z,AL,CHROME,TRIM,DARK,SHADOW,bead,line,ring,rounded,sheet

TIRES='rubber:#302e2c'
SEAT='leather:#302b2a'
SPOKE='steel:#aba79f'
VIOLET='fabric:#6b3d7d'
PIPE='metal:#68566b'
# ID, centre, heading, local level, finish, canopy
CYCLES=[
    ('紫篷',-19.421,4.247,-1.577,-.063,'auto:#765758',True),
    ('甲',4.371,-31.079,2.264,.0297,'auto:#c4ac38',False),
    ('乙',4.531,-32.227,2.702,.0297,'auto:#aa6459',False),
    ('丙',4.154,-33.572,2.178,.0297,'auto:#a8a9a2',False),
    ('丁',4.411,-34.895,2.783,.0297,'auto:#326861',False),
    ('戊',4.334,-36.147,2.426,.0297,'auto:#aaab97',False),
]


def wheel(g,x,tone,back):
    hub=np.array([x,0,.239])
    ring(g,hub,X,Z,.206,.033,TIRES,48,10)
    for s in (-1,1):
        ring(g,hub+s*.013*Y,X,Z,.179,.008,AL,40,6)
        ring(g,hub+s*.025*Y,X,Z,.201,.0034,TRIM,40,6)
    g.beam(hub-.056*Y,hub+.056*Y,.079 if back else .039,AL,22)
    for i in range(18):
        a=tau*i/18
        g.beam(hub+Y*(.026 if i%2 else -.024),hub+.178*(X*cos(a)+Z*sin(a)),.0022,SPOKE,4)
    if not back:
        ring(g,hub+.053*Y,X,Z,.076,.011,AL,28,8)
    t=np.linspace(.236 if back else .804,3.01,22)
    p=hub+.271*(np.cos(t[:,None])*X+np.sin(t[:,None])*Z)
    sheet(g,[p-.05*Y-.022*Z,p-.047*Y,p+.047*Y,p+.05*Y-.022*Z],tone)
    line(g,p-.05*Y-.022*Z,.0042,TRIM,6)
    line(g,p+.05*Y-.022*Z,.0042,TRIM,6)


def scooter(g,tone,k):
    for x in (-.544,.544):wheel(g,x,tone,x<0)
    for side in (-1,1):
        g.beam((-.544,.062*side,.239),(-.153,.09*side,.278),.029,DARK)
        g.beam((.544,.061*side,.239),(.413,.066*side,.681),.018,SPOKE)
        g.beam((.521,.061*side,.317),(.423,.066*side,.659),.026,DARK)
        g.beam((-.07,0,.202),(-.174,side*.127,.011),.012,DARK)
        g.beam((-.195,side*.127,.008),(-.153,side*.127,.008),.008,DARK)
        line(g,[(-.212,.094*side,.282),(-.229,.164*side,.509),(-.378,.164*side,.69)],
             .017,SPOKE,6)
        g.beam((-.544,.056*side,.239),(-.544,.092*side,.239),.017,DARK,8)
    rounded(g,(-.028,0,.222),(.69,.336,.119),.044,tone)
    rounded(g,(.036,0,.286),(.47,.326,.018),.007,DARK)
    for j in range(7):
        g.box(.042,.034*(j-3),.297,.409,.014,.006,'rubber:#575553')
    rounded(g,(-.341,0,.467),(.382,.304,.354),.064,tone)
    rounded(g,(-.359,0,.625),(.39,.31,.042),.027,DARK)
    rounded(g,(-.404,0,.705),(.558,.297,.133),.054,SEAT,6)
    rounded(g,(-.654,0,.599),(.203,.231,.11),.03,tone)
    rounded(g,(-.751,0,.609),(.023,.174,.056),.011,'plastic:#a82d22')
    if k in (1,4):
        rounded(g,(-.664,0,.859),(.303,.309,.214),.046,SEAT,5)
        rounded(g,(-.664,0,.973),(.332,.326,.034),.011,tone)
    g.beam((.27,0,.238),(.453,0,.618),.053,tone,12)
    g.beam((.453,0,.61),(.341,0,1.014),.023,AL,12)
    line(g,[(.364,-.31,1.062),(.348,-.179,1.05),(.341,-.058,1.006),
            (.341,.062,1.006),(.348,.179,1.05),(.364,.31,1.062)],.014,SPOKE,8)
    for s in (-1,1):
        g.beam((.349,s*.197,1.051),(.364,s*.307,1.062),.022,TRIM,12)
        line(g,[(.352,s*.173,1.044),(.406,s*.217,1.143),(.418,s*.282,1.178)],.005,AL)
        bead(g,[.422,s*.292,1.181],[.021,.048,.031],DARK)
        bead(g,[.412,s*.292,1.181],[.016,.044,.028],CHROME)
        line(g,[(.381,s*.154,1.051),(.411,s*.193,.881),(.417,s*.067,.761),
                (.52,s*.044,.281)],.0031,TRIM,5)
    rounded(g,(.402,0,.956),(.149,.239,.141),.041,tone)
    bead(g,[.472,0,.954],[.026,.094,.055],'opal:#aca79a')
    g.box(.546,0,.63,.245,.284,.021,SHADOW)
    for z,a,b in [(.631,.245,.284),(.841,.29,.347)]:
        p=[(.546+i*a/2,j*b/2,z) for i,j in [(-1,-1),(-1,1),(1,1),(1,-1)]]
        line(g,p,.007,SHADOW,5,loop=True)
    for side in (-1,1):
        for t in np.linspace(-.5,.5,10):
            g.beam((.546+t*.245,.142*side,.63),(.546+t*.29,.1735*side,.841),.002,SHADOW,4)
            g.beam((.546+.1225*side,.284*t,.63),(.546+.145*side,.347*t,.841),.002,SHADOW,4)


def rain(g):
    # The rider is not visible in E17. A tensioned double hoop supports
    # the sheet. Cloth wrinkles follow the seams and frame rather than noise.
    for x in (-.553,.51):
        for s in (-1,1):
            g.beam((x,s*.133,.525),(x,s*.279,1.073),.016,PIPE,10)
            g.beam((x,s*.279,1.073),(x,s*.339,1.694),.014,SPOKE,10)
            g.beam((x,s*.297,1.25),(x,s*.326,1.573),.021,TRIM,10)
        line(g,[(x,u*.419,1.692+.103*(1-u*u)) for u in np.linspace(-1,1,29)],.015,PIPE,8)
    u=np.linspace(-1,1,75);v=np.linspace(-1,1,45)
    def fabric(a,b):
        z=1.694+.104*(1-b*b)+.019*(1-a*a)+.008*sin(13*a+9*b)+.005*cos(23*b-11*a)
        return [.774*a*(1.-.036*b*b),.426*b*(1.-.102*a*a),z]
    top=np.array([[fabric(a,b) for b in v] for a in u])
    sheet(g,top,VIOLET)
    for x in [-.55,.51]:
        line(g,[(x,.426*b,fabric(x/.786,b)[2]+.005) for b in v],.0038,'fabric:#996688',5)
    for i,q in enumerate([top[0],top[-1],top[:,0],top[:,-1]]):
        t=np.linspace(-1,1,len(q))
        hem=[]
        for b in np.linspace(0,1,14):
            pts=q.copy()
            pts[:,2]-=b*(.114+.018*np.sin(9*t)+.027*np.sin(3*t+1.3*i))
            pts[:,i//2]+=(1 if i%2 else -1)*b*(.011*np.cos(34*t+3*b)+.016*np.sin(11*t))
            hem.append(pts)
        sheet(g,hem,VIOLET,reverse=i in (0,3))
        for line_ in (q,hem[-1]):
            line(g,line_,.0051,'fabric:#543155',5)
        for k in [len(q)//5,3*len(q)//5]:
            bead(g,hem[3][k],[.012,.013,.007],'metal:#c9ad72',10)


def build(g):
    for i,(label,x,y,a,z,c,canopy) in enumerate(CYCLES):
        g.group('W3 · 两轮 · '+label)
        with g.at(x,y,z,a):
            scooter(g,c,i)
            if canopy:rain(g)

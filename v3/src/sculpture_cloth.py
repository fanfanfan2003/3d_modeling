"""Cast fabric. Parametric garment sections with asymmetric tension folds.
The piping, overlapping edges and rolled hems are physical ridges, not decals.
"""
from math import pi, tau
import numpy as np
from scipy.interpolate import PchipInterpolator, CubicSpline
from sculpture_rig import (loft, line, bead, colors, unit, frame, Z, B, SKIN, HIGH, RIM,
                           GOLD, DARK, TROUSER, BUFF)

def band(t,center,r):
    return np.exp(-((t-center)/r)**2)

def ripple(x):
    return np.cos(x)+.39*np.cos(x*2-.44)+.17*np.cos(x*3-.08)

def jacket(g,c):
    woman=c.role=='浣衣者'
    carrier=c.role=='挑夫'
    child=c.role=='童子'
    k=c.scale
    L,F,U=c.left,c.front,c.up
    hip=c.H.mean(0)
    s=c.S.mean(0)
    w=np.linalg.norm(c.S[0]-c.S[1])/2
    length=np.linalg.norm(c.spine)
    # Vertical parameter from hip to shoulder. Front and back have different
    # fullness. Raised seams taper into a V-neck; the waist carries the folds.
    wm=.16*k if woman else .178*k
    bottom=-.085 if child else (-.194 if woman else (-.162 if carrier else -.07))
    top=1.19
    tt=np.array([bottom,0,.22,.43,.73,.92,1.,1.065,1.119,1.16,top])
    radial=np.array([(wm*1.19,.133*k,.136*k),(wm*1.18,.121*k,.138*k),
                     (wm*1.03,.124*k,.122*k),(wm,.123*k,.12*k),
                     (w*.894,.145*k,.131*k),(w*.946,.125*k,.115*k),
                     (w*.965,.105*k,.104*k),(w*.913,.092*k,.097*k),
                     (w*.857,.079*k,.077*k),(w*.705,.069*k,.063*k),
                     (.076*k,.061*k,.054*k)])
    profile=PchipInterpolator(tt,radial)
    def gap(t):
        neck=np.clip((t-(.781 if carrier else .875))/.333,0,1)
        return .012+(.14 if carrier else .04)*band(t,bottom,.086)+(.59 if carrier else .411)*neck
    def surface(t,a,offset=0.):
        t,a=np.broadcast_arrays(np.asarray(t),np.asarray(a))
        side=np.sin(a)
        normal=np.cos(a)
        x,p,b=np.moveaxis(profile(t),-1,0)
        d=np.where(normal>0,p,b)
        # Compression folds under the arms and in front of the flexed hip.
        sidefold=.0075*ripple(32*t+4.5*np.cos(a+.13)+.8*np.sin(4*a))*band(t,.28,.35)*side**4
        stress=.0042*ripple(14*a+2.33*t+.43*np.sin(5*t+1.5*a))*band(t,.38,.64)
        wrinkle=.0064*ripple(42*t+6*np.sin(a*1.6-3*t))*band(t,.074,.18)*np.clip(normal+.4,0.,1.)
        gathers=.0037*ripple(a*24-1.3*t)*band(t,.48,.41)
        dr=(sidefold+stress+wrinkle+gathers)*k+offset
        if c.role=='汲水者':
            # Raised spine in the bent pose. The broad back fold on Q03
            # slopes diagonally above the right waist.
            dr+=.059*band(t,.72,.32)*np.clip(-normal,0,1)**1.65
            dr+=.0042*ripple(a*13+1.9*t)*band(t,.527,.368)*np.clip(-normal,0,1)

        lift=(.012*np.sin(2*a+.61)+.007*np.sin(5*a))*k*band(t,bottom,.15)
        shift=(-.023*k*np.sin(pi*np.maximum(t,0.)) if not woman else -.015*k*np.sin(t*pi))
        return (hip+t[...,None]*c.spine+(side*(x+dr))[...,None]*L+
                (normal*(d+dr)+shift)[...,None]*F+lift[...,None]*U)
    levels=np.linspace(bottom,top,76)
    cuts=gap(levels)[:,None]
    angle=cuts+(tau-2*cuts)*np.linspace(0,1,83)
    pts=surface(levels[:,None],angle)
    loft(g,pts,B,False)
    # Burnish the two raised shoulders, the back and selected fold ridges.
    u=levels[:,None]
    if c.role=='汲水者':
        rub=.73*band(u,.68,.343)*band(angle,pi+.076,.393)
    else:
        rub=.36*band(u,1.081,.115)*(1.-.55*np.cos(angle))
    colors(g,rub,B,'bronze:#89796b')

    for i in (0,-1):
        line(g,pts[:,i],.0055*k,RIM,8)
    line(g,pts[0],.004*k,RIM)
    line(g,pts[-1],.004*k,RIM)
    # Narrow turn-under along both edges and the partly open lower hem.
    for sgn in (1,-1):
        a=gap(levels)*sgn
        inner=surface(levels,a,-.022*k)
        outer=surface(levels,a)
        loft(g,[inner,outer],B,False)
        line(g,surface(levels,a+sgn*.069,.002*k),.0016*k,RIM,5)
    loft(g,[pts[0],surface(bottom,angle[0],-.032*k)],B,False)
    # Deltoid seam arcing over the top of each sleeveless jacket.
    for sign in (-1,1):
        th=np.linspace(0,tau,54,endpoint=False)
        pos=sign*(pi*.5+.61*np.sin(th))
        ht=.925+.202*np.cos(th)
        line(g,surface(ht,pos,.003*k),.0045*k,RIM,8,loop=True)
        if not woman:line(g,surface(ht,pos-sign*.033*np.sin(th),.002*k),.0017*k,HIGH,6,loop=True)
        # A seam from armpit to side vent.
        t=np.linspace(bottom,.723,28)
        line(g,surface(t,sign*pi*.5+.031*np.sin(t*8),.002*k),.0026*k,RIM,6)
    # Raised horizontal frog closures as seen on the carrier's chest.
    for t in ([.123,.37,.619,.781] if carrier else [.26,.5,.74,.86]):
        q=surface(t,0,.004*k)
        line(g,[q-.047*k*L,q-.019*k*L+.002*F,q+.004*F,q+.035*k*L],
             .0046*k,HIGH,7,count=11)
        bead(g,q+.009*k*L+.005*k*F,(.008*k,.008*k,.007*k),RIM,c.body,10)
    if woman or child:
        t=.298 if woman else .018
        size=.055 if woman else .022
        a=np.arange(76)*tau/76
        rows=[]
        for r,u in [(-.5,0.),(-.51,.007),(-.45,.009),(-.28,.009),(.17,.007),(.47,.01),(.5,.008),(.5,0.)]:
            rows.append(surface(t+size*r/length+.018*np.sin(a+.31),a,u*k))
        loft(g,rows,TROUSER)
        for row in (rows[2],rows[-2]):line(g,row,.0027*k,HIGH,6,loop=True)
        if woman:
            q=surface(t+.01,-.71,.018)
            bead(g,q,(.027,.015,.022),RIM,c.body)
            for j in (-1,1):
                p=surface(np.linspace(t,-.013,21),np.linspace(-.71,-.87+j*.2,21),.01*k)
                line(g,p,.007,B,8)

def path_axes(points,side):
    axis=unit(np.gradient(points,axis=0))
    X=unit(np.cross(axis,side))
    Y=np.cross(axis,X)
    return X,Y

def leg(g,c,i):
    woman=c.role=='浣衣者'
    child=c.role=='童子'
    carrier=c.role=='挑夫'
    lift=c.role=='汲水者'
    k=c.scale
    H,K,A=c.H[i],c.K[i],c.F[i]
    # Hem positions differ substantially on each figure.
    hem=1.607 if lift else (1.615 if woman else (1.614 if child else 1.456))
    nodes=np.array([-.165,0,.433,.764,.923,1.,1.102,1.255,hem-.055,hem])
    rad=np.array([(.087,.097),(.121,.105),(.118,.108),(.104,.097),(.099,.092),
                  (.094,.088),(.095,.084),(.09,.085),(.086,.081),(.076,.079)])
    if woman:
        rad[:5]*=1.103
        rad[-4:]+=np.array([.008,.008])
    if child:rad*=1.08
    if carrier:rad[-2:]*=1.024
    def center(t):
        t=np.asarray(t)[:,None]
        bend=np.sqrt((t-1)**2+.023)
        return H+(t-(t-1+bend)/2)*(K-H)+(t-1+bend)/2*(A-K)
    prof=PchipInterpolator(nodes,rad*k)
    def pants(t,offset=0.,angle_count=50):
        theta=np.arange(angle_count)*tau/angle_count
        p=center(t)
        X,Y=path_axes(p,c.left)
        rad=prof(t)
        t=t[:,None]
        rr=np.sin(4.7*t+theta*2.+i*1.7)
        # Long vertical pulls, curved knee tension lines, pressed pleats.
        vertical=.0044*ripple(theta*9+rr*1.92+1.5*t)+.0028*np.sin(theta*14-rr)
        knee=.0064*ripple(34*(t-.934)+.88*np.cos(theta*2)+np.sin(theta+.4)*2.73)*band(t,1.05,.24)
        thigh=.0051*ripple(t*19+np.sin(theta+.971)*4.8+rr)*band(t,.398,.34)
        low=.0049*ripple(t*21+rr*2+i*.7)*band(t,hem,.15)
        if woman:
            thigh+=.0056*ripple(t*43+1.4*np.sin(2.5*theta))*band(t,.47,.235)
        dr=(vertical+knee+thigh+low)*k+np.asarray(offset)[...,None]
        u=(rad[:,0,None]+dr)*np.cos(theta)
        v=(rad[:,1,None]+dr)*np.sin(theta)
        return p[:,None,:]+X[:,None,:]*u[...,None]+Y[:,None,:]*v[...,None]
    t=np.linspace(-.165,hem,72)
    body=pants(t)
    loft(g,body,TROUSER)
    angles=np.arange(body.shape[1])*tau/body.shape[1]
    if carrier and i==0:
        # The foreground thigh is heavily polished. Lower creases stay dark.
        wear=band(t[:,None],.735,.322)*band(np.sin((angles+.112)/2),0,.365)
        tint='bronze:#baafa5'
    elif woman:
        wear=.71*band(t[:,None],.675,.318)*band(np.sin((angles+.047)/2),0,.62)
        tint='bronze:#908070'
    else:
        wear=.307*band(t[:,None],.61,.418)*band(np.sin((angles+.24)/2),0,.723)
        tint='bronze:#927867'
    colors(g,wear,TROUSER,tint,.525)
    g.face(body[0][::-1],TROUSER)
    g.face(body[-1],TROUSER)

    line(g,body[:,[38,12][i]],.0026*k,RIM,6)
    line(g,body[-1],.004*k,RIM,7,loop=True)
    if lift:
        t=np.array([hem-.185,hem-.184,hem-.17,hem-.145,hem-.108,hem-.091,
                    hem-.053,hem-.024,hem-.015,hem-.01,hem+.006])
        offsets=k*np.array([-.002,.006,.013,.013,.01,.015,.009,.012,.014,.008,-.01])
        rolled=pants(t,offsets)
        loft(g,rolled,B)
        line(g,rolled[2],.0031*k,HIGH,6,loop=True)
        line(g,rolled[-3],.0028*k,RIM,6,loop=True)
    # Cuff underside visible from a low angle.
    edge=body[-1]
    mid=edge.mean(0)
    loft(g,[edge,mid+(edge-mid)*.65,mid+(edge-mid)*.402],B)
    if lift or carrier:
        u=np.array([.28,.42,.51,.59,.675,.811,.897,.96,1.033,1.085])
        p=K+u[:,None]*(A-K)
        X,Y=path_axes(p,c.left)
        t=np.arange(27)*tau/27
        r=np.array([.075,.069,.064,.059,.054,.046,.044,.047,.046,.04])
        q=(r*k)[:,None]*(1+.056*np.sin(t*3+.3)+.018*np.sin(9*t-2*u[:,None]))
        loft(g,p[:,None,:]+q[...,None]*(np.cos(t[:,None])*X[:,None,:]+.89*np.sin(t[:,None])*Y[:,None,:]),SKIN)
        shoe(g,c,i,.026 if carrier else .136)

def shoe(g,c,i,floor):
    o=c.F[i].copy()
    o[2]=floor
    l,u,f=frame([*c.pose.toes[i],0]).T
    t=np.arange(51)*tau/51
    x=np.cos(t)
    y=np.sin(t)
    k=c.scale
    # Slightly asymmetric forefoot, a pinched instep, raised toe and heel cup.
    def contour(z,sx,sy,cx,arch=0):
        xx=sx*np.sign(x)*abs(x)**.83
        yy=sy*np.sign(y)*abs(y)**.92
        yy*=1+.115*x-.181*band(x,-.3,.34)
        yy+=(1 if i else -1)*.01*band(x,.882,.268)
        zz=z+.006*band(x,.94,.25)+arch*(1-x)*.5
        return o+k*((xx+cx)[:,None]*f+yy[:,None]*l+zz[:,None]*u)
    sole=[contour(*data) for data in [
          (0,.133,.051,.067),(.003,.138,.055,.067),(.007,.139,.056,.067),
          (.017,.137,.054,.067),(.02,.139,.056,.067),(.026,.135,.053,.067)]]
    loft(g,sole,DARK,cap=True)
    line(g,sole[4],.0028*k,HIGH,6,loop=True)
    top=[contour(*d) for d in [
            (.022,.134,.052,.067),(.032,.138,.055,.064,.001),
            (.046,.138,.055,.063,.012),(.057,.132,.054,.06,.019),
            (.065,.117,.052,.049,.025),(.072,.094,.05,.034,.036),
            (.081,.079,.048,.021,.039),(.095,.065,.047,.009,.033),
            (.109,.051,.045,.004,.023),(.109,.041,.035,.003,.021)]]
    loft(g,top,B)
    line(g,top[-2],.003*k,RIM,7,loop=True)
    pts=[]
    for j in range(14):
        a=top[min(j//2+2,8)]
        f=(j*.5)%1
        q=a[(47-j)%51]*(1-f)+a[(46-j)%51]*f
        pts.append(q)
    line(g,pts,.0017*k,HIGH,6)
    # The curved vamp seam over the toe is visible in W and Q03.
    ring=[]
    for j in range(21):
        x=j-10
        ring.append(top[3+(abs(x)<9)+(abs(x)<7)][x%51])
    line(g,ring,.0017*k,RIM,6)

def sleeves(g,c,i):
    S,E,W=c.S[i],c.E[i],c.wrists[i]
    k=c.scale
    t=np.linspace(-.073,1.283,39)
    bump=np.sqrt((t-1)**2+.015)
    p=S+(t-(t-1+bump)[:,None].ravel()/2)[:,None]*(E-S)+(t-1+bump)[:,None]/2*(W-E)
    X,Y=path_axes(p,c.left)
    angle=np.arange(35)*tau/35
    rad=PchipInterpolator([-.073,.05,.24,.618,1.,1.074,1.283],[.07,.085,.083,.075,.073,.069,.064])(t)
    dr=.005*ripple(angle*7+t[:,None]*3.15)+.006*ripple(t[:,None]*28+np.cos(angle)*1.3)*band(t[:,None],1.177,.198)
    rows=p[:,None,:]+(rad[:,None]+dr)[...,None]*(X[:,None,:]*np.cos(angle[:,None])+Y[:,None,:]*np.sin(angle[:,None]))
    loft(g,rows,B,cap=True)
    bead(g,S,(.08,.079,.079),B,c.body,20)
    for j in [-1,-3,-5]:
        line(g,rows[j],.004*k,RIM,7,loop=True)

def seat(g,c):
    # Continuous trouser seat bridges the opening over the thighs when seated.
    # The belt and overlapping coat hem hide its edge at the waist.
    hip=c.H.mean(0)
    side,_,face=frame([*c.front[:2],0.]).T
    t=np.arange(49)*tau/49
    u=np.linspace(-pi/2+.015,pi/2-.012,29)[:,None]
    seated=c.role=='浣衣者'
    k=c.scale
    lat=(.236 if seated else .215)*k
    depth=(.183 if seated else .149)*k
    z=(.164 if seated else .134)*k
    r=np.cos(u)**.687*(1+.021*np.sin(7*t+4*u)+.015*np.sin(5*t-3*u))
    x=r*lat*np.sin(t)
    y=r*depth*np.cos(t)
    h=z*np.sin(u)*(.997+.011*np.cos(4*t))
    q=hip+x[...,None]*side+y[...,None]*face+h[...,None]*Z
    loft(g,q,B if seated else TROUSER,cap=True)

def garments(g,c):
    seat(g,c)
    jacket(g,c)
    for i in (0,1):
        leg(g,c,i)
        if c.role=='浣衣者':sleeves(g,c,i)

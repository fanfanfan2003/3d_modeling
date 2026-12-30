"""Camphor-like broad canopies, clipped shrubs and the two flower beds."""
from park_tools import *

COLORS=['leaf:#35572b','leaf:#33552e','leaf:#436526','leaf:#587334','leaf:#2e5027',
        'leaf:#507432','leaf:#709144','leaf:#456939']
WINTER=['leaf:#41532b','leaf:#364728','leaf:#465e33','leaf:#556635','leaf:#3d5629',
        'leaf:#6e7739','leaf:#726937','leaf:#576439']


def _leaves(g,clusters,rng,count,palette,scale=1):
    # Fold each leaf about the midrib. Batch by tint to keep the packed file small.
    buffers={k:([],[]) for k in palette}
    for x,y,z,w,d,h in clusters:
        for j in range(count):
            a=rng.random()*tau
            c,s=cos(a),sin(a)
            dz=rng.uniform(-1,1)
            r=rng.uniform(.28,1.12)*sqrt(1-dz*dz)
            u=x+c*r*w
            v=y+s*r*d
            zz=z+dz*h
            q=rng.uniform(.058,.139)*scale
            w0=rng.uniform(.27,.54)*q
            m=rng.uniform(-.8,.6)
            idx=max(0,min(len(palette)-1,rng.randrange(len(palette))+int(dz*2)))
            points,faces=buffers[palette[idx]]
            start=len(points)
            points.extend([(u-q*c,v-q*s,zz-q*m),
                           (u+w0*s,v-w0*c,zz-.14*q),
                           (u+q*c,v+q*s,zz+q*m),(u-w0*s,v+w0*c,zz+.08*q)])
            faces.extend([(start,start+1,start+2),(start,start+2,start+3)])
    for color,(verts,faces) in buffers.items():
        if faces:
            g.geom(verts,faces,color)


def _limb(g,points,c,n=8):
    rows=[]
    for j,(x,y,z,r) in enumerate(points):
        u=points[max(0,j-1)]
        v=points[min(len(points)-1,j+1)]
        a,b,w=[v[i]-u[i] for i in range(3)]
        d=hypot(a,b,w)
        hr=hypot(a,b)
        p,q=(-b/hr,a/hr) if hr>.00001 else (1,0)
        rows.append([(x+r*(i*p-j*q*w/d),y+r*(i*q+j*p*w/d),z+r*j*(q*a-p*b)/d)
                     for i,j in ring(n)])
    loft(g,rows,c)


def _old_tree(g,side,year):
    rng=Random(side*1171+33)
    rr=rng.uniform
    bark='bark:#584231'
    pale='plaster:#ded8c7'
    _limb(g,[(0,0,0,.486),(.056,0,.265,.344),(.015,.016,.72,.305),(-.019,.016,1.31,.291)],pale,14)
    _limb(g,[(-.019,.016,1.299,.29),(-.09,.089,2.337,.276),(.132,.17,3.684,.241),
             (.192,-.059,4.918,.167),(.177,.036,7.159,.121),(.091,.058,9.435,.065),
             (.06,-.17,11.5,.029)],bark,14)
    for u,v in ring(6):
        _limb(g,[(u*.84,v*.81,.009,.049),(u*.399,v*.415,.18,.096),(u*.224,v*.23,.433,.069)],pale)
    clusters=[]
    for j in range(33):
        t=j/33
        a=j*2.399+rr(-.19,.19)
        c,s=cos(a),sin(a)
        r=(7.21-.21*t)*sqrt(1-t*t)*rr(.701,1.075)
        z=6.04+t*9.46+rr(-.457,.691)
        if s<-.44:
            r*=.77
            z=max(7.379,z)
        if j<4:
            z=max(6.713,z)
        start=(.145,.143,2.284+t*5.112,.167*(1-.69*t))
        bend=(c*r*.49+rr(-.281,.281),s*r*.36+rr(-.361,.372),z*.66+.281,.097*(1-.57*t))
        tip=(r*c-side*2.804*(t**1.33),s*r-(1.69*t),z,.032)
        _limb(g,[start,bend,tip],bark,9)
        for k in range(6):
            q=rr(.14,.96)
            sx,sy,sz=[(1-q)*i+q*j for i,j in zip(bend[:3],tip[:3])]
            dy=rr(-1.91,1.91)
            dx=rr(.105,1.18)
            u=sx+c*dx-s*dy
            v=sy+s*dx+c*dy
            h=sz+rr(.566,1.34)
            if v< -2.9:
                h=max(h,7.68)
            _limb(g,[(sx,sy,sz,.034),(u,v,h,.012)],bark,6)
            for i in range(4):
                x,y,zz=u+rr(-.859,.859),v+rr(-.871,.871),h+rr(-.333,.82)
                g.beam((u,v,h),(x,y,zz),.008,'bark:#473a25',5)
                clusters.append((x,y,zz,.831,.846,.645))
    _leaves(g,clusters,rng,38,WINTER if year=='2017' else COLORS,1.51)


def hedge(g,x,y,r,seed):
    rng=Random(seed)
    g.cyl(x,y,r*.513,.041,r*.991,'bark:#665437',7)
    for a,b in ring(5):
        g.beam((x,y,r*.509),(x+r*a*.402,y+r*b*.409,r*1.05),.011,'bark:#544032',5)
    clusters=[]
    for j in range(22):
        t=(j%11)/13
        c,s=cos(2.4*j),sin(2.4*j)
        xx=x+r*.638*c*(1-.52*t)
        yy=y+r*.598*s*(1-.52*t)
        z=r*(.933+.55*t)
        clusters.append((xx,yy,z,r*.428,r*.418,r*.32))
    g.ball(x,y,1.187*r,r*.789,r*.745,.466*r,'leaf:#38552d',12)
    _leaves(g,clusters,rng,24,COLORS,.524)


def _fence(g,p,q,h=.635):
    d=dist(p,q)
    n=max(1,round(d/.146))
    with g.at(*p,0,atan2(q[1]-p[1],q[0]-p[0])):
        g.box(d/2,0,.052,d,.09,.103,'granite:#bfafa3')
        c='metal:#204531'
        for z in (.166,h-.061):
            g.box(d/2,0,z,d,.025,.027,c)
        for i in range(n+1):
            x=i*d/n
            if i%10==0:
                g.box(x,0,.361,.053,.054,.712,c)
                bevel(g,x,0,.726,.058,.058,.021,c,.004)
            else:
                g.box(x,0,.36,.022,.021,h-.044,c)


def _pole(g,x,y):
    # P14 and P06. Dished head, two-tone shaft, dark junction collar near the foot.
    c='metal:#354843'
    lathe(g,x,y,[(.128,0),(.128,.063),(.099,.083),(.084,.214),(.064,.544)],c,16)
    g.cyl(x,y,1.853,.064,2.669,'metal:#bec4b8',12,.052)
    lathe(g,x,y,[(.056,3.132),(.108,3.173),(.186,3.231),(.315,3.356),(.359,3.401)],
          'ceramic:#dad7bb',20)
    lathe(g,x,y,[(.372,3.389),(.401,3.41),(.394,3.447),(.287,3.469),(.081,3.49)],c,20)
    for a,b in ring(6):
        g.beam((x+a*.078,y+b*.078,3.15),(x+a*.32,y+b*.32,3.386),.006,'metal:#68705f',6)
    g.cyl(x,y,.514,.084,.025,B,14)
    for a,b in ring(6):
        g.cyl(x+.108*a,y+.108*b,.075,.009,.025,INK,6)


def _flowers(g,side):
    rng=Random(1249+side)
    g.box(15.477*side,5.401,.158,8.928,3.204,.319,'soil:#7e6c56')
    g.box(15.477*side,5.401,.351,8.884,3.17,.071,'leaf:#486135')
    for i in range(37):
        for j in range(13):
            x=(11.175+i*.238+rng.uniform(-.037,.037))*side
            y=3.962+j*.241+rng.uniform(-.029,.029)
            z=rng.uniform(.384,.451)
            g.ball(x,y,z,.157,.158,.105,rng.choice(COLORS),5)
            red=i<3 or i>33 or j<2 or j>10
            c=rng.choice(['leaf:#ba2922','leaf:#ce2520','leaf:#a4291f'] if red else
                         ['leaf:#e8ab2e','leaf:#e3b33e','leaf:#dab530'])
            for q in range(3):
                a=rng.random()*tau
                xx,yy=x+.09*cos(a),y+.09*sin(a)
                h=z+rng.uniform(.077,.147)
                g.cyl(xx,yy,h,.021,.058,c,5,.06)


def vegetation(g,D,H,year):
    g.group('P3 · 南广场 · 两翼花带')
    for s in (-1,1):
        with g.at(0,-4.13 if s>0 else 0):
            _flowers(g,s)
        for j in range(4):
            x=s*(12+j*2.12)
            y=5.266+j*.28-(4.13 if s>0 else 0)
            h=3.47+.41*(j%3)
            bevel(g,x,y,h/2,.711,.718,h,'granite:#a49280',.015)
            g.box(x,y-.36,h*.728,.695,.047,.794,'bronze:#664530')
            for k in range(2):
                g.box(x,y,h+.065+.211*k,.304,.683,.157,'granite:#ab9581')
                g.box(x,y,h+.16+.211*k,.687,.697,.079,'granite:#ab9581')
            for k in (-1,1):
                g.box(x+.184*k,y-.384,h*.727,.064,.026,.498,'bronze:#47372f')
    g.group('P3 · 南广场 · 园灯与低栏')
    for s in (-1,1):
        _pole(g,24.23 if s>0 else -14.42,8.616)
        with g.at(0,0,H):
            y1=D-4.961
            outside=16.3 if s<0 else 22.28
            _fence(g,(s*11.724,y1),(s*outside,y1))
            _fence(g,(s*11.724,y1),(s*11.724,D+3.692))
            _fence(g,(s*11.724,D+3.692),(s*outside,D+3.692))
            g.box(s*(outside+11.724)*.5,D-.634,.04,outside-11.724,8.653,.078,'soil:#74683e')
            for k in range(4):
                for j in range(4):
                    if j==2 and k in (1,2):
                        continue
                    hedge(g,s*(12.508+j*1.09),D-4.181+2.219*k,
                          .749 if j==0 else .534,k*5+j+44*s)
            if s>0:
                for i in range(5):
                    hedge(g,16.734+i*1.178,D-4.058,.732,i+623)
                    hedge(g,16.831+i*1.103,D-2.70,.789,i+206)
        _fence(g,(s*3.547,D+5.701),(s*3.547,55))
        for y in (D+9.23,D+16.88,43,51.6):
            _pole(g,s*3.937,y)
        _pole(g,s*18.8,.43)
    g.group('P3 · 仪门 · 后排乔木')
    for s in (-1,1):
        with g.at(s*4.687,D+7.98,0):
            _old_tree(g,s,year)

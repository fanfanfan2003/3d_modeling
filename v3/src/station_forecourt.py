"""Public-side threshold, stonework and the forecourt seen in the three 2025 views."""
from math import pi,tau,sin,cos,sqrt
from random import Random
from station_detail import (STEEL,TRIM,LIGHT,AL,SLATE,SHADOW,BLACK,GASKET,WHITE,GL,INK,
                            RED,GOLD,STONE,JOINT,FRONT,ramp,screw)

def tactile(g,x,y,z,dots):
    # .30 m tile; alignment and count estimated from photographs.
    g.box(x,y,z+.004,.295,.295,.008,'granite:#a19789')
    if dots:
        for k in range(-2,3):
            for j in range(-2,3):
                g.cyl(x+k*.054,y+.054*j,z+.011,.015,.006,'granite:#b9ae9e',8,.012)
    else:
        for k in range(-2,3):
            g.box(x+k*.057,y,z+.011,.023,.241,.006,'granite:#afa59a')

def grille(g,x,y,z,w,d):
    g.box(x,y,z+.002,w,d,.008,GASKET)
    g.box(x,y,z+.007,w-.031,d-.035,.006,'metal:#404245')
    n=round(w/.023)
    for k in range(n):
        g.box(x+w*((k+.5)/n-.5),y,z+.012,.009,d-.013,.007,TRIM)
    for k in range(5):
        g.box(x,y+(k-2)*d*.242,z+.014,w,.009,.006,STEEL)

def warning(g,k,s,w,y):
    if k==1:
        g.box(0,y-.008,.222,.621,.008,.129,'paper:#e0c800')
        for name,x in zip('小心台阶',[-.181,-.061,.062,.184]):
            g.text(name,x,y-.014,.219,.069,.069,INK)
    if k:
        x=s*(w/2-.224)
        z=.056+.150*k
        c='paper:#c68b46' if k==1 else 'paper:#edd9a3'
        g.box(x,y-.006,z,.188,.008,.083,c)
        g.box(x,y-.012,z-.033,.187,.003,.017,RED if k==2 else GOLD)
        g.text('关口' if k==2 else '准备物资',x,y-.014,z+.007,.142,.043 if k==2 else .033,
               RED if k==2 else '#6d531e')

def steps(g,n):
    s=-1 if n==2 else 1
    rnd=Random(n*977)
    chips=['granite:#a39e96','granite:#9f9e97','granite:#9d9a91','granite:#aea99e']
    for k in range(3):
        w=7.99-.612*k; z=(k+1)*.15; y=FRONT+k*.306
        last=-5.21 if k==2 else y+.306
        # Staggered cut end stones and a fine recessed joint between tread slabs.
        div=[-w/2]+[x for i in range(-5,6) if -w/2+.29<(x:=(i+.19)*.912)<w/2-.29]+[w/2]
        g.box(0,(y+last)/2,z-.085,w-.009,last-y-.011,.166,JOINT)
        for u,v in zip(div,div[1:]):
            x=(u+v)/2; length=v-u-.007
            g.box(x,y+.022,z-.086,length,.045,.126,rnd.choice(chips))
            g.box(x,y+.147,z-.013,length,.296,.026,rnd.choice(chips))
            g.box(x,y-.001,z-.025,length,.004,.004,'granite:#918982')
            for j in range(3):
                g.box(x,y+.018+j*.022,z+.0008,length,.006,.0018,JOINT)
            if k==2:
                for j in range(7):
                    pos1=y+.3+(last-y-.3)*j/7
                    pos2=y+.3+(last-y-.3)*(j+1)/7
                    g.box(x,(pos1+pos2)*.5,z-.017,length,pos2-pos1-.005,.034,rnd.choice(chips))
        warning(g,k,s,w,y)
        if k<2:
            end=-5.45
            for side in (-1,1):
                d=(end-last)/7
                for j in range(7):
                    g.box(side*(w/2-.153),last+d*(j+.5),z-.081,.301,d-.005,.162,rnd.choice(chips))
                for j in range(3):
                    g.box(side*(w/2-.018-j*.022),(end+y)/2,z+.0008,.006,end-y,.0018,JOINT)
    # Head landing from platform to stair. Street datum is deliberately kept separate.
    g.box(0,-4.169,.165,7.38,2.115,.557,JOINT)
    for i in range(8):
        for k in range(3):
            g.box((i-3.5)*.917,-4.872+k*.706,.434,.912,.701,.032,rnd.choice(chips))
    if n!=2:
        for j in range(17):
            tactile(g,-1.96,-9.192+j*.30,.451,False)
        for k in range(3):
            tactile(g,-2.26+k*.30,-9.489,.451,True)
    grille(g,s*1.574,-5.546,.451,3.427,.338)
    grille(g,-s*1.79,-3.602,.451,2.413,.311)
    # Rim of small flush cover beside the pedestrian stair.
    for d in (-1,1):
        g.box(-s*2.417+d*.437,-4.407,.453,.015,.619,.007,TRIM)
        g.box(-s*2.417,-4.407+d*.306,.453,.883,.011,.007,TRIM)
        g.box(-s*2.417+d*.28,-4.55,.455,.073,.021,.007,STEEL)

def pavement(g,n):
    rng=Random(430+n)
    # Warm plaza for the west side of Hongqiao, cooler running bond at the park.
    stones=['#ada499','#aba095','#b7ae9f','#b5ab9e','#ac9f92'] if n<3 else [
            '#aeada8','#a5a39f','#96938c','#b5b3ae','#a2a09a']
    col='granite:'
    g.box(0,-13.132,-.049,11.045,10.428,.088,JOINT)
    for i in range(18):
        for j in range(17):
            x=(i-8.5)*.61
            y=-18.04+j*.61
            # Fine diagonal grid in the second photograph's foreground.
            if n==2:
                d0=.137*y+1.43;d1=.137*(y+.606)+1.43
                g.face([(x-.301+d0,y-.302,0),(x+.301+d0,y-.302,0),
                        (x+.301+d1,y+.302,0),(x-.301+d1,y+.302,0)],col+rng.choice(stones))
            else:
                g.box(x,y,-.016,.604,.605,.032,col+rng.choice(stones))
    for s in (-1,1):
        g.box(4.804*s,-1.268,-.038,1.46,13.598,.071,JOINT)
        for j in range(18):
            for i in range(2):
                g.box((4.422+i*.735)*s,-7.688+j*.752,-.018,.729,.746,.036,col+rng.choice(stones))
    if n==2:
        for j in range(13):
            g.box(-5.385,-17.966+j*.609,-.002,1.872,.605,.011,col+rng.choice(stones))
    if n!=2:
        for k in range(2):
            for j in range(24):
                tactile(g,(-2.198 if n==1 else -2.061)+k*.3,-10.855-.30*j,0,False)
        for j in range(4):
            tactile(g,(-2.50 if n==1 else -2.36)+j*.30,-10.555,0,True)
        for s in (-1,1):
            x1,x2=(-5.5,-2.289) if s<0 else (-1.598,5.5)
            g.box((x1+x2)/2,-14.169,.001,x2-x1,.296,.003,'granite:#938783' if n==1 else 'granite:#9e9d98')
    if n==3:
        for s in (-1,1):
            g.box(s*4.75,-8.1,.004,1.39,.29,.018,TRIM)

def bin_pair(g):
    for s in (-1,1):
        x=s*.249
        g.box(x,0,.345,.471,.411,.527,'steel:#b8aea0')
        g.box(x,-.210,.351,.435,.006,.482,'metal:#c5c1b8')
        g.box(x,0,.788,.055,.14,.389,STEEL)
        g.box(x,0,.624,.47,.391,.022,TRIM)
        for x0 in (-.195,.195):
            for z0 in (.127,.58):screw(g,x+x0,-.217,z0,.008)
        for j in range(3):
            def pt(k):return x+sin(k*tau/3)*.071,-.225,.445+cos(k*tau/3)*.062
            g.beam(pt(j),pt(j+1),.008,INK,7)
        g.text('其他垃圾' if s>0 else '可回收物',x,-.223,.288,.242,.054,INK)
    g.box(0,0,.046,.928,.434,.081,TRIM)
    g.box(0,0,.966,1.112,.513,.045,AL)
    g.box(0,0,.639,.117,.212,.549,STEEL)
    g.box(0,-.219,.504,.069,.019,.069,BLACK)
    g.box(0,-.218,.314,.023,.012,.286,TRIM)

def topiary(g):
    g.box(0,0,.427,1.683,1.55,.859,'ceramic:#f4f2e9')
    g.box(0,0,.859,1.612,1.489,.032,'soil:#574d35')
    g.box(.454,-.785,.554,.711,.016,.488,'metal:#3f4957')
    for j,s in enumerate(['非机动车','禁止停放']):
        g.text(s,.454,-.796,.622-j*.149,.584,.108,WHITE)
    rng=Random(276)
    for j in range(7):
        z=.861+j*.245
        g.beam((sin(j)*.087,0,z),(sin(j+1)*.087,0,z+.245),.106-.009*j,'bark:#614c3d',10)
        a=j*2.58
        x,y=.735*cos(a)*(1-j*.127),.607*sin(a)*(1-j*.117)
        g.beam((0,0,z+.07),(x,y,z+.302),.058,'bark:#4d4136',10)
        for k in range(17):
            h=k*tau/17; r=(1-j*.06)*rng.uniform(.116,.565)
            g.ball(x+r*cos(h),y+r*sin(h),z+.254+rng.random()*.094,.312,.261,.104,
                   'leaf:'+rng.choice(['#30422b','#31482f','#3a522c','#657039']),7)

        for _ in range(122):
            u=rng.random()*tau
            w=.735*(1-j*.066)*sqrt(rng.random())
            px=x+w*cos(u);py=y+w*sin(u)
            pz=z+.377-.156*w*w+rng.uniform(-.066,.045)
            tone='leaf:'+rng.choice(['#3f4d32','#485a37','#5e713e','#3f5638','#6c7847'])
            g.ball(px,py,pz,.073,.068,.048,tone,5)

def hedge(g,x,y,width,length,height,seed):
    rng=Random(seed)
    for j in range(15):
        g.ball(x,y-length*.5+length*(j+.5)/15,height*.45,width*.455,
               .52,height*.49,'leaf:#364a2a',9)
    for j in range(388):
        offset=rng.uniform(-.47,.47)
        px=x+width*offset; py=y+length*rng.uniform(-.5,.5)
        z=height*(.99-1.35*offset**2)+rng.uniform(-.15,.08)
        col='leaf:'+rng.choice(['#637946','#445831','#49613d','#35522b','#476538'])
        g.ball(px,py,z,.153,.175,.126,col,6)
        for k in range(4):
            d=rng.random()*tau
            a=px+.147*cos(d);b=py+.147*sin(d);h=z+rng.uniform(-.03,.114)
            g.face([(a-.04,b,h),(a,b-.019,h+.007),(a+.037,b,h+.027),
                    (a,b+.021,h+.012)],col)

def garden_ramp(g):
    # Side pedestrian ramp visible to the left of the park entrance.
    ramp(g,-6.19,-4.09,-12.12,-5.43,0,.45,.092,STONE)
    g.box(-5.162,-2.393,.186,2.137,6.082,.529,STONE)
    for j in range(12):
        t=j/12
        g.box(-5.126,-12.12+t*6.69,t*.45+.003,2.067,.023,.008,TRIM)
    for x in (-6.128,-4.342):
        for j in range(9):
            y=-11.97+j*1.251
            z=.45*min(1,max(0,(y+12.12)/6.69))
            g.cyl(x,y,z+.406,.024,.81,SLATE,12)
            g.cyl(x,y,z+.039,.079,.078,STEEL,12)
        for z in (.58,.864):
            g.beam((x,-12.04,z),(x,-5.43,z+.45),.034,GASKET,16)
            g.beam((x,-5.43,z+.45),(x,-1.96,z+.45),.034,GASKET,16)
    g.box(-6.386,-6.101,.339,.35,12.42,.711,'granite:#777974')
    g.box(-6.386,-6.101,.706,.391,12.521,.068,'granite:#999990')

def forecourt(g,n):
    g.group(f'S3 · {n}号口 · 照片拟合 · 平台与石阶')
    steps(g,n)
    g.group(f'S3 · {n}号口 · 周边铺地及街具推定')
    pavement(g,n)
    if n==1:
        for j in range(13):
            for k in range(4):
                g.box(5.716+.779*k,-8.397+j*.77,-.023,.772,.763,.046,'granite:#bfb8ac')
        import life
        with g.at(-5.361,-7.20):bin_pair(g)
        for k in range(11):
            with g.at(5.494,-8.079+.93*k,.011,2.67):life.bike(g,k)
        with g.at(7.79,-1.601):
            g.box(0,0,2.713,2.46,6.99,.158,TRIM)
            g.box(.83,0,1.45,.027,6.812,2.287,GL)
            for y in (-3.213,0.,3.213):g.cyl(.866,y,1.339,.072,2.676,STEEL,16)
            g.box(0,-3.013,1.46,2.28,.166,1.986,TRIM)
            g.box(0,-3.099,1.527,2.119,.025,1.566,'paper:#e7ebe3')
            g.box(0,-3.119,2.189,2.125,.021,.234,'metal:#1a6d7a')
            g.text('中山公园',0,-3.135,2.191,1.327,.154,WHITE)
            for j in range(7):
                g.box(0,-3.113,.833+j*.172,2.073,.029,.024,'metal:#507980')
    elif n==2:
        with g.at(-6.302,-2.19,.011,-.245):topiary(g)
        for i in range(9):
            y=-11.869+i*1.81
            g.beam((-7.088,y,.28),(-7.088,y+1.381,.28),.056,'metal:#dfad33',12)
            for d in (0,1.381):g.cyl(-7.088,y+d,.141,.056,.283,'metal:#d8b235',12)
            for j in range(3):
                g.beam((-7.088,y+.195+j*.426,.28),(-7.088,y+.332+j*.426,.28),.057,BLACK,10)
        hedge(g,4.978,-1.88,1.164,6.446,.86,244)
    else:
        with g.at(-.643,4.431):
            garden_ramp(g)
        with g.at(-4.981,-6.957):bin_pair(g)
        hedge(g,4.974,-.355,1.384,7.611,.711,344)

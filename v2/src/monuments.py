"""Jiangyin Zhongshan Park. Metric local coordinates, front toward -Y.
Observations and assumptions for each asset are listed in research/monuments.md.
"""
from math import pi, sin, cos, tau, atan2
from random import Random
import os

YEAR = os.environ.get("JIANGYIN_YEAR", "2025")
OLD = YEAR == "2017"

WOOD='#402a27'
DARK='#291e1e'
TILE='#35363c'
EDGE='#55555a'
BRASS='#d7a456'
GOLD='#efc476'
STUCCO='#f2ede3'
STONE='#b0a699'
GRANITE='#cfc4b9'
BASE='#676769'
METAL='#374748'
BRONZE='#655546'
GLASS='#a4c9bf'
RED='#cc3824'


def _vertical(g,s,x,y,z,size,col,dy=0):
    for i,ch in enumerate(s):
        g.text(ch,x,y+dy*i,z-i*size,size*.94,size*.95,col)


def _lamp(g,x,y,z,r=.29):
    g.cyl(x,y,z-.095,.021,.19,WOOD,6)
    g.ball(x,y,z-.18-r*.74,r,r,r*.78,RED,12)
    for i in range(8):
        t=tau*i/8
        line=[(x+r*u*cos(t),y+r*u*sin(t),z-.18-r*v) for u,v in ((.72,.207),(1.01,.74),(.72,1.28))]
        for p,q in zip(line,line[1:]):
            g.beam(p,q,.008,'#f3733b',4)
    for v in (.04,1.47):
        g.cyl(x,y,z-.18-v*r,.37*r,.061,GOLD,10)
    g.cyl(x,y,z-.18-1.86*r,.116*r,.73*r,BRASS,8,.17*r)


def _gable(g,w,d,z,h,stage,count):
    """Flush gables, upper/lower tile lips, droppers and a continuous ridge."""
    x=w*.5
    y=d*.5
    for s in (-1,1):
        g.face([(s*x,-s*y,z),(s*x,s*y,z),(s*x,0,h)],STUCCO)
        with g.at(0,0,0,pi if s<0 else 0):
            ys=-y-.31
            ze=z-.135
            g.face([(-x,ys,ze),(x,ys,ze),(x,0,h),(-x,0,h)],TILE)
            g.face([(-x,0,h-.095),(x,0,h-.095),(x,ys,ze-.095),(-x,ys,ze-.095)],'#6d625b')
            g.box(0,ys,ze-.06,w,.10,.13,WOOD)
            g.box(0,ys+.166,ze-.075,w,.312,.104,DARK)
            if not stage:
                continue
            step=w/count
            # Raked tile seams stop at the continuous eaves.
            for i in range(count):
                xx=-x+step*(i+.5)
                if stage==3 and count>80:
                    # P05: convex barrel tiles and separate pale pendant ends.
                    # Short upper facets catch the light above each overlapped course.
                    step_z=(h-ze)/15
                    for k in range(15):
                        y0=ys*(1-k/15)-.051
                        y1=ys*(1-(k+1)/15)-.051
                        z0=ze+step_z*k+.012
                        z1=ze+step_z*(k+1)+.003
                        c=['#302e33','#353639','#2c2c2e','#313034'][(k*29+i*7+(k*i)%3)%4]
                        line=[(-.122,0),(-.068,.049),(.013,.061),(.067,.049),(.122,0)]
                        for (u,b),(v,dz) in zip(line,line[1:]):
                            g.face([(xx+u,y0,z0+b),(xx+v,y0,z0+dz),
                                    (xx+v,y1,z1+dz),(xx+u,y1,z1+b)],c)
                        if k%2==0:
                            g.face([(xx-.096,y0,z0+.021),(xx+.096,y0,z0+.021),
                                    (xx+.049,y0,z0+.059),(xx-.049,y0,z0+.059)],'#504d49')
                    center=xx-step*.5
                    for dy,col in ((.066,'#bcb0a1'),(.072,'#988e83')):
                        tip=.092 if dy<.07 else .065
                        g.face([(center-tip,ys-dy,ze-.006),(center,ys-dy,ze-1.22*tip),
                                (center+tip,ys-dy,ze-.006)],col)
                else:
                    g.beam((xx,ys-.06,ze),(xx,0,h),step*.22,EDGE if i%4 else '#49484a',6)
            for xx in (-x,x):
                g.beam((xx,ys,ze-.045),(xx,0,h-.045),.078,EDGE)
    for off,dep,col in ((0,.29,TILE),(.101,.18,EDGE)):
        g.box(0,0,h+off,w+.14,dep,.134,col)
    for s in (-1,1):
        g.beam((s*(x-.34),0,h+.082),(s*(x+.20),0,h+.215),.084,TILE)


def _brackets(g,x,y,z):
    for i in range(3):
        w=.27+i*.32
        g.box(x,y,z+i*.127,w,.17,.115,WOOD)
        g.box(x,y,z+i*.127+.05,.17,w*.74,.105,DARK)
        for s in (-1,1):
            g.box(x+s*w*.34,y,z+i*.127+.08,.12,.19,.075,'#5a3930')


def _old_shops(g,stage):
    """P02 2016-10. This historical frontage is a dated observation, not current trade."""
    ink='#48271f'
    yellow='#e4c960'
    g.box(-5.893,-3.397,3.183,2.665,.085,.561,'#321d1a')
    g.text('宝玺阁',-5.893,-3.446,3.181,1.966,.437,'#d88a2b')
    g.box(-3.656,-3.395,3.183,2.476,.068,.549,'#21181b')
    g.text('选购！本店诚信经营',-3.656,-3.439,3.18,2.331,.289,'#ff2b19')
    for x,w,z,h in ((-3.172,1.292,1.544,2.67),(-10.254,.804,1.945,1.742),
                    (-9.081,.794,1.945,1.742),(-7.881,.815,1.945,1.742)):
        g.box(x,-3.404,z,w,.052,h,yellow)
        if x==-9.081:
            for j in range(3):
                cx=x+.063*sin(j)
                cz=2.49-.513*j
                for k in range(10):
                    t=tau*k/10
                    g.ball(cx+.163*cos(t),-3.448,cz+.125*sin(t),.042,.021,.035,
                           ['#295e48','#ccb587','#714128'][j],6)
        else:
            sz=.404 if w>1 else .296
            _vertical(g,'宝玺阁',x,-3.443,z+sz,sz,ink)
            g.text('欢迎光临',x,-3.444,z-sz*1.975,w*.652,sz*.33,'#8f3023')
            if w>1 and stage>=3:
                _vertical(g,'珠宝玉器',x-.498,-3.447,z+.63,.158,ink)
                _vertical(g,'货真价实',x+.486,-3.447,z+.184,.152,ink)
                g.box(x+.389,-3.447,2.653,.19,.027,.252,'#942d20')
    g.box(-5.562,-3.455,1.42,1.861,.064,2.523,'#211f20')
    for s in (-1,1):
        x=-5.562+s*.92
        g.box(x,-3.514,1.453,.052,.068,2.586,'#b5b9be')
        with g.at(x+s*.238,-3.646,0,-s*.58):
            g.box(0,0,.581,.568,.056,.818,WOOD)
            for k in range(6):
                g.box(.097*(k-2.5),0,1.92,.037,.049,1.88,WOOD)
            for z in (.962,1.104,2.356,2.783):
                g.box(0,0,z,.61,.074,.046,WOOD)
    g.box(-5.562,-3.531,2.775,1.91,.081,.05,'#c2c5c9')
    # East bay, two crossing gold battens, lettering, pale counter and floor poster.
    g.box(4.625,-3.397,3.198,4.082,.065,.571,'#211e1f')
    for x in (3.613,5.626):
        for t in (-1,1):
            g.beam((x-1,-3.452,3.19-.235*t),(x+1,-3.452,3.19+.235*t),.021,'#a47634',5)
    g.text('MUCO 沐菓',5.857,-3.494,3.122,1.623,.303,'#efd9cc')
    g.beam((3.664,-3.473,3.209),(3.664,-3.5,3.209),.213,'#af3231',16)
    g.text('m',3.664,-3.508,3.219,.247,.279,'#f8ece4')
    for s in (-1,1):
        for j in range(3):
            g.beam((3.664+.217*s,-3.48,3.12+j*.065),
                   (3.664+(.396+.072*j)*s,-3.48,3.162+j*.143),.029,'#cbbbb0',5)
    g.box(4.695,-3.445,.618,3.912,.031,.834,'#ded9c7')
    g.box(4.695,-3.461,1.082,3.991,.051,.128,'#b98645')
    for x in (4.72,6.279):
        for d in (-.058,.058):
            g.box(x+d,-3.498,1.154,.03,.029,.854,'#c7c5c3')
    g.box(3.263,-3.49,.89,.749,.07,1.38,'#eee7cf')
    g.box(3.263,-3.537,1.378,.724,.032,.318,'#c23522')
    if stage>=3:
        g.text('免费体验',3.263,-3.542,.634,.663,.126,'#ad3530')
        for j in range(3):
            g.box(3.263,-3.538,.833+j*.093,.54-j*.041,.014,.022,'#7c8464')


def _december_shops(g,stage):
    """P06, December 2017. Gold lettering, cool marquee, real estate listings."""
    cream='#e9ddba'
    g.box(3.813,-3.424,3.186,2.462,.099,.592,'#482924')
    g.text('易居房产',3.812,-3.488,3.181,2.138,.408,'#d7a451')
    g.box(6.286,-3.408,3.192,2.514,.072,.435,'#1c222a')
    g.text('5.招聘',6.669,-3.46,3.178,1.039,.243,'#b9d1ea')
    # The western panel is illuminated but illegible from this angle.
    g.box(-5.182,-3.398,3.208,2.448,.056,.397,'#222638')
    for x in (-5.927,-4.567):
        g.box(x,-3.434,3.216,.724,.027,.126,'#91a3c8')
    if stage>=3:
        for j in range(8):
            g.box(5.138+j*.113,-3.454,3.174,.068,.015,.166-.028*(j%3),'#8092aa')
        for start in (2.739,7.422):
            for i in range(2):
                for j in range(3):
                    x=start+i*.389
                    z=2.176-j*.393
                    g.box(x,-3.421,z,.311,.036,.331,cream)
                    g.box(x,-3.449,z+.035,.186,.024,.153,'#57606a')
                    g.box(x,-3.445,z-.103,.224,.022,.018,'#9d7861')
        for s in (-1,1):
            with g.at(4.684+s*.996,-3.575,0,-s*.86):
                for k in range(7):
                    g.box(.092*(k-3),0,1.501,.031,.052,2.667,WOOD)
                for z in (.222,1.011,2.278,2.786):
                    g.box(0,0,z,.625,.072,.054,WOOD)
                g.box(0,0,.576,.554,.055,.673,WOOD)


def _reading_room(g,stage):
    """S34 confirms the library. Exact book, access panel and sign placement is inferred."""
    g.box(4.818,-3.396,3.15,2.591,.064,.48,'#654233')
    g.text('艺风书房',4.818,-3.437,3.15,2.088,.339,GOLD)
    if stage>=3:
        for side in (-1,1):
            g.box(4.818,-3.432,3.15+.211*side,2.532,.012,.014,BRASS)
            g.box(4.818+1.251*side,-3.432,3.15,.013,.012,.42,BRASS)
        g.box(2.719,-3.441,1.432,.187,.078,.312,'#24292e')
        g.box(2.719,-3.483,1.475,.118,.012,.124,'#709693')
        g.box(2.719,-3.484,1.351,.066,.014,.016,'#6dcd85')
        # Spare, muted silhouettes of books through the stationary windows.
        rng=Random(209)
        for i in range(4):
            x=9.05+(i-1.5)*.9375
            for k in (0,1):
                z=1.104+k*.535
                g.box(x,-3.402,z,.85,.025,.048,'#5b4136')
                for j in range(7):
                    h=rng.uniform(.227,.415)
                    g.box(x+.107*(j-3),-3.389,z+h/2+.02,.093,.032,h,
                          rng.choice(('#53483f','#54574e','#716350','#6e5849','#434b4b')))


def yimen(g,stage):
    """P02/P06 silhouette, P05/P26 central opening, G17/G19 exposed structure."""
    _gable(g,23,6.5,3.92,6.025,stage,92)
    for s in (-1,1):
        x=s*6.93
        g.box(x,0,1.95,9.14,6.49,3.9,STUCCO)
        g.box(x,0,.455,9.15,6.52,.91,BASE)
        g.face([(s*2.36,s*3.25,3.9),(s*2.36,-s*3.25,3.9),(s*2.36,0,6.025)],STUCCO)
        if not stage:
            continue
        # The passage reveals the ends of two tiers of framing and the roof purlins.
        g.box(2.33*s,0,2.91,.17,.16,5.82,WOOD)
        for z,d in ((3.64,6.4),(4.48,3.63)):
            g.box(2.32*s,0,z,.16,d,.146,WOOD)
        for side in (-1,1):
            g.box(2.33*s,side*1.64,4.30,.135,.145,1.27,WOOD)
        with g.at(s*2.29,-1.90,0,-s*pi/2):
            g.box(0,0,1.64,1.08,.055,.95,DARK)
            if stage>=3:
                for j in range(6):
                    g.box(0,-.033,1.93-.114*j,.79-.065*(j%3),.012,.012,'#d6c7af')
        # Back and front bays. The opening is kept entirely clear.
        with g.at(0,0,0,0 if s==1 else pi):
            g.box(0,-3.21,3.15,22.26,.212,.20,DARK)
            for xside in (-6.84,6.84):
                g.box(xside,-3.26,3.479,8.81,.136,.663,DARK)
            g.box(0,-3.2,3.61,22.42,.29,.16,WOOD)
            for xx in (-11.03,-7.1,-2.38,2.38,7.1,11.03):
                g.cyl(xx,-3.225,1.8,.127,3.46,WOOD,12)
                g.cyl(xx,-3.225,.10,.157,.2,STONE,12)
                _brackets(g,xx,-3.205,3.22)
            for l in (-1,1):
                for i,(xc,w) in enumerate(((4.718,4.49),(9.05,3.75))):
                    bottom=.975 if i else .122
                    xc*=l
                    g.box(xc,-3.28,(bottom+3.13)/2,w,.061,3.13-bottom,WOOD)
                    g.box(xc,-3.327,3.13,w,.111,.41,DARK)
                    g.box(xc,-3.373,bottom,w+.04,.25,.091,BASE)
                    for j in range(4):
                        xx=xc+(j-1.5)*w/4
                        g.box(xx,-3.326,(bottom+2.845)/2,w/4-.095,.045,2.79-bottom,
                              ['#252e30','#303738','#343c3c','#2b3032'][j])
                        if stage>=2:
                            for off in ((.28,.52) if not i else (.31,)):
                                g.box(xx,-3.36,bottom+off,w/4-.05,.043,.045,WOOD)
                            for k in range(3):
                                g.box(xx+(k-1)*w/14,-3.36,2.53,.035,.054,.57,WOOD)
                            g.box(xx,-3.36,2.245,w/4,.052,.054,WOOD)
                            if not i and j in (1,2):
                                g.box(xx+(.42 if j==1 else -.42),-3.411,1.13,.032,.053,.57,BRASS)
            if stage>=2:
                g.box(0,-3.425,3.36,.658,.114,.917,'#193830')
                if stage>=3:
                    for sign in (-1,1):
                        for j in range(10):
                            x=.281*sign
                            z=3.009+j*.078
                            g.box(x,-3.499,z,.047,.012,.047,GOLD,pi/4)
                            g.box(x,-3.507,z,.028,.009,.029,'#2a4436',pi/4)
                        for j in range(7):
                            g.box((j-3)*.08,-3.497,3.36+sign*.4,.044,.013,.043,BRASS,pi/4)
                for l in (-1,1):
                    g.box(l*.288,-3.49,3.36,.018,.018,.85,BRASS)
                    g.box(0,-3.49,3.36+.412*l,.58,.018,.018,BRASS)
                _vertical(g,'儀門',0,-3.502,3.545,.364,GOLD)
    if stage==0:
        return
    for yy in (-3.05,-1.66,0,1.66,3.05):
        z=5.79-abs(yy)*.59
        g.beam((-2.42,yy,z),(2.42,yy,z),.105,WOOD)
    for xx in range(-8,9):
        for s in (-1,1):
            g.beam((xx*.27,0,5.90),(xx*.27,3.53*s,3.65),.046,WOOD,6)
    if stage>=2:
        for xx in (() if OLD else (-10.39,-7.46,-4.92,-1.56,1.56,4.1,6.98,10.06)):
            g.cyl(xx,-3.585,3.586,.012,.264,'#4e3b2e',5)
            _lamp(g,xx,-3.585,3.46)
        {"2016": _old_shops, "2017": _december_shops}.get(YEAR, _reading_room)(g,stage)
        for side in (-1,1):
            # P05: low stone column foot, green couplet board, wing step and white corner cap.
            x=side*2.38
            g.cyl(x,-3.225,.065,.134,.13,STONE,12,.179)
            g.cyl(x,-3.225,.146,.179,.058,GRANITE,12,.139)
            g.box(x,-3.349,1.44,.218,.059,2.55,'#24645a')
            g.box(side*4.819,-3.499,.056,4.53,.657,.11,GRANITE)
            for z,w in ((3.13,.427),(3.254,.463),(3.6,.529),(3.664,.598)):
                g.box(side*11.29,-3.217,z,w,.31,.065,STUCCO)
            if stage>=3:
                # P02/P05, tentative visual reading of the two large script columns.
                text='踐歷東南吳會多秀民允矣地靈人傑' if side>0 else '遠瞻西北奎芒接斗極卓然雲漢天章'
                _vertical(g,text,x,-3.393,2.592,.162,'#e5e4c8')
                for j in range(11):
                    g.box(x+.091*side,-3.39,2.44-j*.121,.01,.014,.069,'#ced1b2')
        if stage>=3 and YEAR not in ('2016','2017'):
            # P26 crowd line, right side only.
            for yy in (-2.42,0,2.42):
                g.cyl(2.044,yy,.044,.149,.036,'#93877e',10)
                g.cyl(2.044,yy,.418,.025,.732,'#aea79a',8)
                g.ball(2.044,yy,.826,.049,.049,.049,'#b4aa96')
            for z in (.328,.765):
                g.box(2.044,0,z,.024,4.849,.024,'#73322e')
        # P01 protected-site marker on the right of the facade.
        with g.at(10.9,-3.94):
            for z,w,d,h in ((.063,1.645,.58,.126),(.21,1.47,.42,.205),(.32,1.56,.52,.087),(.816,1.414,.235,.91)):
                g.box(0,0,z,w,d,h,'#bca084')
            if stage>=3:
                g.text('江阴市文物保护单位',0,-.123,1.116,.95,.091,'#27715b')
                g.text('江苏学政节署仪门',0,-.123,.88,1.21,.141,'#27715b')
                g.text('时代 清代',0,-.123,.678,.46,.064,'#27715b')
                for j in range(2):
                    g.box(0,-.124,.57-j*.075,.89-j*.12,.009,.015,'#567861')


def _lion(g,s,h):
    """Crouching, turned head and long front legs carved into a stone block."""
    c='#967b5b'
    light='#a38866'
    shadow='#67503b'
    def ball(x,y,z,u,v,w,col=c,n=9):
        g.ball(h*x,h*y,h*z,h*u,h*v,h*w,col,n)
    g.box(0,0,.043*h,.47*h,.625*h,.086*h,c)
    ball(0,.093,.375,.204,.21,.29)
    ball(0,-.065,.58,.19,.184,.245)
    for u in (-1,1):
        ball(u*.143,.139,.21,.114,.15,.152)
        ball(u*.138,-.17,.126,.087,.12,.067,light)
        g.beam((u*.14*h,-.16*h,.133*h),(u*.132*h,-.087*h,.525*h),.072*h,c,8)
        ball(u*.13,-.116,.52,.091,.119,.135,light)
        for j in (-1,0,1):
            ball(u*.138+.034*j,-.266,.118,.025,.044,.035,light,6)
    for i in range(9):
        t=(i-4)*.38
        ball(.18*sin(t),-.12-.105*cos(t),.529-.065*cos(t),.029,.034,.031,light,6)
    with g.at(-s*h*.042,-.137*h,.79*h,-s*.38):
        ball(0,0,0,.187,.163,.189)
        ball(0,-.153,-.063,.153,.067,.046,shadow)
        ball(0,-.165,-.103,.152,.091,.043,light)
        ball(0,-.157,-.005,.152,.102,.061,light)
        ball(0,-.222,.035,.076,.045,.041,c)
        for j in range(11):
            a=tau*j/11
            ball(.169*sin(a),-.006,.163*cos(a),.048,.095,.05,light,6)
        for u in (-1,1):
            ball(u*.079,-.142,.052,.044,.025,.037,shadow)
            ball(u*.079,-.167,.054,.026,.016,.028,light,6)
            ball(u*.093,-.149,.099,.073,.046,.031,light)


def _rough_slab(g,x,y,z,w,h,seed):
    """Small fractured planes on the unpolished column feet and lintel ends."""
    rnd=Random(seed)
    nx,nz=int(w*13),int(h*13)
    previous=None
    for i in range(nz+1):
        current=[]
        for j in range(nx+1):
            dx=(j+(rnd.uniform(-.245,.245) if j not in (0,nx) else 0))/nx
            dz=(i+(rnd.uniform(-.245,.245) if i not in (0,nz) else 0))/nz
            inset=rnd.uniform(0,.039) if 0<j<nx and 0<i<nz else .001
            current.append((x+(dx-.5)*w,y-inset,z+(dz-.5)*h))
            if i and j:
                c=rnd.choice(('#987b68','#a18978','#ad9279','#a38777'))
                g.face([previous[j-1],previous[j],current[j]],c)
                g.face([current[j],current[j-1],previous[j-1]],c)
        previous=current


def tiankai(g,stage):
    """P09. Single span, projecting beam ends, incised stone and slotted caps."""
    pink='#b69c89'
    rough='#a38a78'
    gold='#cf9e52'
    g.box(0,.57,.225,13,2.86,.45,'#aca294')
    for k in range(3):
        g.box(0,-1.81+.38*k,.075*(k+1),6.03,.381,.15*(k+1),STONE)
    g.box(0,0,5.73,9.55,.72,1.043,pink)
    for s in (-1,1):
        x=s*3.68
        g.box(x,0,3.704,1.02,.99,6.51,pink)
        g.box(x,0,.645,1.66,1.71,.39,GRANITE)
        g.box(x,0,1.54,1.32,1.31,1.4,rough)
        g.box(x,0,7.20,.34,.985,.75,pink)
        g.box(x,0,7.20,.98,.32,.742,pink)
        for z in (7.17,7.48):
            g.box(x,0,z,.98,.98,.173,pink)
        g.box(x,-3,.169,1.44,1.87,.338,STONE)
        if not stage:
            continue
        with g.at(x,-3,.338):
            _lion(g,s,2.385)
        # Sand-cut trim in front of the column, sloping cheeks bordering the steps.
        for dx in (-.394,.394):
            g.box(x+dx,-.512,4.395,.095,.155,4.29,pink)
        g.box(x,-.503,6.49,.907,.151,.107,pink)
        for u in (-1,1):
            g.box(x+.92*u,0,5.73,.69,.793,1.05,rough)
        if stage>=3:
            _rough_slab(g,x,-.657,1.54,1.31,1.393,s*17)
            for u in (-1,1):
                _rough_slab(g,x+.92*u,-.397,5.73,.687,1.035,s*13+u)
        for yy in (-.521,.521):
            g.box(x,yy,4.385,.69,.025,4.087,'#a88974')
        dx=3.015*s
        g.face([(dx,-2,0),(dx+.31*s,-2,0),(dx+.31*s,-.86,.456),(dx,-.86,.456)],GRANITE)
        for xx in (dx,dx+.31*s):
            g.face([(xx,-2,0),(xx,-.86,.456),(xx,-.86,0)],STONE)
        if stage>=3:
            # Only the visible portion is represented. The east base is occluded in P09.
            text='文章有神' if s>0 else '風雨'
            _vertical(g,text,x,-.542,6.24,.39,gold)
            for j in range(len(text),10):
                g.box(x-.029,-.544,6.24-.39*j,.061,.016,.149,gold,.22)
                g.box(x+.047,-.544,6.17-.39*j,.059,.016,.138,gold)
    if stage:
        g.box(0,-.372,5.73,4.62,.035,.86,'#ae9481')
        g.text('運文開天',0,-.407,5.73,3.79,.603,BRASS)
        for s in (-1,1):
            g.box(0,-.378,5.73+.451*s,4.73,.092,.064,GRANITE)
            g.box(2.334*s,-.378,5.73,.064,.092,.923,GRANITE)


def _pane(g,w,d,z0,z1,w2,c):
    a=[(-1,-1),(1,-1),(1,1),(-1,1)]
    for i,(x,y) in enumerate(a):
        u,v=a[(i+1)%4]
        g.face([(x*w/2,y*d/2,z0),(u*w/2,v*d/2,z0),
                (u*w2/2,v*w2/2,z1),(x*w2/2,y*w2/2,z1)],c)
    g.face([(x*w2/2,y*w2/2,z1) for x,y in a],c)


def tower(g,stage):
    """P25. White obelisk and golden panels reading from right to left."""
    pale='#f6e6cc'
    g.box(0,0,.412,1.68,1.68,.824,pale)
    _pane(g,1.51,1.51,.823,1.434,1.107,pale)
    _pane(g,.87,.87,1.434,4.714,.53,pale)
    _pane(g,.54,.54,4.714,5.04,.011,pale)
    g.box(0,0,.842,1.66,1.66,.09,'#ded6c4')
    if stage:
        _vertical(g,'孫中山先生紀念塔',0,-.301,4.431,.311,'#bd472d',-.016)
        for i in (1,-1):
            g.box(.09*i,-.429,1.85,.022,.022,.44,'#ad5239')
    arc=.628
    for i,ch in enumerate('叫全國的文明從江陰發起孫'):
        t=arc*(1-(i+.5)/6)
        with g.at(12.7*sin(t),12.7*cos(t)-8.7,0,-t):
            g.box(0,0,1.20,1.375,.37,2.41,'#777271')
            g.box(0,0,2.43,1.39,.481,.174,BASE)
            g.box(0,0,2.553,1.39,.422,.071,'#696464')
            if stage:
                g.box(0,-.202,1.28,1.025,.057,1.17,pale)
                if ch=='孫':
                    _vertical(g,'孫文',0,-.243,1.54,.501,BRASS)
                else:
                    g.text(ch,0,-.243,1.28,.865,.826,BRASS)
            if stage>=3:
                for k in range(19):
                    z=.068+k*.12
                    g.box(0,-.19,z,1.343,.014,.011,'#97908a')
                    for v in (-.48,-.144,.192,.528):
                        g.box(v+(k%2)*.122,-.19,z+.06,.01,.014,.112,'#99918b')
    if stage>=2:
        for i in range(7):
            t=tau*i/7
            pt=(1.598*cos(t),1.598*sin(t))
            g.cyl(*pt,.437,.072,.874,GRANITE,8)
            g.ball(*pt,.866,.076,.076,.082,GRANITE,8)
        for i in range(32):
            t=tau*i/32
            with g.at(2.341*sin(t),-2.341*cos(t),0,t):
                g.box(0,0,.324,.522,.48,.65,'#3c532f')
                for j in (-.13,.13):
                    g.ball(j,-.03,.61+.03*sin(i),.216,.23,.13,'#536741' if i%3 else '#627044',6)
        for i in range(12):
            t=tau*i/12
            g.box(2.73*cos(t),2.73*sin(t),.222,.069,.069,.444,BASE,t)
            for z in (.206,.408):
                chain=[(2.73*cos(t+j*pi/24),2.73*sin(t+j*pi/24),z-.045*sin(j*pi/4)) for j in range(5)]
                for a,b in zip(chain,chain[1:]):
                    g.beam(a,b,.011,'#837e73',4)


def datang(g,stage):
    """Exhibition structure. Translucency suggested by blue edges and open bays."""
    for s in (-1,1):
        with g.at(7.18*s,0,0,-pi/2*s):
            g.box(0,0,1.902,14,.126,3.442,GLASS)
            g.box(0,.6,1.902,14,.04,3.442,'#86aba6')
            for x in (-6.81,-3.5,0,3.5,6.81):
                g.box(x,.285,2.046,.137,.141,4.092,METAL)
            if stage:
                for j in range(9):
                    x=1.75*(j-4)
                    g.box(x,-.069,1.902,.022,.022,3.433,'#62847f')
                    if stage>=3:
                        for z in (.326,.954,2.996,3.46):
                            for dx in (-.107,.107):
                                g.beam((x+dx,-.067,z),(x+dx,-.107,z),.035,METAL,6)
                for z in (.84,3.11):
                    g.box(0,-.073,z,14,.014,.016,METAL)
                g.box(0,-.083,1.982,2.98,.013,1.91,METAL)
                for j in range(8):
                    g.box(1.66,-.073,2.91-j*.242,.224,.025,.221,DARK)
                _vertical(g,'江蘇學政衙署圖',1.66,-.096,2.91,.241,STUCCO)
                rng=Random(600)
                for j in range(35):
                    x=(1 if j%2 else -1)*(2.08+.274*(j//2))
                    dh=rng.uniform(1.15,1.925)
                    g.box(x,-.079,2.97-dh/2,.045,.018,dh,'#4d6562')
                for i in range(-5,6):
                    for j in range(5):
                        g.box(i*.251,-.104,1.222+j*.359,.162,.012,.107,'#789089')
    for i in range(17):
        yy=-7+i*.875
        g.box(0,yy,3.74,15.425,.095,.168,METAL)
        if stage:
            g.box(0,yy,3.846,13.74,.222,.05,'#619699')
            for x in (-4.22,4.22):
                g.box(x,yy,3.607,.27,.156,.096,METAL)
    for xx in (-7.34,-3.49,0,3.49,7.34):
        g.box(xx,0,3.609,.138,14,.152,METAL)


def _roof(g,n,r,z,rise,lift,stage):
    # Each swept tile course spans a trapezoid of the roof. Adjacent faces meet at a hip.
    d=r*cos(pi/n)
    a=r*sin(pi/n)
    for k in range(n):
        with g.at(0,0,0,k*tau/n):
            def point(t,v):
                return (a*t*v,-d*v,z+rise*(1-v)**2.09+lift*(abs(t)**3.5)*v**3.1)
            count=16 if n==4 else 13
            for i in range(count):
                def curve(j):
                    return [point(2*j/count-1,t) for t in (0,.22,.44,.65,.83,1)]
                p,q=curve(i),curve(i+1)
                for j in range(5):
                    g.face([p[j],p[j+1],q[j+1]],TILE)
                    if j:
                        g.face([p[j],q[j+1],q[j]],TILE)
                lo=lambda u:(u[0]*.984,u[1]*.984,u[2]-.18)
                g.face([p[5],lo(p[5]),lo(q[5]),q[5]],WOOD)
                g.face([lo(p[5]),(0,0,z-.02),lo(q[5])],DARK)
                if not stage:
                    continue
                if i==0 or stage==3:
                    for j in range(5):
                        g.beam(p[j],p[j+1],.103 if i==0 else .047,EDGE if i%2 else '#49494b',6)
                if i==0:
                    g.beam(p[-1],(-a*1.06,-d*1.06,z+lift+.225),.069,TILE)
                if stage==3:
                    g.beam(p[5],lo(p[5]),.062,'#676667',7)
                    g.beam((p[5][0]*.68,-.65*d,z-.21),lo(p[-1]),.035,WOOD,5)
            g.box(0,-d*.69,z-.175,1.4*a,.27,.29,WOOD)
    g.cyl(0,0,z+rise+.009,.189,.337,TILE,10,.123)
    g.ball(0,0,z+rise+.232,.131,.131,.149,EDGE)
    g.cyl(0,0,z+rise+.445,.084,.247,TILE,8,.012)


def _rail(g,x0,x1,y,b):
    for z in (b+.142,b+.587,b+.813):
        g.box((x1+x0)/2,y,z,x1-x0,.094,.076,WOOD)
    segments=max(2,int((x1-x0)/.21))
    for i in range(segments):
        x=x0+(i+.5)*(x1-x0)/segments
        for j in range(2):
            g.beam((x,y,j*.65+b+.146),(x,y+.06,b+.398),.031,WOOD,5)


def wanshou(g,stage):
    """P30. Four stone posts and a light pierced lower rail."""
    g.box(0,0,.305,4.33,4.33,.61,STONE)
    g.box(0,0,.655,4.49,4.49,.105,GRANITE)
    _roof(g,4,4.03,4.12,1.83,.914,stage)
    for i in range(4):
        with g.at(0,0,0,i*pi/2):
            g.box(-1.821,-1.821,2.26,.275,.275,3.12,GRANITE)
            if not stage:
                continue
            g.box(0,-1.821,3.559,3.674,.231,.308,WOOD)
            _brackets(g,-1.821,-1.821,3.717)
            if i%2:
                _rail(g,-1.78,1.78,-1.821,.71)
            else:
                _rail(g,-1.78,-.75,-1.821,.71)
                _rail(g,.75,1.78,-1.821,.71)
                for j in range(4):
                    g.box(0,-2.36-.302*j,.088*(4-j),1.66,.31,.176*(4-j),GRANITE)
            for s in (-1,1):
                g.beam((s*1.28,-1.82,3.46),(s*1.77,-1.82,3.16),.056,WOOD)
                if stage>=3:
                    for k in range(3):
                        g.box(s*(1.44+.077*k),-1.82,3.385-k*.029,.032,.072,.15+k*.064,WOOD)
    if stage>=1:
        g.box(0,-1.993,3.664,1.65,.111,.612,'#59382b')
        g.text('亭壽萬',0,-2.057,3.662,1.375,.401,'#e6d7c0')


def zhongbang(g,stage):
    """P31. Monument in a six-sided canopy above the stepped stone platform."""
    g.box(0,0,.535,7.14,5.85,1.07,STONE)
    g.box(0,0,1.125,7.22,5.967,.114,GRANITE)
    for j in range(6):
        g.box(0,-3.113-.281*j,.098*(6-j),2.14,.285,.196*(6-j),GRANITE)
    for s in (-1,1):
        for x in (1.1,3.37):
            g.box(x*s,-2.808,1.692,.248,.258,1.139,GRANITE)
            g.box(x*s,-2.808,2.169,.259,.264,.03,BASE)
        g.box(s*2.228,-2.808,1.96,2.146,.139,.143,GRANITE)
        g.box(s*2.228,-2.808,1.264,2.146,.175,.151,GRANITE)
        g.box(3.37*s,0,1.96,.139,5.616,.143,GRANITE)
        for y in (-1,1,2.808):
            g.box(3.37*s,y,1.692,.248,.258,1.139,GRANITE)
        for x in (1.071,1.276):
            g.face([(x*s,-4.652,0),(x*s,-2.981,1.205),(x*s,-2.981,0)],STONE)
        g.face([(s*1.071,-4.652,0),(s*1.276,-4.652,0),(s*1.276,-2.981,1.205),(s*1.071,-2.981,1.205)],GRANITE)
    _roof(g,6,3.649,4.764,1.76,.866,stage)
    for k in range(6):
        with g.at(0,0,0,k*pi/3):
            g.cyl(-1.184,-2.05,2.818,.123,3.383,WOOD,12)
            g.box(0,-2.05,4.137,2.401,.197,.382,DARK)
            if stage:
                _brackets(g,-1.184,-2.05,4.341)
                for s in (-1,1):
                    g.beam((.636*s,-2.05,3.975),(1.168*s,-2.05,3.638),.058,WOOD,6)
                if stage>=2:
                    _lamp(g,-1.512,-2.629,4.953,.348)
    g.box(0,.366,2.45,2.228,.462,2.561,'#857a6b')
    g.box(0,.10,2.247,1.077,.218,2.113,'#a09076')
    if stage>=2:
        g.box(-2.259,-2.984,.701,1.167,.041,.425,'#32553f')
        for j in range(4):
            g.box(-2.259,-3.008,.801-j*.068,.901-j*.034,.014,.014,BRASS)
        for s in (-1,1):
            for j in range(3):
                g.box(s*2.287,-2.934,.21+j*.36,2.118,.025,.011,BASE)
    if stage:
        for j in range(11):
            g.box(0,.127,1.20+j*.215,2.202,.024,.018,BASE)
        g.box(0,.002,3.559,1.82,.099,.476,BRASS)
        g.box(0,-.03,3.559,1.784,.076,.437,DARK)
        g.text('邦之義忠',0,-.084,3.557,1.535,.295,GOLD)
        _vertical(g,'忠邦',0,-.028,2.641,.818,'#aa7829')


def oldgate(g,stage):
    """P23. Surviving round-headed portal with slatted side openings."""
    wall='#e3dacc'
    trim='#665f58'
    for s in (-1,1):
        for x,w,z,h in ((2.925,3.21,2.485,4.97),(5.72,.56,2.485,4.97),
                        (4.97,1.02,.55,1.1),(4.97,1.02,3.92,2.15)):
            g.box(s*x,0,z,w,.478 if z==2.485 else .471,h,wall)
        g.box(1.695*s,0,2.718,.711,.673,5.436,STUCCO)
        g.box(1.695*s,0,.241,.831,.769,.482,STONE)
        g.box(1.695*s,0,5.456,.908,.778,.127,STONE)
        g.box(1.695*s,0,5.332,.804,.699,.09,trim)
        g.ball(1.695*s,0,5.647,.145,.146,.155,STONE)
        g.box(s*4,0,4.937,4.12,.546,.178,STONE)
        g.box(s*4,0,4.69,4.12,.50,.083,trim)
        g.box(s*4,0,.217,4.12,.55,.434,STONE)
        if stage:
            for j in range(6):
                g.box(s*4.98,0,1.124+.346*j,1.186,.41,.065,trim)
            for a in (-1,1):
                g.beam((4.973*s,-.263,3.66),(4.973*s+.72*a,-.263,2.974),.069,trim)
                g.box(s*1.687+.174*a,-.352,2.916,.062,.047,4.596,trim)
                for b in (-1,1):
                    g.beam((s*1.687,-.362,2.775+.49*b),(s*1.687+.165*a,-.362,2.775),.045,trim,5)
            with g.at(s*2.478,-.578,0,-s*1.23):
                _lion(g,s,1.77)
    g.box(0,0,4.545,2.68,.459,1.77,wall)
    g.box(0,0,5.434,2.47,.395,.094,wall)
    for j in range(22):
        p,q=pi*j/22,pi*(j+1)/22
        def point(t,y,r=1.32):
            return (r*cos(t),y,2.346+r*sin(t))
        g.face([point(p,-.231),point(p,.231),point(q,.231),point(q,-.231)],STUCCO)
        for s in (-1,1):
            y=s*.231
            a,b=point(p,y),point(q,y)
            g.face([a,b,(b[0],y,3.668),(a[0],y,3.668)],wall)
            if stage:
                g.beam(point(p,y,1.413),point(q,y,1.413),.071,trim)
        a,b=point(p,-.2,1.199),point(q,-.2,1.199)
        for y in (-.21,.21):
            g.face([(a[0],y,5.38),(a[0],y,a[2]*.50+4.228),
                    (b[0],y,b[2]*.50+4.228),(b[0],y,5.38)],wall)
        g.face([(a[0],-.21,a[2]*.50+4.228),(a[0],.21,a[2]*.50+4.228),
                (b[0],.21,b[2]*.50+4.228),(b[0],-.21,b[2]*.50+4.228)],trim)
        g.beam((a[0],-.216,a[2]*.50+4.228),(b[0],-.216,b[2]*.50+4.228),.057,trim)
    if stage:
        g.box(0,-.249,4.637,1.792,.096,.574,DARK)
        g.box(0,-.211,5.385,2.534,.181,.133,trim)
        for s in (-1,1):
            # P23: inverted whorls in the pediment, fluted side piers.
            for x in (.459,.831):
                for j in range(10):
                    def volute(k):
                        r=.183-.012*k
                        t=tau*k/8
                        return (s*(x+r*cos(t)),-.272,5.68-.234*(x-.468)+r*sin(t))
                    g.beam(volute(j),volute(j+1),.031,trim,5)
            for dx in (-.22,0,.22):
                g.box(s*1.686+dx,-.364,4.802,.034,.023,.818,trim)
                for z in (4.593,4.822):
                    g.box(s*1.686+dx,-.37,z,.077,.021,.077,trim,pi/4)
        g.text('園公山中',0,-.301,4.642,1.522,.357,BRASS)


def mohua(g,stage):
    """P22. Low white wall with recessed dark stele slabs beneath a covered walk."""
    g.box(0,.996,1.471,18,.453,2.943,STUCCO)
    g.box(0,.993,.211,18,.477,.423,BASE)
    _gable(g,18,3.87,2.951,3.81,stage,50)
    for i in range(7):
        g.cyl(2.91*(i-3),-1.53,1.433,.109,2.866,WOOD,8)
    if stage:
        g.box(0,-1.53,2.687,17.72,.27,.31,WOOD)
        for j in range(13):
            g.box(1.302*(j-6),.715,1.542,1.083,.139,1.143,'#3d3b3b')
            if stage==3:
                for k in range(5):
                    g.box(1.302*(j-6)+.15*(k-2),.638,1.562,.026,.017,.753,'#767474')


def stele(g,stage):
    """P18/P21. Four inlaid slabs, stainless cable perimeter, exposed panel edges."""
    g.box(0,0,.042,3.98,3.98,.084,BASE)
    g.box(0,0,1.36,1.32,1.32,2.285,'#998c74')
    g.box(0,0,.242,1.758,1.758,.357,STONE)
    for i in range(4):
        with g.at(0,0,0,i*pi/2):
            g.box(0,-.691,1.303,.743,.144,1.673,'#44423f')
            g.box(0,-.898,.401,.976,.386,.227,STONE)
            if stage:
                g.box(-1.223,-1.223,1.44,.041,.041,2.88,'#637a77')
                g.box(0,-1.223,2.873,2.482,.031,.031,GLASS)
                g.box(0,-1.223,.121,2.41,.027,.06,GLASS)
                for sign in (-1,1):
                    g.beam((0,-1.12,2.78),(.8*sign,-.743,2.37),.011,METAL,5)
                    g.box(.832*sign,-.743,2.329,.127,.142,.138,METAL)
                for x in (-1.90,-.633,.633):
                    g.cyl(x,-1.9,.21,.042,.369,METAL,8)
                for z in (.201,.344):
                    g.box(0,-1.9,z,3.80,.017,.017,METAL)
            if stage>=3:
                for j in range(-7,8):
                    g.box(.043*j,-.771,1.244,.011,.014,1.22-.06*(j%3),'#9c9383')


def bell(g,stage,drum=False):
    """Flat commemorative bronzes, not reconstructions of the bell/drum towers."""
    base='#84705b'
    high='#ba9a70'
    g.box(0,0,.026,3.5,3.5,.052,'#a99c8a')
    g.box(0,0,.061,3.045,3.045,.024,base)
    for i in range(4):
        with g.at(0,0,0,i*pi/2):
            for y in (-1.31,-1.461):
                g.box(0,y,.085,2.939,.022,.025,high)
            if stage>=3:
                for j in range(11):
                    x=(j-5)*.237
                    g.beam((x-.117,-1.38,.088),(x,-1.424,.088),.014,high,4)
                    g.beam((x,-1.424,.088),(x+.117,-1.38,.088),.014,high,4)
    if drum:
        g.cyl(0,0,.12,.87,.096,BRONZE,20,.819)
        g.cyl(0,0,.174,.701,.024,high,20)
        for j in range(20):
            a=tau*j/20
            g.cyl(.76*cos(a),.76*sin(a),.178,.032,.029,high,6)
    else:
        xs=[(-.983,.693),(-.761,.589),(.527,.474),(.841,.396),(1.047,.125)]
        for (y,w),(v,u) in zip(xs,xs[1:]):
            g.face([(-w,y,.132),(w,y,.132),(u,v,.132),(-u,v,.132)],BRONZE)
            for s in (1,-1):
                g.face([(w*s,y,.071),(w*s,y,.132),(u*s,v,.132),(u*s,v,.071)],BRONZE)
            g.box(0,y,.14,w*2,.028,.022,high)
        g.box(0,1.087,.108,.187,.209,.086,BRONZE)
        for y in (-.58,-.532,-.345,.213,.29):
            g.box(0,y,.143,1.006,.022,.022,high)
    if stage>=2:
        for s in (-1,1):
            for dx in (.786,.934,1.091):
                for j in range(15):
                    g.box(dx*s,(j-7)*.129,.079,.072,.038+(j%3)*.015,.012,DARK)


def _bronze(g,stage,k,scale,pose):
    """Compact clothed figure, wide sleeves and headwear. No portrait claim."""
    h=scale
    patina=['#64513e','#574838','#574b39','#655946'][k%4]
    high='#84715b'
    for s in (-1,1):
        g.ball(.077*h*s,-.033*h,.037*h,.049*h,.097*h,.035*h,patina,6)
        g.beam((.077*h*s,0,.044*h),(.06*h*s,0,.32*h),.043*h,patina,6)
    # Slightly flattened profile of a long tunic.
    rings=[(.12,.168,.109),(.504,.11,.082),(.723,.144,.086),(.783,.09,.073)]
    for (z,r,d),(Z,R,D) in zip(rings,rings[1:]):
        for j in range(10):
            a=j*tau/10
            b=a+tau/10
            g.face([(h*cos(a)*r,h*sin(a)*d,z*h),(h*cos(b)*r,h*sin(b)*d,z*h),
                    (h*cos(b)*R,h*sin(b)*D,Z*h),(h*cos(a)*R,h*sin(a)*D,Z*h)],patina)
    g.cyl(0,0,h*.787,h*.049,.123*h,patina,8)
    g.ball(0,-.009*h,.893*h,.069*h,.084*h,.096*h,patina)
    g.cyl(0,-.006*h,.966*h,.108*h,.023*h,patina,8)
    g.cyl(0,-.006*h,.997*h,.076*h,.045*h,patina,8,.019*h if k%2 else .064*h)
    if stage>=2:
        g.ball(0,-.087*h,.894*h,.014*h,.018*h,.021*h,high,6)
        for s in (-1,1):
            g.beam((.067*s*h,-.057*h,.78*h),(-.039*s*h,-.093*h,.656*h),.01*h,high,4)
        if k%3:
            g.cyl(0,-.066*h,.811*h,.019*h,.107*h,patina,6,.052*h)
    for s in (-1,1):
        active=s==1 and pose
        shoulder=(.117*h*s,0,.709*h)
        elbow=(.178*h*s,-.053*h,(.743 if active else .566)*h)
        hand=((.163 if active else .034)*h*s,(-.251 if active else -.161)*h,
              ((.847+.094*(k%2)) if active else .596)*h)
        g.beam(shoulder,elbow,.056*h,patina,7)
        g.beam(elbow,hand,.062*h,patina,7)
        g.ball(*hand,.031*h,.034*h,.046*h,high,6)
        if active:
            x,y,z=hand
            g.beam(hand,(x,y-.046*h,z+.071*h),.011*h,high,5)


def scholar(g,stage,idx=0):
    """One replaceable interpretation of each sculpture group."""
    g.box(0,0,.083,2.37,1.91,.166,BASE)
    g.box(0,0,.331,1.93,1.51,.33,'#534f4b')
    g.box(0,0,.536,2.08,1.66,.095,STONE)
    g.box(0,-.771,.327,1.254,.043,.214,BRONZE)
    if stage:
        with g.at(0,0,.582,(idx%3-1)*.18):
            _bronze(g,stage,idx,2.057,idx%2==0)
    else:
        g.cyl(0,0,1.6,.407,2,BRONZE,7,.176)


def fangbang(g,stage):
    """A01/N04. Ranked wall and fifteen bronze figures."""
    g.box(0,0,1.726,17.45,.521,3.448,'#c1b492')
    g.box(0,0,.287,18,.775,.574,BASE)
    g.box(0,0,3.499,17.97,.919,.22,TILE)
    for s in (-1,1):
        g.box(8.648*s,0,1.764,.61,.72,3.487,'#756757')
        g.box(8.648*s,0,3.57,.802,.974,.343,TILE)
        g.box(0,s*.187,3.674,17.918,.41,.101,EDGE)
    if stage:
        for j in range(74):
            g.box(.239*(j-36.5),-.454,3.47,.122,.171,.148,EDGE)
        for x in (-6.911,-4.601,-2.291,0,2.291,4.601,6.911):
            g.face([(x-1.084,-.288,2.026),(x,-.288,.90),(x+1.084,-.288,2.026),
                    (x,-.288,3.152)],'#e9ddbd')
            for s in (-1,1):
                for u in (-1,1):
                    g.beam((x,-.332,2.026+s*1.132),(x+u*1.087,-.332,2.026),.027,STONE,4)
        g.text('榜',0,-.331,2.043,1.49,1.47,'#b17d31')
    rng=Random(1999)
    for i in range(15):
        x=(i-7)*.892+.174*sin(i)
        y=-rng.uniform(.97,2.604)
        h=rng.uniform(1.518,1.807)
        with g.at(x,y,0,pi+atan2(x,6)+rng.uniform(-.22,.22)):
            g.cyl(0,0,.057,.402,.112,BASE,10)
            if stage:
                with g.at(0,0,.109):
                    _bronze(g,stage,i,h,i%3==2)
            else:
                g.cyl(0,0,h/2,.226,h,BRONZE,6,.111)

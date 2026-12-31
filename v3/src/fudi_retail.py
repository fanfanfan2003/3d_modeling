"""Accessible samples inside Fudi and on the north side of Renmin Road.
The shop divisions are design hypotheses. Evidence for signs does not locate lease lines.
Floors centred on the V2 roof envelopes, local +Y is into the building."""
from math import pi, tau, sin, cos, atan2, hypot
from random import Random
from fudi_forms import lettering, bevel, polyline, span, prism
from fudi_glazing import bay, canopy, BLACK, JAMB, STEEL, CLEAR, WARM
import fudi_fixtures as fixtures
from fudi_windows import outlet_finish, jeweller_finish

WALL='plaster:#f1efe8'
STONE='stone:#b5b1a7'
DARK='metal:#34383c'
WHITE='paint:#f6f4ef'
TILE='tile:#54565a'
GLAZE='smoked:#507889'
LIGHT='light:#ffe9c1'
STEELBLUE='metal:#697881'
BRASS='bronze:#cfa56a'
BEAM='wood:#734331'
GRANITE='granite:#b2aba1'
NORTH={'court':'福地内院','outlet':'人民路北沿西段','gold':'人民路北沿中段'}


def partition(g,x,y0,y1,h):
    g.box(x,(y0+y1)/2,h/2,.141,y1-y0,h,WALL)
    g.box(x,(y0+y1)/2,.059,.155,y1-y0,.118,JAMB)
    g.box(x,(y0+y1)/2,h-.075,.161,y1-y0,.15,WHITE)


def flashing(g,x,y,z,w):
    g.box(x,y,z,w,.061,.138,STEELBLUE)
    g.box(x,y-.025,z+.051,w,.113,.027,STEEL)
    g.box(x,y-.024,z-.067,w,.052,.033,BLACK)


def plinth(g,w,d,entry,level,front):
    g.box(0,(d+entry)/2,level/2,w,d-entry,level-.014,'stone:#969087')
    g.box(0,(d+entry)/2,level-.009,w,d-entry,.015,GRANITE)
    for s in (-1,1):
        g.box(s*(w/2-.131),(d+front)/2,2.136,.261,d-front,4.21,WALL)
        g.box(s*(w/2-.131),front-.032,2.127,.268,.078,4.192,STEELBLUE)
    g.box(0,d-.128,2.129,w,.256,4.248,WALL)
    g.box(0,(d+front)/2,4.176,w,d-front,.225,'concrete:#b9b5aa')
    g.box(0,(d+front)/2,8.011,w,d-front,.241,'concrete:#afa9a0')
    # Ceiling closures and continuous light coves end at partition walls.
    g.box(0,(d+front)/2,4.041,w-.39,d-front,.053,'plaster:#fcf8ef')
    for z in (4.331,8.154,11.729):
        g.box(0,(d+front)/2,z,w+.087,d-front+.144,.111,STONE)


def upper_bay(g,length,z,wall,front=True):
    """Real openings between piers. Small recess, sill, gasket, transom and projecting vents."""
    n=max(2,round(length/3.47))
    p=length/n
    h=3.747
    g.box(0,.09,z+.454,length,.211,.908,wall)
    g.box(0,.09,z+h-.247,length,.211,.494,wall)
    g.box(0,-.105,z+.039,length+.088,.44,.133,'metal:#57646b')
    g.box(0,-.103,z+.123,length+.047,.379,.064,'stone:#cfc8ba')
    for j in range(n):
        x=(j+.5-n/2)*p
        u=p*(.71 if front else .601)
        for s in (-1,1):
            g.box(x+s*(p+u)/4,.09,z+2.08,(p-u)/2,.211,2.358,wall)
            g.box(x+s*(u/2-.034),.074,z+2.08,.068,.105,2.368,DARK)
        g.box(x,.11,z+2.076,u-.102,.021,2.314,GLAZE)
        g.box(x,.042,z+2.078,.064,.089,2.345,BLACK)
        for q in (.927,2.614,3.226):
            g.box(x,.046,z+q,u,.087,.055,BLACK)
        g.box(x,-.068,z+.906,u+.256,.305,.106,'stone:#d1cec8')
        if j%4==1:
            for k in range(9):
                g.box(x,-.147,z+.192+k*.07,u+.119,.123,.034,STEELBLUE)
            for s in (-1,1):g.box(x+s*(u/2+.036),-.136,z+.464,.039,.141,.65,DARK)
        if not front and j%3==1:
            g.box(x,-.341,z+.59,1.052,.53,.72,'paint:#d8d9d3')
            g.beam((x-.177,-.591,z+.604),(x-.177,-.641,z+.604),.272,BLACK,18)
            for j in range(9):
                g.box(x-.176,-.642,z+.363+j*.061,.496,.02,.018,STEEL)
            g.box(x+.322,-.614,z+.713,.259,.025,.091,STEELBLUE)
            for s in (-1,1):g.box(x+s*.421,-.312,z+.198,.042,.619,.058,DARK)


def outside(g,w,d,front,kind):
    """Opaque back rooms screened by side elevations. No false open door to a blank wall."""
    run=d-front
    for x,y,length,a in ((w/2,(d+front)/2,run,pi/2),(-w/2,(d+front)/2,run,-pi/2),(0,d,w,pi)):
        with g.at(x,y,a=a):
            for z in (4.32,8.1):
                upper_bay(g,length,z,WALL if kind=='court' else 'stone:#afaaa0',False)
            g.box(0,-.074,3.478,length,.155,.871,DARK)
            g.box(0,-.045,.231,length,.126,.449,'granite:#6f6c68')
            n=round(length/2.024)
            p=length/n
            for j in range(n):
                k=(j+.5-n/2)*p
                if j%5==1:
                    g.box(k,-.176,1.538,p-.234,.186,2.923,'metal:#6f7776')
                    for l in range(9):
                        g.box(k,-.277,2.063+.074*l,p-.503,.061,.041,'metal:#363839')
                    g.box(k,-.274,1.042,.05,.08,1.802,JAMB)
                else:
                    # A screened spandrel, not an entrance. The old 139 mm
                    # thick black infill intersected the back of the pane by
                    # 2 mm. Back skin and pane now have 125 mm of air.
                    backing=('paint:#a29c8b','paint:#b5b2a6','paint:#948f86')[j%3]
                    g.box(k,-.041,1.756,p-.161,.031,2.568,backing)
                    for s in (-1,1):
                        g.box(k+s*(p/2-.106),-.121,1.756,.051,.158,2.568,DARK)
                        g.box(k,-.121,1.756+1.258*s,p-.264,.158,.052,DARK)
                        g.box(k+s*(p/2-.126),-.197,1.756,.016,.026,2.492,STEELBLUE)
                    for i in range(8+4*(j%4)):
                        g.box(k,-.102,2.89-i*.097,p-.294,.055,.079,'metal:#a2a6a1')
                    g.box(k,-.187,1.755,p-.264,.011,2.461,GLAZE)
                    g.box(k,-.223,2.451,p-.161,.058,.051,STEELBLUE)
                    g.box(k,-.226,1.444,.067,.064,1.958,STEELBLUE)
            for k in range(1,5):
                g.box(0,-.159,3.221+.131*k,length,.057,.029,STEELBLUE)
            for s in (-1,1):
                g.cyl(s*(length/2-.36),-.293,5.946,.056,11.834,STEELBLUE,12)
                for z in (.547,3.112,5.018,7.628,10.934):
                    g.cyl(s*(length/2-.36),-.293,z,.066,.042,STEEL,12)
                    g.box(s*(length/2-.36),-.143,z,.051,.313,.038,STEEL)


def roof(g,w,d,front,kind):
    run=d-front
    with g.at(0,(front+d)*.5,11.807):
        g.box(0,0,0,w+.768,run+.82,.165,'stone:#9e9b91')
        for s in (-1,1):
            g.box(0,s*(run/2+.311),-.164,w+.812,.146,.174,DARK)
            g.box(s*(w/2+.301),0,-.164,.176,run+.712,.174,DARK)
            if kind!='court':
                g.box(0,s*(run/2-.071),.391,w,.162,.764,WALL)
                g.box(s*(w/2-.071),0,.391,.162,run,.764,WALL)
                g.box(0,s*(run/2-.071),.791,w+.138,.261,.062,STEEL)
                g.box(s*(w/2-.071),0,.791,.261,run+.112,.062,STEEL)
        if kind=='court':
            # Two staggered eaves with ridges, corner covers and roof tile seams.
            for k in (-1,1):
                with g.at(k*w/4,0,.09):
                    x=w/4+.439
                    y=run/2+.432
                    h=3.42+.341*k
                    cut=x*.496
                    for s in (-1,1):
                        g.face([(-x,s*y,0),(x,s*y,0),(cut,0,h),(-cut,0,h)],TILE)
                        g.face([(s*x,-y,0),(s*x,y,0),(s*cut,0,h)],TILE)
                        for j in range(1,34):
                            t=j/34
                            g.box(0,s*y*(1-t),h*t,2*(x*(1-t)+cut*t),.073,.059,'tile:#42474a')
                            g.box(s*(x*(1-t)+cut*t),0,h*t,.072,2*y*(1-t),.057,'tile:#393f43')
                        for b in (-1,1):
                            g.beam((s*x,b*y,.041),(s*cut,0,h),.103,'tile:#706d69',10)
                    g.beam((-cut-.097,0,h),(cut+.097,0,h),.113,'tile:#6a6a67',12)
        else:
            for j in range(4):
                x=(j-1.5)*2.028
                bevel(g,x,-2,.811,1.697,2.049,1.431,.027,'metal:#b8b6aa')
                for s in (-1,1):
                    g.cyl(x,-2+s*.47,1.527,.397,.032,BLACK,16)
                    for k in range(5):
                        g.box(x,-2+s*.47,1.555,.754,.036,.022,STEEL,k*pi/5)
                for k in range(8):
                    g.box(x,-3.028,.441+k*.119,1.601,.072,.062,STEELBLUE)


def stairs(g,w,deep,back,level,count,old,kind):
    palette=['granite:#b1a99e','granite:#bcb3a8','granite:#c6beb2','granite:#a9a297']
    rng=Random(562)
    for i in range(count):
        h=(level-.038)/count
        d=deep if i==0 else .363
        y=back-d/2
        z=level-i*h
        g.box(0,y,.5*z-.008,w,d,z-.022,'stone:#817b71')
        n=round(w/.912)
        ww=w/n
        for j in range(n):
            x=(j+.5-.5*n)*ww
            g.box(x,y-.008,z-.017,ww-.004,d+.011,.033,rng.choice(palette))
        for j in range(3):
            g.box(0,back-d+.046+j*.018,z+.0007,w,.007,.002,'stone:#5b5750')
        g.box(0,back-d-.017,z-.029,w,.021,.017,'steel:#908d83')
        back-=d
    g.box(0,back-.094,.038,w,.134,.017,BLACK)
    for i in range(int(w/.067)):
        g.box(-w/2+.033+.067*i,back-.094,.049,.017,.139,.012,STEEL)
    if not old and kind=='outlet':
        for x in (-11.262,1.542,11.467):
            for s in (-1,1):
                g.box(x+s*.861,back-.828,.234,.072,.504,.389,BLACK)
            for j in range(6):
                bevel(g,x,back-1.087+j*.093,.434,2.143,.087,.056,.009,'wood:#805336')


def shop_front(g,w,h,doors,frame,metal,opened=True,shared_left=False):
    # Doors are actual hinged leaves. The clear width is measured with both doors swung out.
    if not doors:bay(g,w,h,frame,0);return
    walls=[-w/2]+[(a+b)/2 for a,b in zip(doors,doors[1:])]+[w/2]
    for j,(a,b) in enumerate(zip(walls,walls[1:])):
        pos=doors[j]-(a+b)/2
        with g.at((a+b)/2,0):
            bay(g,b-a,h,frame,1.986,2.69,opened,metal,offset=pos,shared_left=shared_left or j>0)


def billboard(g,w,z,h,c):
    g.box(0,-.131,z,w,.326,h,c)
    for s in (-1,1):
        g.box(0,-.286,z+s*(h/2-.034),w,.089,.047,STEEL)
        g.box(s*(w/2-.018),-.288,z,.039,.061,h,BLACK)
    for k in range(max(1,int(w/2))):
        g.cyl((k+.5-int(w/2)*.5)*2,-.126,z-h/2-.007,.054,.021,LIGHT,10)


def court(g,w,d,old):
    if old:
        signs=['屈臣氏','时尚莱迪','','']
        colors=['metal:#128e83','metal:#296c9c','metal:#3f434a','wood:#824d2e']
    else:
        signs=['','','','']
        colors=['metal:#4b6866','metal:#4c5a6b','metal:#bfada0','wood:#905748']
    z=.128
    front=2.328
    lines=(-w/2+.215,-6.73,.244,10.712,w/2-.215)
    doors=(-15.443,-3.284,5.439,16.79)
    g.group('F3 · 福地内院 · 首层开口与沿街招牌')
    for j,(a,b) in enumerate(zip(lines,lines[1:])):
        u=(a+b)/2
        ww=b-a
        with g.at(u,front,z):
            shop_front(g,ww,2.936,[doors[j]-u],DARK,STEEL if j!=3 else WARM,shared_left=j>0)
            billboard(g,ww,3.452,1.011,colors[j])
            if signs[j]:
                lettering(g,signs[j],0,-.304,3.488,.879*len(signs[j]),.681,
                          'screen:#fffef4',.043,STEEL)
            if j==0:
                g.box(0,-.311,3.083,ww-.337,.026,.046,'metal:#dbc9a1')
                if old:lettering(g,'watsons',-3.223,-.305,3.52,2.596,.58,WHITE,.043,STEEL)
        g.box(a,front-.132,2.182,.284,.418,4.331,CREAMSTONE)
    for s in (-1,1):
        with g.at(s*17.44,front,3.154):
            canopy(g,5.433,1.509,4)
    # V2 F04 supplies the bowed slab and square supports. These pieces sit behind it.
    g.group('F3 · 福地内院 · 白墙灰瓦与三列蓝窗')
    with g.at(0,3.258):
        upper_bay(g,w,4.319,WALL)
        for s in (-1,1):
            g.box(s*(w/2-.075),-.497,6.115,.136,.977,3.725,WALL)
        g.box(0,-.174,4.384,w,.48,.124,WALL)
        for u in (-16.83,16.83):
            for j in range(8):
                g.box(u,-.258,4.532+j*.076,6.335,.143,.033,'metal:#68696a')
    with g.at(0,front):
        upper_bay(g,w,8.103,WALL)
    for j in range(3):
        u=-11.887+j*1.579
        g.box(u,2.139,9.645,1.546,.647,2.921,'smoked:#427994')
        for k in (-1,1):
            g.box(u+k*.756,2.143,9.605,.055,.715,3.01,'metal:#718a9b')
        for zz in (8.149,9.371,10.622,11.193):
            g.box(u,2.14,zz,1.578,.756,.073,WHITE)
    g.group('F3 · 福地内院 · 红色带铺装推演')
    for i in (-1,1):
        g.box(-14.262,-3.558,.038,8.996,.34,.011,'tile:#ac5948',i*.935)
    g.box(0,1.114,.048,w,2.499,.024,'stone:#a9a699')
    stairs(g,w,2.262,front,z,1,old,'court')
    return lines,doors


def outlet(g,w,d,old):
    front=.293
    level=.452
    x0=-w/2+.204
    x1=4.134
    x2=w/2-.205
    lines=(x0,x1,x2)
    g.group('F3 · 人民路北沿西段 · 台阶与玻璃入口')
    stairs(g,w-.051,1.768,front,level,3,old,'outlet')
    for x in lines:
        g.box(x,front,2.131,.278,.384,4.247,'granite:#87837e')
    for a,b,doors in [(x0,x1,(-8.18,-1.087)),(x1,x2,(8.796,))]:
        u=(a+b)*.5
        with g.at(u,front,level):
            shop_front(g,b-a,3.39,[x-u for x in doors],BLACK,STEEL,shared_left=a!=x0)
        g.box(u,.095,3.927,b-a,.525,.216,BLACK)
    if old:
        g.group('F3 · 人民路北沿西段 · 无字界面推演')
        with g.at(0,front):
            for z in (4.32,8.10):upper_bay(g,w,z,'stone:#c5c0ad')
        with g.at(0,front,4.012):
            canopy(g,w,1.914,16)
            g.box(0,-1.995,.417,w,.289,.812,'metal:#484744')
            for z in (0.,.798):
                g.box(0,-2.157,z,w,.06,.021,WARM)
    else:
        g.group('F3 · S-I8 · 京东奥莱红方牌与相邻 HLA')
        uw=x1+w/2
        u=(x1-w/2)*.5
        with g.at(u,0):
            g.box(0,-.17,8.128,uw,.886,8.101,'metal:#811511')
            for j in range(13):
                for k in range(6):
                    g.box((j-6)*uw/13,-.648,4.762+k*1.352,uw/13-.009,.079,1.343,
                          'paint:#c61924' if k%3 else 'paint:#c61b23')
            g.box(0,-.364,12.254,uw+.043,.768,.144,'metal:#8e111d')
            lettering(g,'京东奥莱',0,-.692,8.378,13.303,3.119,WHITE,.178,'metal:#d9d8d5')
            g.box(0,-1.342,4.272,uw,3.129,.847,'paint:#c21821')
            g.box(0,-1.399,3.837,uw-.134,2.914,.039,'metal:#aa141d')
            g.box(0,-2.912,4.68,uw+.016,.041,.023,'metal:#ce6561')
            lettering(g,'京东奥莱',0,-2.918,4.28,3.488,.613,'screen:#fffcf2',.042)
            for i in range(15):
                for y in (-2.43,-.558):
                    g.cyl((i-7)*1.137,y,3.807,.066,.043,LIGHT,10)
        uw=w/2-x1
        with g.at((w/2+x1)*.5,0):
            g.box(0,-.156,8.158,uw,.847,8.093,'metal:#29333d')
            for j in range(39):
                x=(j-19)*uw/39
                g.box(x,-.703,8.188,.089,.321,7.944,'metal:#97a19f')
                g.box(x,-.864,8.188,.029,.022,7.946,STEEL)
            lettering(g,'HLA',0,-.892,8.227,5.844,2.239,WHITE,.155,STEEL)
            g.box(0,-.793,4.107,uw,2.053,1.029,'paint:#1b4880')
            lettering(g,'HLA 海澜之家',0,-1.829,4.144,uw-.98,.738,'screen:#fbfbff',.043)
            g.box(0,-.838,3.589,uw-.199,1.834,.091,WHITE)
            for i in range(7):g.cyl((i-3)*1.229,-1.342,3.535,.068,.039,LIGHT,10)
        outlet_finish(g,w,x1)
    return lines,(-8.18,8.796)


def gold_lattice(g,w):
    wood='wood_z:#50332c'
    red='paint:#a3362a'
    g.box(0,-.21,8.161,w,.939,7.688,'smoked:#322e2b')
    for s in (-1,1):
        x=s*(w/2-.25)
        g.cyl(x,-.777,4.947,.181,9.574,red,24)
        for z in (.281,.453,4.419,7.779,9.446,9.611):
            g.cyl(x,-.777,z,.211,.089,WARM,24)
        g.cyl(x,-.777,.338,.246,.295,'granite:#6b6460',24)
        g.box(x,-.778,9.631,.523,.631,.252,wood)
    for k in range(31):
        g.box((k-15)*(w-.611)/31,-.713,6.557,.057,.083,3.857,wood)
    for k in range(12):
        g.box(0,-.729,4.793+k*.317,w-.61,.092,.051,BEAM)
    for z in (4.692,8.428):
        g.box(0,-.815,z,w,.325,.63,'wood:#3e3029')
        for j in range(12):
            x=(j-5.5)*(w-.368)/12
            # Continuous right-angled fret over the gold band.
            path=[(-.279,-.202),(-.279,.21),(.262,.21),(.262,-.133),
                  (-.117,-.133),(-.117,.068),(.121,.068)]
            for (a,b),(u,v) in zip(path,path[1:]):
                g.box(x+(a+u)/2,-.992,z+(b+v)/2,abs(u-a)+.038,.053,abs(b-v)+.033,
                      'wood:#926743')
    for k in range(5):
        g.box(0,-.787-.121*k,9.66+.115*k,w+.247*k,.492+.228*k,.119,'wood:#51382c')
    for j in range(26):
        x=(j-12.5)*(w+.858)/26
        g.beam((x,-1.996,10.249),(x,-.391,10.737),.087,TILE,10)
        g.beam((x,-2.021,10.246),(x,-1.956,10.269),.093,'tile:#71634e',12)


def gold(g,w,d,old):
    z=.184
    front=.264
    lines=(-w/2+.194,-13.12,-7.593,1.234,7.131,15.21,w/2-.201)
    doors=[]
    g.group('F3 · 人民路北沿中段 · 橱窗和沿街铺面')
    stairs(g,w-.045,1.854,front,z,1,old,'gold')
    names=('森马','D·F','老凤祥银楼','意尔康','宝灵珠宝','')
    colors=('metal:#303939','metal:#414144','bronze:#d2a145','paint:#ba2d2b',
            'metal:#713529','metal:#5e6466')
    for j,(a,b) in enumerate(zip(lines,lines[1:])):
        u=(a+b)/2
        ww=b-a
        doors.append(u)
        g.box(a,front,2.161,.227,.393,4.294,'granite:#6a615e')
        with g.at(u,front,z):
            shop_front(g,ww,2.963,[0],DARK,WARM if j in (2,4) else STEEL,shared_left=j>0)
            c='metal:#484847' if old else colors[j]
            billboard(g,ww,3.502,1.137,c)
            if not old and names[j]:
                lettering(g,names[j],0,-.312,3.529,min(ww-.311,len(names[j])*1.174),.798,
                          'paint:#5a2918' if j==2 else ('bronze:#f7ca71' if j==4 else WHITE),.071)
            if j in (4,5) or old:
                prev=max(3,round((a-lines[j-1])/1.6)) if (old and j>0) or j==5 else 0
                with g.at(0,0,2.939):
                    canopy(g,ww,1.804,max(3,round(ww/1.6)),prev)
        if old or j not in (0,2):
            with g.at(u,front):
                for h in (4.32,8.1):
                    upper_bay(g,ww,h,'stone:#cca989')
        elif j==2:
            with g.at(u,0):
                gold_lattice(g,ww)
        else:
            with g.at(u,0):
                g.box(0,-.219,8.251,ww,.924,7.891,'smoked:#344148')
                for i in range(10):
                    g.box((i-4.5)*(ww-.116)/9,-.721,8.244,.085,.113,7.837,'metal:#656d70')
                for i in range(8):
                    g.box(0,-.738,4.415+i*1.081,ww,.122,.076,'metal:#5c6467')
                lettering(g,'SEMIR',0,-.808,8.182,ww-.958,1.66,WHITE,.119)
    if not old:jeweller_finish(g)
    return lines,doors


CREAMSTONE='stone:#e0dbce'


def shell(g,w,d,kind):
    z,front,entry={'court':(.128,2.328,.063),'outlet':(.452,.293,-1.47),
                   'gold':(.184,.264,-1.594)}[kind]
    g.group('F3 · '+NORTH[kind]+' · 建筑基底和楼板推演')
    plinth(g,w,d,entry,z,front)
    outside(g,w,d,front,kind)
    roof(g,w,d,front,kind)
    return z,front


def shop(g,w,d,kind,old):
    z,front=shell(g,w,d,kind)
    lines,doors={'court':court,'outlet':outlet,'gold':gold}[kind](g,w,d,old)
    depth={'court':10.62,'outlet':17.22,'gold':10.32}[kind]
    with g.at(0,front,z):
        g.group('F3 · '+NORTH[kind]+' · 铺内分隔与天花推演')
        for x in lines:partition(g,x,0,depth,4.017-z)
        g.box(0,depth,2-z/2,w-.298,.168,4.-z,WALL)
        g.box(0,depth-.071,.076,w-.38,.066,.152,STEELBLUE)
        for j,(a,b) in enumerate(zip(lines,lines[1:])):
            with g.at((a+b)/2,0):
                fixtures.fit(g,kind,j,b-a,depth,4.012-z,doors[j]-(a+b)/2,old)

"""South frontage on Renmin Road. Neutral tenant studies, not a tenancy survey.

The frame is the V2 control line, not the slightly mitred coordinates of
individual paving slabs. Local +X points west and +Y into the shop.
"""
from math import sin, cos, pi
from random import Random

from district import station
from south_merchandise import furniture, pendant, condenser, vitrine, specials
from fudi_forms import bevel, lettering
from fudi_glazing import bay, canopy, BLACK, WARM, STEEL
from fudi_fixtures import light_grid, tiled, fashion, jewelry, footwear, cafe

# station, depth, stories, bays counted east -> west. Keep the old street ends.
ROWS = [(169,32,4,(9.30,9.95,8.20,9.55)),
        (216,30,4,(10.45,9.15,11.65,10.30,9.45)),
        (259,22,3,(9.35,10.60,9.05))]
REPLACE = ('20 · 进贤街东南','20 · 南街商铺','20 · 沿街零售')
BLOCKS = ('西','中','东')
KIND = ('fashion','jewel','shoe','cafe','shoe','fashion','cafe','jewel','fashion',
        'fashion','jewel','shoe')
LABEL = {'fashion':'服 饰','jewel':'金 饰','shoe':'鞋 履','cafe':'茶 饮'}
FLOOR = .405
FRONT = .365
CEIL = 3.47
# Do not use a street name, chain, address or logo as evidence for these bays.
STONE = 'granite:#988b80'
TRIM = 'metal:#797870'
LIGHT = 'opal:#fff2d6'
PALE = 'plaster:#d5cfbf'
WALL = ('plaster:#cdbda8','tile:#b9b4a8','plaster:#c7c2b7','tile:#a6a29b')
PANEL = ('paint:#39444a','paint:#832a20','paint:#2b4546','metal:#705141',
         'paint:#d1c7ac','metal:#514f4e','paint:#435951','paint:#79382b',
         'paint:#454849','metal:#685956','paint:#764134','paint:#29383d')


def frame(i):
    x,y,a = station(ROWS[i][0],-19)
    return x,y,a+pi


def xyz(i,point):
    x,y,a = frame(i)
    u,v,h = point
    return (x+u*cos(a)-v*sin(a),y+u*sin(a)+v*cos(a),h)


def view(i,p,q,lens,aspect=1.6):
    return (xyz(i,p),xyz(i,q),lens,aspect)


X = -sum(ROWS[0][3])/2 + ROWS[0][3][0] + ROWS[0][3][1]/2
CAMERAS = {
    'south_west': view(0,(21.92,-10.15,1.67),(-3.83,.59,4.61),26.5),
    'south_middle': view(1,(13.72,-11.7,1.68),(-4.36,1.74,4.35),25.6),
    'south_east': view(2,(-16.31,-11.28,1.68),(1.28,.16,4.89),26.5),
    'south_entry': view(0,(X+1.37,-7.41,1.68),(X,.83,2.48),28.3),
    'south_display': view(0,(X+2.834,-.985,1.831),(X+3.14,1.07,1.664),41.5,1.5),
    'south_inside': view(0,(X+.12,2.21,2.012),(X-2.98,6.16,1.603),27.,1.5),
    'south_return': view(0,(X-1.25,4.43,1.985),(X+.5,-3.74,1.592),24.),
    'south_tea': view(0,(13.29,-4.311,1.681),(13.73,1.27,1.901),24.7),
    'south_cases': view(0,(X-1.913,5.132,1.824),(X-3.482,5.234,1.364),43.,1.5),
    'south_sill': view(0,(X+2.19,-1.804,.716),(X+.97,.44,.651),42.),
}
PATHS = {'south_walk':[
    view(0,(X+u,y,z),(X+aim,depth,focus),mm)[:3]
    for u,y,z,aim,depth,focus,mm in [
        (2.62,-7.84,1.65,-1.07,.36,2.53,26.5),
        (.51,-2.03,1.65,-.14,1.76,1.84,26.),
        (.11,-1.42,1.65,-.07,2.51,1.88,25.),
        (.03,-.441,2.025,-.08,3.52,1.865,25.),
        (0,.732,2.025,-.36,4.74,1.78,25.5),
        (.21,2.64,2.025,-2.43,5.78,1.586,26.),
        (.46,4.81,2.025,-3.27,6.52,1.472,30.)]]}


def threshold(g,w,red):
    # Three 125 mm stone risers on the 1.50 m apron. The platform continues
    # to the glazing setback. The public surface remains at +30 mm.
    g.box(0,-.75,-.054,w,1.5,.156,'concrete:#746e63')
    for k in range(3):
        start = -1.392 + k*.334
        end = start+.334 if k<2 else FRONT-.001
        z = .155+k*.125
        colour = 'granite:#963d34' if red else 'granite:#a39687'
        g.box(0,(start+end)*.5,z/2-.021,w-.003,end-start-.002,z-.018,STONE)
        n = round(w/.827)
        # Recessed bedding in the four-millimetre joints. The old trial
        # left all 30 mm to the bottom of the tread open in each seam.
        for j in range(1,n):
            g.box((j/n-.5)*w,(start+end)*.5-.009,z-.016,
                  .004,end-start+.008,.026,'concrete:#655552')
        for j in range(n):
            x = ((j+.5)/n-.5)*w
            bevel(g,x,(start+end)*.5-.009,z-.015,w/n-.004,end-start+.013,.03,.003,colour)
        for v in (.038,.052,.066):
            g.box(0,start+v,z+.0004,w-.015,.005,.0008,'stone:#675e53')
        g.box(0,start-.002,z-.081,w-.005,.008,.096,colour)
    # Small channel drain before the step. Avoid overlapping the main paving.
    for j in range(round(w/.52)):
        span = w/round(w/.52)
        x = -w*.5+(j+.5)*span
        g.box(x,-1.447,.026,span-.003,.087,.005,BLACK)
        for k in range(17):
            g.box(x+span*(k-8)/17,-1.447,.029,span/28,.078,.004,TRIM)


def window(g,w,h,rng,frame_mat,modern):
    # Recessed real apertures with dark returns, a projecting sill, a header,
    # independent upper lights and occasional blinds set back behind the glass.
    glass = 'smoked:#849fa2' if modern else 'glass:#b3c3bd'
    g.box(0,.219,h/2,w-.046,.012,h-.064,glass)
    g.box(0,.763,h/2,w+.01,.045,h+.023,rng.choice(
        ('paint:#344145','paint:#4c5356','paint:#383536','fabric:#796c5d')))
    for sign in (-1,1):
        g.box(sign*(w/2-.025),.19,h/2,.05,.114,h,frame_mat)
        g.box(sign*(w/2-.052),.18,h/2,.009,.022,h,'rubber:#292724')
        g.box(sign*(w/2-.016),.487,h/2,.032,.485,h,TRIM)
    for zz in (.033,h-.033,h-.509):
        g.box(0,.187,zz,w-.096,.116,.056,frame_mat)
        g.box(0,.123,zz,w-.108,.018,.016,TRIM)
    for x in (-.196*w,.189*w):
        g.box(x,.193,(h-.509)/2,.041,.095,h-.562,frame_mat)
    g.box(0,.108,-.04,w+.091,.468,.08,STONE)
    g.box(0,.089,h+.036,w+.119,.384,.072,TRIM)
    if rng.random()<.69:
        n = rng.randint(8,26)
        for k in range(n):
            g.box(.006,.316,h-.131-k*.068,w-.122,.047,.047,
                  'metal:#b4b6a9' if modern else 'wood:#988171')
        for s in (-.28,.28):
            g.cyl(s*w,.312,h-n*.034-.076,.006,n*.068,'fabric:#9f9884',6)

def upper(g,w,d,n,k,rng,modern):
    height = (3.62,3.71,3.58,3.73)[k%4]
    z = 4.945
    wall = WALL[k%4]
    top = z+(n-1)*height
    # Floorplates are closed at the back. The upper storeys are envelope only.
    g.box(0,(d+.831)/2,(z+top)/2,w-.008,d-.831,top-z,wall)
    bays = 3 if w<10.4 else 4
    pitch = w/bays
    for floor in range(n-1):
        base = z+floor*height
        bottom = base+.734+(k%3)*.052
        ht = 2.102 if k%2 else 2.215
        g.box(0,.437,(base+bottom)/2,w-.008,.788,bottom-base,wall)
        g.box(0,.437,(base+height+bottom+ht)/2,w-.008,.788,base+height-bottom-ht,wall)
        g.box(0,-.048,base+.135,w-.012,.205,.159,STONE)
        g.box(0,-.129,base+.052,w-.009,.11,.018,TRIM)
        for j in range(bays):
            u = -w/2+(j+.5)*pitch
            aperture = pitch-(.654 if k%3 else .823)
            pier = (pitch-aperture)/2
            for sign in (-1,1):
                g.box(u+sign*(pitch-pier)/2,.437,bottom+ht/2,pier-.002,.788,ht,wall)
            with g.at(u,0,bottom):
                window(g,aperture,ht,rng,BLACK if k%3 else TRIM,modern)
            if (k*7+floor*5+j*2)%11 < (1 if modern else 2) and k not in (1,7,10):
                condenser(g,u,base+.339,modern)
            if modern and k in (1,7,10):
                # Vertical metal fins grouped beside the window jamb.
                for off in (-.14,0,.14):
                    g.box(u+aperture/2+.254+off,-.132,base+height*.5+.132,
                          .048,.244,height-.13,'metal:#ae8c59')
        # Split mortar beds, so the joint does not cross a pane.
        for b in (.404,height-.286):
            g.box(0,.039,base+b,w-.012,.014,.012,TRIM)
    g.box(0,d/2,top+.112,w-.006,d,.224,'concrete:#888379')
    g.box(0,.196,top+.517,w-.012,.326,.681,wall)
    g.box(0,.079,top+.892,w-.015,.548,.071,'metal:#8b8273')
    g.box(0,d-.15,top+.446,w-.016,.247,.512,wall)
    for sign in (-1,1):
        g.box(sign*(w/2-.073),d/2,top+.483,.135,d-.712,.539,wall)
    # One downpipe per construction bay. Two short offsets clear the bands.
    x = -w*.5+.203
    for zz in (4.965,top+.464):
        g.beam((x,.055,zz),(x,-.248,zz),.047,TRIM,12)
    g.cyl(x,-.248,(top+5.429)*.5,.047,top-4.501,TRIM,12)
    for j in range((n-1)*2):
        zz = z+.87+j*height/2
        g.cyl(x,-.248,zz,.056,.037,STEEL,16)
        g.box(x,-.092,zz,.024,.238,.033,STEEL)


def fascia(g,w,k,kind,modern):
    panel = PANEL[k] if modern else ('metal:#695449','paint:#55423c','metal:#33404b')[k%3]
    gilded = kind=='jewel'
    face = WARM if gilded else TRIM
    # Cap, edge return, reveal, recessed point lights and separate fascia panels.
    g.box(0,.246,4.37,w-.006,1.018,1.148,BLACK)
    n = max(4,round(w/1.24))
    for j in range(n):
        g.box(((j+.5)/n-.5)*w,-.31,4.398,w/n-.009,.089,1.044,panel)
    for zz in (3.859,4.934):
        bevel(g,0,-.219,zz,w-.004,.418,.059,.007,face)
    g.box(0,-.194,3.806,w-.004,.565,.043,face)
    for j in range(n+1):
        x = (j/n-.5)*(w-.705)
        g.cyl(x,-.244,3.776,.071,.022,BLACK,16)
        g.cyl(x,-.244,3.763,.053,.006,LIGHT,16)
    if gilded:
        for side in (-1,1):
            for j in range(10):
                x = side*(w/2-.151-j*.084)
                g.box(x,-.373,4.395,.039,.083,.963,WARM)
    elif k%2==0:
        with g.at(0,-.365,3.577):
            canopy(g,w-.021,1.007,n)
    else:
        g.box(0,-.508,3.684,w-.02,.859,.123,panel)
        g.box(0,-.939,3.639,w-.02,.046,.151,face)
    # These letters label the model programme only. No inferred logos.
    if modern:
        g.group('S3 · 2025 · 品类示意字 · 非历史店名')
        lettering(g,LABEL[kind].replace(' ',''),0,-.358,4.434,1.612,.687,
                  'screen:#fff4d1' if gilded else 'opal:#f4f1dd',.066,face)
        for side in (-1,1):
            g.box(side*1.68,-.385,4.396,1.124,.057,.026,face)
    else:
        # Unlettered twin trim on earlier panels because the tenants are unknown.
        for zz in (4.034,4.778):
            g.box(0,-.369,zz,w-2.461,.024,.022,face)

def shop(g,block,k,w,d,n,modern):
    kind = KIND[k]
    name = 'S3 · 南侧'+BLOCKS[block]+'段 · %02d · '%(k+1)
    rng = Random(851+k)
    # Under-stage infill stops at a 10.6 m deep modelled front room.
    deep = 10.6
    rear = FRONT+deep
    g.group(name+'首层壳体与踏步')
    g.box(0,d*.5,FLOOR*.5-.042,w-.004,d,FLOOR+.064,STONE)
    g.box(0,(d+rear)*.5,2.6675,w-.005,d-rear,4.555,PALE)
    g.box(0,(rear+FRONT)*.5,FLOOR+CEIL+.535,w-.012,deep,1.07,PALE)
    for side in (-1,1):
        g.box(side*(w*.5-.061),rear*.5,2.641,.117,rear,4.608,PALE)
        g.box(side*(w*.5-.095),.146,2.074,.179,.471,3.57,STONE)
        g.box(side*(w*.5-.095),-.099,2.079,.164,.023,3.49,TRIM)
    threshold(g,w,modern and kind=='jewel')
    g.group(name+'分格玻璃与双扇门')
    with g.at(0,FRONT,FLOOR):
        bay(g,w-.355,3.382,frame=WARM if kind=='jewel' else BLACK,
            door_w=2.04,door_h=2.642,opened=True,metal=WARM if kind=='jewel' else STEEL,
            panewidth=1.41 if modern else 1.157)
    g.group(name+'铺内推演 · '+LABEL[kind].replace(' ',''))
    with g.at(0,FRONT,FLOOR):
        clear = w-.289
        g.box(0,deep*.5,-.0035,clear,deep,.017,'concrete:#90877c')
        tiled(g,clear,deep,kind,rng)
        light_grid(g,clear,deep,CEIL,kind,BLACK,rng)
        if kind=='fashion':
            fashion(g,clear,deep,rng,False)
        elif kind=='shoe':
            footwear(g,clear,deep,rng)
        elif kind=='jewel':
            def display(g,velvet,index):
                g.group(name+'丝绒颈托与珠链 · 光顺')
                pendant(g,velvet,index)
                g.group(name+'铺内推演 · 金饰')
            jewelry(g,clear,deep,rng,not modern,display,vitrine)
        else:
            cafe(g,clear,deep,rng,full_chair=True,menu=specials)
        g.group(name+'二次陈设推演')
        furniture(g,kind,clear,deep,Random(1700+k),modern)
        for sign in (-1,1):
            g.area(sign*(clear*.23+.33),.732,3.046,1.695,.644,
                   49. if modern else 41.,3850 if kind!='jewel' else 3330)
    g.group(name+'雨棚及招牌底板')
    fascia(g,w,k,kind,modern)
    g.group(name+'上层窗、窗台与收边推演')
    upper(g,w,d,n,k,rng,modern)


def build(g,year):
    k = 0
    for i,(_,depth,levels,widths) in enumerate(ROWS):
        x,y,a = frame(i)
        assert abs(sum(widths)-(37,51,29)[i])<1.e-6
        start = -sum(widths)*.5
        with g.at(x,y,0,a):
            for width in widths:
                with g.at(start+width/2,0):
                    shop(g,i,k,width,depth,levels,year=='2025')
                start += width
                k += 1

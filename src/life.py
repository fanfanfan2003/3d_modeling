"""Public-space details in metres, all local origins on finished pavement.
The metro colour follows RMG Palette. Architecture and props are illustrative.
"""
from math import cos, sin, tau
import random


IRON = "#394349"
STEEL = "#84969a"
BRONZE = "#74614b"
GOLD = "#c19455"
WARM = "#fff1c2"
PAPER = "#e9e4d9"
INK = "#232832"


def lamp(g, classic=False):
    """Paired lantern on an ornamental post, or a cantilevered LED street light."""
    dark = "#3d403b" if classic else "#657079"
    g.cyl(0, 0, .12, .205, .24, dark, 8, .165)
    g.cyl(0, 0, .48, .145, .52, dark, 8, .102)
    g.cyl(0, 0, .76, .12, .075, GOLD if classic else STEEL, 8)
    if classic:
        g.cyl(0, 0, 2.12, .086, 2.72, dark, 8, .057)
        g.cyl(0, 0, 3.49, .11, .13, GOLD, 8, .057)
        g.ball(0, 0, 3.62, .081, .081, .12, dark, 6)
        g.box(0, 0, 3.22, 1.68, .07, .078, dark)
        for s in (-1, 1):
            x = .67*s
            g.beam((0, 0, 2.80), (x, 0, 3.21), .029, dark, 5)
            g.cyl(x, 0, 3.35, .052, .22, dark, 6, .096)
            g.cyl(x, 0, 3.46, .16, .058, GOLD, 6)
            g.cyl(x, 0, 3.69, .142, .41, WARM, 6, .182)
            g.cyl(x, 0, 3.96, .245, .16, dark, 6, .045)
            g.cyl(x, 0, 4.09, .046, .10, GOLD, 6, .01)
    else:
        g.cyl(0, 0, 3.12, .087, 4.82, dark, 8, .052)
        g.beam((0, 0, 5.45), (0, -.61, 5.82), .055, dark, 6)
        g.beam((0, -.61, 5.82), (0, -1.40, 6.), .05, dark, 6)
        g.box(0, -1.5, 6., .30, .73, .12, dark)
        g.box(0, -1.51, 5.93, .25, .67, .045, WARM)


def bench(g):
    """Slatted bench with steel arm rests. Seated people face -Y."""
    for s in (-1, 1):
        x = s*.738
        for y in (-.19, .19):
            g.box(x, y, .29, .061, .058, .57, IRON)
        g.box(x, 0, .395, .083, .543, .057, IRON)
        g.box(x, 0, .59, .053, .46, .047, IRON)
        g.beam((x, .18, .36), (x, .303, .866), .032, IRON, 5)
    for j in range(5):
        g.box(0, .106*(j-2), .45, 1.86, .093, .058, "#ac7048")
    for j in range(3):
        g.box(0, .20+.026*j, .589+.11*j, 1.86, .047, .091, "#975d39")


def person(g, idx):
    """Pedestrian mid-stride towards -Y. Vary scale, arm swing, bags and hats."""
    rng = random.Random(idx)
    coat = rng.choice(("#a74433", "#e7a54f", "#d1d6ca", "#619594", "#485b78",
                       "#7b535b", "#eee7d9", "#232f40", "#aa835f", "#77a4bd"))
    pants = rng.choice((INK, "#34516a", "#7c766e", "#c4ad8a", "#444752"))
    skin = rng.choice(("#e7b081", "#b48061", "#daa882", "#e5b696"))
    shoes = rng.choice((PAPER, INK, "#624538"))
    hair = rng.choice(("#271f1c", "#251f20", "#463633", "#423832"))
    h = rng.uniform(.904, 1.07)
    stride = rng.uniform(-.28, .28)
    def link(p, q, r, c):
        g.beam(tuple(a*h for a in p), tuple(a*h for a in q), r*h, c, 5)
    # Hip and shoulder rings give clothes a taper without a high-poly body.
    rings = [(.87, .156, .111, 0), (1.032, .146, .105, -.015),
             (1.34, .194, .121, -.043), (1.406, .098, .082, -.051)]
    def pt(i, j):
        z, rx, ry, off = rings[i]
        t = j*tau/6
        return (rx*cos(t)*h, (off+ry*sin(t))*h, z*h)
    for j in range(6):
        for i in range(3):
            g.face([pt(i,j), pt(i,j+1), pt(i+1,j+1), pt(i+1,j)], coat)
    for s in (-1, 1):
        step = s*stride
        offset = max(0, step*.33)
        knee = (.083*s, step*.40-.056, .50+offset)
        link((.079*s, 0, .90), knee, .077, pants)
        link(knee, (.095*s, step, .091+offset), .059, pants)
        g.box(.096*s*h, (step-.048)*h, (.054+offset)*h, .117*h, .23*h, .10*h, shoes)
        elbow = (.237*s, -.27*step+.038, 1.046)
        hand = (.222*s, -.67*step-.091, .80+abs(step)*.18)
        link((.157*s, -.027, 1.335), elbow, .067, coat)
        link(elbow, hand, .048, skin if idx%3 == 0 else coat)
        g.ball(hand[0]*h, hand[1]*h, (hand[2]-.031)*h, .047*h, .049*h, .073*h, skin, 5)
    g.cyl(0, -.051*h, 1.44*h, .056*h, .136*h, skin, 6)
    g.ball(0, -.065*h, 1.559*h, .104*h, .119*h, .142*h, skin, 6)
    g.ball(0, -.041*h, 1.627*h, .116*h, .125*h, .098*h, hair, 6)
    if idx%7 == 0:
        g.cyl(0, -.082*h, 1.659*h, .176*h, .021*h, GOLD, 9)
        g.cyl(0, -.051*h, 1.706*h, .119*h, .094*h, GOLD, 9, .094*h)
    elif idx%3 == 1:
        g.ball(0, .052*h, 1.491*h, .126*h, .077*h, .204*h, hair, 6)
    if idx%4 == 2:
        g.box(0, .112*h, 1.165*h, .264*h, .125*h, .326*h, BRONZE)
        g.box(0, .18*h, 1.09*h, .227*h, .064*h, .137*h, GOLD)
    elif idx%4 == 3:
        x, y, z = (v*h for v in hand)
        g.box(x, y, z-.30*h, .155*h, .31*h, .299*h, PAPER)
        for d in (-.096, .096):
            g.beam((x,y,z), (x,y+d*h,z-.17*h), .011, BRONZE, 4)


def bike(g, idx):
    """Compact step-through electric scooter facing +X. Wheel centres 1.17 m apart."""
    body = ("#a74a45", "#e6d6af", "#5b7d7c", "#8a9dab", "#d3dad5", "#df9844")[idx % 6]
    for x in (-.585, .585):
        for r, w, color in ((.245,.108,INK), (.188,.117,STEEL), (.145,.120,IRON), (.066,.132,STEEL)):
            g.beam((x,-w/2,.245), (x,w/2,.245), r, color, 12 if r>.18 else 8)
    g.box(-.03, 0, .265, .86, .365, .114, body)
    g.box(-.01, 0, .334, .64, .35, .028, IRON)
    g.box(-.45, 0, .55, .49, .36, .307, body)
    g.box(-.468, 0, .712, .63, .405, .097, INK)
    g.box(-.623, 0, .787, .31, .39, .056, INK)
    g.box(-.71, 0, .591, .06, .227, .104, "#bd3527")
    g.box(-.75, 0, .475, .039, .23, .105, "#c2d28d")
    for s in (-1,1):
        g.beam((-.585, s*.097,.245), (-.349,s*.097,.586), .033, IRON, 5)
        g.beam((.585,s*.088,.245), (.372,s*.088,.855), .032, STEEL, 5)
    g.beam((.29,0,.303), (.353,0,.781), .134, body, 7)
    g.beam((.391,0,.716), (.313,0,1.01), .032, IRON, 6)
    g.beam((.31,-.32,1.), (.31,.32,1.), .023, INK, 6)
    g.beam((.32,0,.976), (.447,0,.976), .099, body, 8)
    g.beam((.441,0,.976), (.457,0,.976), .076, WARM, 8)
    if idx%2:
        g.box(.571, 0, .764, .234, .326, .18, IRON)
        g.box(.571, 0, .853, .24, .342, .034, STEEL)


def metro(g):
    """Concept entrance to Zhongshan Park. Flat-ground model stops at the portal."""
    red = "#ee2737"  # RMG Palette wx1 / S1
    stone, glass, frame = "#a9a499", "#577984", "#495760"
    g.box(0,0,.095,5.96,11.99,.18,stone)
    g.box(0,.81,.202,5.16,10.18,.042,INK)
    for i in range(5):
        g.box(0,-5.81+i*.334,.19,5.37,.13,.021,"#d7ad63")
    for s in (-1,1):
        x = s*2.75
        g.box(x,0,.53,.421,11.98,1.06,stone)
        g.box(x,0,1.056,.465,11.994,.081,frame)
        g.box(x,.05,2.015,.071,11.8,1.89,glass)
        for j in range(7):
            g.box(x,-5.81+j*1.94,2.06,.208,.13,2.133,frame)
        for x1 in (s*2.41, s*.36):
            g.box(x1, .408, .601, .142, 9.44, .857, STEEL)
            g.box(x1, .408, 1.021, .168, 9.45, .071, INK)
        g.box(s*1.375, 0, 2.975, .09, 11.4, .055, WARM)
    # A shallow pitched canopy, mullions, back wall and a dark tunnel opening.
    g.box(0,5.83,1.704,5.58,.16,3.04,glass)
    g.box(0,3.63,1.54,5.294,.071,2.735,INK)
    for x in (-2.93,0,2.93):
        g.box(x,0,3.155 if x else 3.53,.122,11.987,.124,frame)
    for a, b, h1, h2 in ((-2.93,0,3.155,3.53),(0,2.93,3.53,3.155)):
        g.face([(a,-5.93,h1),(b,-5.93,h2),(b,5.93,h2),(a,5.93,h1)],glass)
        for j in range(7):
            y = -5.81 + 1.94*j
            g.beam((a,y,h1),(b,y,h2),.068,frame,6)
    g.box(0,-5.83,3.117,5.972,.283,.876,frame)
    g.box(0,-5.98,3.493,5.951,.022,.101,red)
    g.text("中山公园",.34,-5.996,3.08,2.16,.452,PAPER)
    g.box(-1.454,-5.976,3.08,.694,.025,.501,red)
    g.text("S1",-1.454,-5.996,3.08,.569,.413,PAPER)

"""Low-poly shop bays. Local storefront plane y=0, street to -Y, dimensions in m.

Shop names are supplied from the scene's POI list. Fixtures and colours are
illustrative, including at a named address. Do not infer occupancy from them.
"""

import random


# Fascia, lettering, joinery and awning. Generic bays carry no invented lettering.
PAPER = "#fff2d9"
INK = "#283035"
WOOD = "#9b6444"
BRASS = "#daa860"
STONE = "#c8b8a4"
LIGHT = "#ffe3a4"
PALETTES = [
    ("#294b4a", PAPER, "#344444", "#427365"),
    ("#ac3932", PAPER, "#6b4334", "#c95a4a"),
    ("#222e33", BRASS, INK, "#667178"),
    (PAPER, "#343a42", WOOD, "#e6ab66"),
    ("#f0cb82", "#603421", WOOD, "#bb5236"),
    ("#784539", "#f5dcaf", "#4b342f", "#9b5143"),
    ("#e4dfd0", INK, "#656668", "#97a8a2"),
    ("#495657", PAPER, INK, "#687a74"),
    ("#313d70", PAPER, "#384750", "#476693"),
    ("#f6e4bf", "#5d4c40", "#826248", "#d19260"),
]
BRANDS = {
    "星巴克": 0, "古茗": 0, "蜜雪": 1, "泸溪河": 5, "瑞幸": 8,
    "喜茶": 6, "达美乐": 8, "鲍师傅": 4, "库迪": 1, "周黑鸭": 4,
    "杨国福": 1, "沪上阿姨": 3, "罗森": 8, "麦当劳": 1, "一点点": 0,
}


def _shade(g, x, width, reach, color, striped):
    """Sloping awning with individual fabric drops, plus two tubular stays."""
    n = 1 if not striped else 2 * int(width / 1.05) + 1
    y = -reach
    z = 2.86 - (reach - .25) * .31
    for j in range(n):
        a = x + width * (j/n - .5)
        b = a + width / n
        fabric = PAPER if j % 2 else color
        g.face([(a, y, z), (b, y, z), (b, -.23, 2.86), (a, -.23, 2.86)], fabric)
        g.face([(a, y, z-.13), (b, y, z-.13), (b, y, z), (a, y, z)], fabric)
    for sign in (-1, 1):
        u = x + sign * (width/2 - .14)
        g.beam((u, -.14, 2.23), (u, y+.03, z-.03), .022, INK, 5)


def _table(g, x):
    g.cyl(x, -1.37, .72, .39, .07, "#e1b97b", 10)
    g.cyl(x, -1.37, .35, .045, .70, INK, 6)
    g.cyl(x, -1.37, .055, .21, .08, INK, 8)
    for side in (-1, 1):
        sx = x + side*.67
        g.box(sx, -1.37, .43, .36, .38, .055, WOOD)
        g.box(sx+side*.16, -1.37, .63, .045, .38, .38, WOOD)
        for dx in (-.13, .13):
            g.box(sx+dx, -1.37, .21, .035, .32, .42, INK)
    g.cyl(x+.08, -1.4, .83, .045, .15, PAPER, 7, .058)


def _menu(g, x, color):
    for dx in (-.295, .295):
        for dy in (-.25, .25):
            g.beam((x+dx, -1.13+dy, .04), (x+dx, -1.13, 1.08), .031, WOOD, 4)
    def strip(xi, w, z, h, d, c):
        y = -1.39 + z*.24 - d
        g.face([(xi, y, z), (xi+w, y, z), (xi+w, y+.24*h, z+h), (xi, y+.24*h, z+h)], c)
    strip(x-.29, .58, .17, .86, .00, INK)
    strip(x-.25, .50, .76, .22, .01, color)
    for j in range(4):
        strip(x-.2, .4-j*.03, .63-.095*j, .025, .01, PAPER)


def _stall(g, x, color):
    """Window counter with trays and upright price cards."""
    g.box(x, -.59, .46, 1.56, .8, .89, color)
    g.box(x, -.59, .92, 1.61, .84, .075, STONE)
    g.box(x, -.59, .10, 1.59, .82, .10, INK)
    for j, c in enumerate(("#b9763e", "#ecb45c", "#925939")):
        xx = x + (j-1)*.51
        g.box(xx, -.60, 1., .45, .58, .1, WOOD)
        for k in (-1, 1):
            g.box(xx + k*.10, -.60, 1.08, .16, .49, .09, c)
        g.box(xx, -.86, 1.11, .17, .025, .12, PAPER)


def shop(g, w, name, idx, stage):
    """One storefront. Stage 1 sets the envelope, 2 amenities, 3 small fittings."""
    if stage < 1:
        return
    rng = random.Random(idx)
    pal = next((v for k, v in BRANDS.items() if k in name), rng.randrange(len(PALETTES)))
    fascia, letter, frame, cloth = PALETTES[pal]
    glass = rng.choice(("#48626a", "#45606b", "#3a5058", "#655343", "#45555a"))
    reflection = "#9db5b5" if glass != "#655343" else "#b58e61"
    side = rng.choice((-1, 1))
    door = side*(w*.29-.23)
    left, right = -w/2+.19, w/2-.19
    door_w = min(1.84, w*.32)
    # Front glazing behind the frame. Reflections are deliberately opaque to keep
    # the interior undetailed and avoid alpha sorting in lightweight viewers.
    g.box(0, -.05, 1.49, w-.26, .11, 2.95, glass)
    g.box(0, -.20, 3.53, w-.08, .42, 1.21, fascia)
    g.box(0, -.20, 4.17, w-.055, .47, .093, frame)
    g.box(0, -.24, 2.923, w-.10, .48, .068, frame)
    g.box(0, -.138, 2.46, w-.26, .075, .076, frame)
    for sign in (-1, 1):
        g.box((w/2-.095)*sign, -.102, 1.49, .166, .23, 2.98, frame)
        g.box(door + sign*door_w/4, -.145, 1.24, door_w/2-.04, .078, 2.35, "#263d43")
    g.box(door, -.32, .055, door_w+.14, .62, .095, STONE)
    for x0, x1 in ((left, door-door_w/2), (door+door_w/2, right)):
        n = max(1, round((x1-x0)/1.32))
        g.box((x1+x0)/2, -.136, .19, x1-x0, .10, .34, frame)
        for j in range(n+1):
            x = x0+j*(x1-x0)/n
            g.box(x, -.15, 1.47, .055, .096, 2.91, frame)
        if stage >= 3 and x1-x0 > 1.3:
            g.face([(x0+.09,-.109,1.81), (x1-.09,-.109,2.18),
                    (x1-.09,-.109,2.41), (x0+.09,-.109,2.41)], reflection)
            g.box((x0+x1)/2, -.135, 2.65, x1-x0-.16, .055, .042, LIGHT)
    if name:
        g.text(name, 0, -.427, 3.53, min(w-.56, .8*len(name)), .68, letter)
    elif pal in (0, 1, 3, 5, 8):
        # Geometric medallion and trim on shops whose signage is unknown.
        g.beam((0, -.411, 3.54), (0, -.45, 3.54), .32, letter, 8)
        g.beam((0, -.451, 3.54), (0, -.464, 3.54), .175, cloth, 8)
        for sign in (-1, 1):
            g.box(sign*w*.225, -.426, 3.54, w*.22, .026, .036, letter)
    else:
        g.box(0, -.43, 3.04, w-.2, .054, .054, BRASS)
    if stage < 2:
        return
    # Place the occupied area on the broad display side, clear of the door.
    bay_x = -side * (w/2-.19 - side*door + door_w/2)/2
    has_shade = rng.random() < .53
    if has_shade:
        _shade(g, 0, w-.34, rng.uniform(.92, 1.61), cloth, rng.random()<.40)
    elif rng.random()<.54:
        g.box(0, -.66, 2.86, w-.31, 1.13, .065, reflection)
        g.box(0, -1.22, 2.86, w-.31, .055, .11, frame)
        for s in (-1, 1):
            x = s*(w/2-.54)
            g.beam((x, -.41, 3.07), (x, -1.11, 2.88), .015, INK, 5)
    prop = rng.randrange(8)
    if prop in (0, 1):
        _table(g, bay_x)
    elif prop == 2:
        _stall(g, bay_x, fascia)
    elif prop in (3, 4):
        _menu(g, bay_x, cloth)
    elif prop == 5:
        g.cyl(bay_x, -.75, .33, .25, .64, STONE, 8, .34)
        g.ball(bay_x, -.75, .85, .39, .39, .35, "#55794e", 7)
    if stage < 3:
        return
    for s in (-1, 1):
        g.box(door + s*.105, -.227, 1.17, .033, .075, .58, BRASS)
    g.box(door, -.19, .76, door_w-.13, .016, .036, reflection)
    if rng.random() < .47:
        x = -side*(w/2-.28)
        g.box(x, -.86, 3.90, .059, 1.03, .075, frame)
        g.box(x, -1.06, 3.52, .135, .64, .70, frame)
        for s in (-1, 1):
            g.box(x+s*.072, -1.06, 3.52, .019, .58, .64, letter)
            g.beam((x+s*.08, -1.06, 3.52), (x+s*.10, -1.06, 3.52), .19, fascia, 8)
    if prop != 2 and rng.random() < .61:
        g.box(bay_x, -.135, 1.40, .74, .045, 1.14, PAPER)
        g.box(bay_x, -.168, 1.55, .66, .028, .70, cloth)
        g.box(bay_x, -.168, 1.05, .54, .028, .055, frame)

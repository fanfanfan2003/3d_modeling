"""December 2017 north elevation on the V2 37 x 43 m retail control box.

The drum, rear, chamber and signage outside E17 are deliberately neutral.
The fitted electronic display uses colour measurements of only the visible
screen in E17. Source Huanokinhejo, CC BY-SA 4.0. See research/v3.4.0.
"""
from math import pi,cos,sin,tau
from pathlib import Path
import numpy as np
from PIL import Image
from clock_shared import (AL,STEEL,SILL,INK,DGLASS,BLACKAL,GLASS,BLACK,GROUT,
                          panels,curtain,span,disc,ring_xz,hvac,flood)
from fudi_forms import bevel,lettering,polyline

FRONT=(25.,-56.,pi-.335)
SCREEN=(3.514,-1.263,11.307,9.51,5.91)
FAWN=tuple('stone:#'+q for q in ('ae9a89','b29e8d','ad9b8a','b29e8e','b5a391'))
GREEN=tuple('granite:#'+q for q in ('6a7778','6b7978','738381','6d7e7f','778483'))
PARCHMENT='stone:#b5a694'
ROOF='concrete:#8b8077'
MATT='metal:#292a32'
CARD='paint:#28272f'
FRAME='metal:#7d7972'
GLAZE='smoked:#37454f'
SEAL='rubber:#1a1e20'


def display(g):
    """One 3D cabinet, ventilation joints, lamp border and sampled LED mesh.

    The 4-corner homography addresses ONLY the screen pixel field. The casing
    returns, covers and joint strips are separate measured-space geometry.
    """
    g.group('W3 · 右侧商业 · 电子屏框与显示单元')
    x,y,z,w,h=SCREEN
    g.box(x,-.779,z,w+1.308,.896,h+.944,'metal:#535052')
    for i in (-1,1):
        for j in range(3):
            zz=z+(j-1)*(h+.98)/3.
            bevel(g,x+i*(w/2+.371),-.817,zz,.672,1.076,(h+.98)/3.-.034,.033,FRAME)
        for j in range(5):
            bevel(g,x+(j-2)*w/5,-.882,z+i*(h/2+.264),w/5-.014,.968,.456,.019,FRAME)
        g.box(x,y-.01,z+i*(h/2+.022),w+.079,.051,.044,INK)
        g.box(x+i*(w/2+.022),y-.01,z,.044,.051,h+.04,INK)
        for k in range(65):
            g.box(x+(k-32)*.141,-1.367,z+i*(h/2+.197),.115,.013,.018,BLACKAL)
    # Colour sampling lattice; no billboard, vehicle, building or sky is
    # reprojected into world geometry. No external image library at load time.
    source=next(Path('references/江阴老城中心/street/licensed').glob('renmin*.jpg'))
    with Image.open(source) as img:
        assert img.size==(4032,3024)
        photo=np.asarray(img.convert('RGB'))
    uv=[(0,0),(1,0),(1,1),(0,1)]
    quad=[(1066.5,598.),(1154.,587.),(1142.5,491.5),(1058.,513.6)]
    rows=[]
    for (u,v),(a,b) in zip(uv,quad):
        rows.extend([[u,v,1,0,0,0,-a*u,-a*v],[0,0,0,u,v,1,-b*u,-b*v]])
    m=np.r_[np.linalg.solve(rows,np.asarray(quad).ravel()),1].reshape(3,3)
    nx,nz=160,96
    vs,fs,cs=[],[],[]
    for j in range(nz+1):
        for i in range(nx+1):
            u,v=i/nx,j/nz
            q=m@np.array([u,v,1.])
            a,b=np.rint(q[:2]/q[2]*4032/1240).astype(int)
            # Small area mean softens the photographed diode pattern and
            # limits moire. Scale for the screen's emissive material.
            col=np.clip(np.mean(photo[b-1:b+1,a-1:a+1],axis=(0,1))*.849,0,255)
            cs.append('outdoor_led:#'+bytes(np.rint(col).astype('uint8')).hex())
            vs.append((x+w*(u-.5),y,z+h*(v-.5)))
            if i and j:
                k=j*(nx+1)+i
                fs.append((k-nx-2,k-nx-1,k,k-1))
    g.geom(vs,fs,cs[0])
    g.c[-len(cs):]=cs


def title(g,x,y,z,k=1.):
    """Individual raised channel letters. All curves are real metal edges."""
    c='metal:#252428'
    def segment(a,b):
        span(g,(x+k*a[0],z+k*a[1]),(x+k*b[0],z+k*b[1]),y,.127*k,.161*k,c)
    def arc(a,b,r,alpha,beta):
        ring_xz(g,x+k*a,y,z+k*b,(r-.0635)*k,(r+.0635)*k,.161*k,c,18,alpha,beta)
    def ess(dx):
        arc(dx+.415,.781,.269,.174,pi*1.5)
        arc(dx+.415,.264,.263,-pi+.16,pi/2)
        segment((dx+.369,.518),(dx+.469,.517))
    def en(dx):
        arc(dx+.449,.648,.384,0,pi)
        segment((dx+.065,1.07),(dx+.065,0.))
        segment((dx+.833,.648),(dx+.833,0.))
    ess(.0)
    arc(1.353,.393,.38,pi,2*pi)
    segment((.973,.393),(.973,1.056))
    segment((1.733,.0),(1.733,1.056))
    en(1.914)
    ess(2.836)
    en(3.795)
    segment((3.86,1.058),(3.86,1.45))
    segment((4.881,0),(4.881,1.056))
    disc(g,x+4.881*k,y,z+1.294*k,.093*k,.154*k,c,16)
    en(5.136)
    arc(6.682,.511,.508,0,pi*1.731)
    segment((6.16,.51),(7.239,.51))


def block(g):
    g.group('W3 · 右侧商业 · 保留控制地块与背面推演')
    # Keep the parcel and rear service height of the V2 shell. The ground
    # floor has a real recessed front 6.5 m deep.
    g.box(0,24.77,4.1,37,36.46,8.24,PARCHMENT)
    g.box(0,21.544,13.145,37,42.912,9.902,PARCHMENT)
    g.box(0,25.32,19.551,36.964,35.08,3.198,PARCHMENT)
    g.box(0,25.31,21.204,36.913,35.06,.108,ROOF)
    for s in (-1,1):
        g.box(s*18.36,3.317,4.079,.28,6.626,8.158,PARCHMENT)
        g.box(s*18.338,25.263,21.476,.22,35.387,.676,PARCHMENT)
        with g.at(s*18.503,21.57,0,s*pi/2):
            for j in range(4):
                curtain(g,0,-.149,2.093+j*4.244,39.81,2.032,23,1,
                        [GLAZE,'smoked:#4f6063'],FRAME)
            for j in range(13):
                g.box((j-6)*3.392,-.17,8.971,.187,.348,17.913,PARCHMENT)
            g.box(0,-.12,17.941,42.98,.329,.22,FRAME)
    with g.at(0,43.,0,pi):
        for j in range(5):
            curtain(g,0,-.122,2.08+j*4.148,34.422,2.02,21,1,[GLAZE],FRAME)
        g.box(0,0,21.464,37,.222,.677,PARCHMENT)
    hvac(g,0,28.43,21.257,4)


def storefronts(g):
    g.group('W3 · 右侧商业 · 首层门洞和前厅推演')
    g.box(0,2.653,-.021,36.939,7.958,.102,'granite:#857b73')
    g.box(0,3.271,4.094,36.887,6.536,.217,'plaster:#bcb8aa')
    # Entry width and pier depths are estimates. Leave a clear opening and
    # frame both the outer and inner glass lines with metal door stiles.
    x=3.409
    for k in (-1,1):
        g.box(x+k*4.972,3.225,2.04,.219,6.52,4.025,'plaster:#877c71')
        for a in [1.624,3.026]:
            g.box(x+k*a,3.058,1.559,.069,.116,3.049,BLACKAL)
        g.box(x+k*2.328,3.058,1.563,1.337,.022,2.922,GLASS)
        g.box(x+k*3.775,2.532,1.543,1.363,1.014,2.989,'wood:#80644c')
        g.box(x+k*3.775,1.966,1.516,1.157,.096,2.72,'wood:#a88c69')
        for j in range(4):
            g.box(x+k*3.781,1.754,.543+j*.558,1.103,.378,.051,AL)
            for l in range(5):
                g.box(x+k*3.781+(l-2)*.194,1.79,.677+j*.558,.129,.159,.213,
                      ['paint:#a69982','paint:#537276','paint:#742f31'][(l+j)%3])
        for yy in (.019,3.058):
            curtain(g,x+k*1.677,yy,1.798,1.058,3.511,1,1,[GLASS],BLACKAL,False)
            g.box(x+k*1.094,yy,1.781,.079,.139,3.524,BLACKAL)
        g.box(x+k*1.066,1.652,3.937,.047,3.256,.032,'light:#e6dbcb')
    g.box(x,3.025,3.531,4.471,.193,.088,BLACKAL)
    g.box(x,0,3.508,4.34,.24,.167,BLACKAL)
    # The pale green portal, dark recess and short blue lintel are visible
    # below the E17 screen. Closed bays beyond it are generic display windows.
    for k in (-1,1):
        panels(g,x+k*3.426,-.736,4.034,2.393,8.027,3,8,GREEN)
    panels(g,x,-.735,7.082,4.468,2.014,5,2,GREEN)
    curtain(g,x,-.212,4.978,4.478,2.414,3,1,[GLAZE])
    g.box(x,-.847,3.397,5.29,1.832,.366,'metal:#21395f')
    g.box(x,-1.811,3.414,5.293,.118,.618,'paint:#233b61')
    title(g,x-1.801,-.421,4.618,.496)
    for a,b,n in [(-18.461,-1.26,4),(8.087,18.459,3)]:
        width=(b-a)/n
        for j in range(n):
            u=a+width*(j+.5)
            curtain(g,u,-.071,2.011,width-.156,3.894,3,2,[GLAZE,GLASS],BLACKAL,False)
            g.box(u,1.87,1.948,width-.16,.133,3.863,'wood:#5a473e')
            g.box(u,1.104,1.031,width-.159,1.431,1.374,'wood:#755f4b')
            g.box(u,1.027,1.73,width-.168,1.55,.047,FRAME)
            for l in range(5):
                g.box(u+(l-2)*width/5.77,.751,1.983,width*.116,.417,.49,
                      ['paint:#826954','paint:#345358','paint:#cfbb95'][(l+j)%3])
            g.box(a+width*j,-.183,2.073,.187,.46,4.146,'granite:#666058')
            panels(g,u,-.322,6.059,width,4.125,4,5,FAWN)
            g.box(u,-.42,6.391,width-.234,.144,2.887,'metal:#393339')
            g.box(u,-.511,6.394,width-.311,.052,2.787,
                  ['paint:#302831','paint:#393b43','paint:#5c5854'][(j+n)%3])
            for k in range(4):
                with g.at(u+width*.174,-.551,6.112,a=0):
                    span(g,(k*.114-.651,-.894),(k*.114+.199,1.212),-.007,.047,.018,
                         'metal:#998d78')
            g.box(u,-.583,4.163,width,.864,.244,FRAME)
    g.box(0,-.372,8.084,36.982,.813,.131,'metal:#726861')


def upper(g):
    g.group('W3 · 右侧商业 · 面板与收边')
    panels(g,.0,-.357,13.092,37.,9.894,36,15,FAWN,'stone:#77685f',.217,.012)
    panels(g,-6.302,-.543,11.432,5.935,7.052,1,5,
           ['metal:#26242a','metal:#23242a'],FRAME,.086,.046)
    for j in range(2):
        u=-7.391+1.83*j
        g.box(u,-.596,11.402,.029,.121,7.098,'metal:#554e4b')
    g.box(0,-.252,18.084,37.13,.956,.168,'granite:#b7b0a5')
    # Small lettering on the northwest bay is being checked separately.
    title(g,-1.554,-.686,15.453,1.823)
    for x in np.arange(-1.3,11.691,.842):
        for z in (15.92,16.744):
            g.beam((x,-.336,z),(x,-.62,z),.034,BLACKAL,8)
    g.group('W3 · 右侧商业 · 屋顶字架和泛光灯')
    # The right end of the copy lies outside the photo. Render only the
    # visible characters and no guessed phone number or brand suffix.
    low,hi=18.151,23.761
    cx=2.591;wid=31.746
    for j in range(14):
        xx=cx+(j-6.5)*2.365
        g.box(xx,.382,(low+hi)*.5,.138,.132,hi-low,BLACKAL)
        g.beam((xx,.404,hi-.21),(xx,4.988,18.116),.074,BLACKAL,8)
        g.box(xx,4.988,18.126,.388,.326,.063,FRAME)
    g.box(cx,.058,(low+hi)/2,wid,.542,hi-low,CARD)
    for j in range(3):
        g.box(cx,.392,low+.107+j*2.617,wid,.119,.084,BLACKAL)
    for j in range(23):
        xx=cx+(j-11)*1.393
        g.box(xx,-.521,low+.052,.137,.997,.081,BLACKAL)
        flood(g,xx,-.884,low+.098,.87)
    # Fine strokes in a low-contrast roof banner, laid out in elevation space.
    for j,c in enumerate('THEMO'):
        x=-8.393+j*4.523+(.859 if j>2 else 0.)
        z=20.594
        lines={
           'T':[((-1.328,2.638),(1.336,2.638)),((0,2.64),(0,-.121))],
           'H':[((-1.249,0),(-1.249,2.644)),((1.249,0),(1.249,2.644)),
                ((-1.249,1.274),(1.249,1.274))],
           'E':[((-1.1,0),(-1.1,2.648))]+[((-1.1,k),(1.142,k)) for k in (0,1.357,2.613)],
           'M':[((-1.388,0),(-1.388,2.653)),((-1.388,2.653),(0,.083)),
                ((0,.083),(1.388,2.65)),((1.388,2.65),(1.388,0))]}.get(c,[])
        hue='paint:#998f88'
        for a,b in lines:
            span(g,(x+a[0],z+a[1]),(x+b[0],z+b[1]),-.225,.083,.037,hue)
        if c=='O':
            ring_xz(g,x,-.225,z+1.318,1.298,1.375,.037,hue,56)
    lettering(g,'国匠中南',-2.366,-.216,19.327,5.483,.868,'paint:#b3aaa2',.018)


def build(g):
    with g.at(*FRONT[:2],0,FRONT[2]):
        block(g)
        storefronts(g)
        upper(g)
        display(g)

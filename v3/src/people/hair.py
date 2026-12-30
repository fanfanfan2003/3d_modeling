"""Groom fibres over the shaped scalp. Native Blender curves, plus an opaque scalp."""
from functools import lru_cache
import numpy as np
from scipy.spatial import ConvexHull
from scipy.ndimage import map_coordinates
from .pieces import grid, unit, oval, tubes, smooth


def radial_direction(theta, phi):
    return np.stack((np.sin(theta)*np.cos(phi), np.sin(phi), np.cos(theta)*np.cos(phi)),axis=-1)


class Scalp:
    def __init__(self, a):
        eye = (a.head['eye.L']+a.head['eye.R'])*.5
        self.h = (a.config['height']-eye[1])/.117
        h = self.h
        self.o = eye+[0,.002*h,-.084*h]
        p = (a.rest[a.trunk]-self.o)/h
        # Exclude the ears, nose and lower jaw from the hair support.
        select = (p[:,1]>-.09)&(np.abs(p[:,0])<.078)&((p[:,2]<.076)|(p[:,1]>.022))
        head = p[select]
        hull = ConvexHull(head)
        eq = hull.equations
        radius = eq[:,:3]/np.maximum(-eq[:,3,None],1e-9)
        theta = np.linspace(0.,2*np.pi,241)
        phi = np.linspace(-1.37,np.pi/2,106)
        points = radial_direction(*np.meshgrid(theta,phi)).reshape(-1,3)
        maxima = np.concatenate([(chunk@radius.T).max(1) for chunk in np.array_split(points, 52)])
        self.map = h/np.maximum(maxima,1.).reshape(len(phi),len(theta))

    def hairline(self, theta):
        x = abs((theta+np.pi)%(np.pi*2)-np.pi)
        t = np.interp(x,[0.,.17,.41,.63,.845,1.026,1.188,1.36,1.51,1.86,2.25,2.71,3.142],
                      [.526,.542,.545,.533,.425,.292,.108,-.194,.029,.007,-.395,-.652,-.71])
        return t+.0101*np.cos(theta*11.)+.0094*np.cos(theta*31.+.24)

    def xyz(self, th, ph, extra=0.):
        phi = np.minimum(ph,np.pi/2)
        r = map_coordinates(self.map, [(phi+1.37)/(np.pi/2+1.37)*(self.map.shape[0]-1),
                                        th%(2*np.pi)/(2*np.pi)*(self.map.shape[1]-1)],
                            order=1,mode='nearest')
        return self.o+radial_direction(th,phi)*(r+extra*self.h)[...,None]


def hair(pieces):
    a, rng = pieces.a, pieces.rng
    cfg = a.config
    sc = Scalp(a)
    def pose(p):
        return a.rigid('head',p)

    # Undercoat clipped to the temporal recession and sideburns.
    u = np.linspace(-np.pi, np.pi, 112, endpoint=False)[None,:]
    v = (np.linspace(0.,1.,38)**1.48)[:,None]
    th = u+v*0
    ph = v*(np.pi/2-.00074)+(sc.hairline(th)+.071+.019*np.cos(52*th))*(1-v)
    puff = np.sin(v*np.pi/2)**.63
    short = cfg['hair']=='crew'
    tied = cfg['hair'] in ('tail','bun')
    puff = puff*(.0048 if short else (.0109 if tied else .0171))
    # The swept part has an asymmetric crown. Keep between 2 and 6 mm under long locks.
    puff = puff + (.0011 if short else .0048 if tied else .0074)*np.sin(v*np.pi/2)**4
    puff = puff*(1+.086*np.cos(7*th+1.27)*np.cos(ph)**.71)
    cap = sc.xyz(th,ph,puff+.0004)
    pieces.mesh('发际线 · 发根底层',pose(cap.reshape(-1,3)),grid(38,112),'cap',level=1,solid=.0014)
    # Each tuft shares a bend direction, while individual fibres vary in diameter.
    n = 1500 if short else 1950
    k = 8
    cluster = np.repeat(rng.uniform(-np.pi,np.pi,(n,1)),k,axis=0)
    x = cluster+rng.normal(0,.025,(n*k,1))
    base = sc.hairline(x)
    r = np.repeat(rng.uniform(.001,.999,(n,1)),k,axis=0)+rng.normal(0,.015,(n*k,1))
    r = np.clip(r,0,.999)
    # Equal area on a spherical cap. A few stray hairs escape the outline.
    y = np.arcsin(np.sin(base)+(1.-np.sin(base))*r)
    s = np.linspace(0.,1.,14)[None,:]
    th = x+s*0.
    ph = y+s*0.
    fly = rng.random((n*k,1))<.028
    curl = np.repeat(rng.normal(0,.22,(n,1)),k,axis=0)
    phase = np.repeat(rng.uniform(0,np.pi*2,(n,1)),k,axis=0)
    lift = (rng.uniform(.004,.010,(n*k,1))+.001*np.sin(phase))
    if tied:
        # Sweep away from the forehead and gather just below the occiput.
        tdir = np.sign(x)
        near = np.clip((1.41-np.abs(x))/.94,0,1)
        th = x+tdir*s*(.72+curl)*np.clip(np.pi-np.abs(x),0.,1.28)
        ph = y+s*(near*.455-(1-near)*.284)+.07*np.sin(np.pi*s)
        ph = np.maximum(sc.hairline(th), ph)
        lift = lift+.0032
    elif short:
        th = x+s*(.082*np.sin(x)+curl*.39)
        ph = y+s*(.044+.073*curl-.138*np.abs(np.sin(x)))
        lift *= .66
    else:
        top = np.clip((y-.21)/.772,0.,1.)
        front = np.clip((1.584-np.abs(x))/.924,0.,1.)
        comb = np.tanh(8.4*(x+.304))
        amplitude = np.clip(.92+curl,.63,1.3)
        th = x+s*amplitude*(comb*(.34+.62*top)*front+.242*np.sin(x))
        ph = y+s*(.23*front-.19*(1-front) - .21*top*(1-front))*amplitude
        ph += front*(.212-.335*top)*np.sin(s*np.pi)
        lift += front*(.004+.013*top)+.0071*top
    ph = np.minimum(ph,1.569)
    th += .019*np.sin(phase+6*s)*s
    ph += .015*np.sin(phase+5*s)*s
    # Begin inside the hairline, rise off it, lay the tips against the next tuft.
    off = -.0013+(lift+.008*np.clip((ph-.36)/1.25,0.,1.))*(1.-(1.-s)**4)*(.78+.24*np.sin(s*np.pi))
    off += fly*s*(rng.uniform(.001,.011,(n*k,1)))+.00043*np.sin(phase+s*12)
    p = pose(sc.xyz(th,ph,off))
    sizes = rng.uniform(.000041,.00011,(n*k,1))*(1-.844*s**2.38)
    pieces.fibres('发丝 · 发旋与鬓角',p,sizes,'hair')

    if not short:
        # Cross the top in Cartesian scalp coordinates to avoid a radial singularity.
        # The fall and crown direction run from occiput to the swept fringe.
        locks = 361
        nu = 12
        length = locks*nu
        alpha = np.linspace(0,1,17)[None,:]
        def field(lo,hi):
            return rng.uniform(lo,hi,(locks,1)).repeat(nu,axis=0)
        xo = field(-.58,.55)+rng.normal(0,.023,(length,1))
        zo = field(-.44,-.071)+rng.normal(0,.018,(length,1))
        if tied:
            zo *= -1
        angle = field(-.084,.051)
        x = xo+(.1+.093*np.tanh(24*(xo+.103))+angle)*np.sin(alpha*np.pi)
        z = zo+(-1 if tied else 1)*field(.49,.98)*alpha
        th = np.arctan2(x,z)
        ph = np.pi/2-np.hypot(x,z)
        j = (.0177 if tied else .027)*np.sin(alpha*np.pi)**.69
        extra = .010+j+.0013*np.sin(7*alpha+19*xo)+rng.uniform(-.0019,.0019,(length,1))
        p = pose(sc.xyz(th,ph,extra))
        r = rng.uniform(.000052,.000116,(length,1))*(1-.89*alpha**3.9)
        pieces.fibres('发丝 · 顶部交织',p,r,'hair')

    # Fine temple growth, sideburns, and individual swept locks crossing the hairline.
    # Emergence points start beneath the skull and exit through the hairline.
    groups = 322
    tuft = 19
    u = np.repeat(rng.uniform(-1.57,1.57,(groups,1)),tuft,0)
    t = np.linspace(0.,1.,13)[None,:]
    root = u+rng.normal(0,.012,(len(u),1))
    margin = sc.hairline(root)
    strand = np.repeat(rng.uniform(.6,1.22,(groups,1)),tuft,0)
    phase = np.repeat(rng.uniform(-np.pi,np.pi,(groups,1)),tuft,0)
    phi0 = margin+rng.uniform(-.058,.077,(len(u),1))+.033*np.sin(phase)
    reach = (.13 if short else .34)*strand
    spread = np.tanh(root*5.) if tied else np.tanh((root+.26)*7.)
    theta = root+spread*reach*t + .021*np.sin(phase+4.7*t)
    phi = phi0+reach*t*(.89-.13*np.cos(phase))
    height = -.0022+.009*(1.-(1.-t)**5)+.0019*np.cos(phase+t*2.8)
    if not short:
        height += .0062*t
    p = pose(sc.xyz(theta,phi,height))
    sizes = rng.uniform(.000035,.000083,(len(u),1))*(1-.87*t**1.96)
    pieces.fibres('发际线 · 碎发与鬓毛',p,sizes,'hair')
    if not tied and not short:
        # Fall asymmetrically across the forehead. Tuft tips do not align to a band.
        u = np.repeat(rng.uniform(-.83,.715,(257,1)),17,0)
        u += rng.normal(0,.0175,u.shape)
        t = np.linspace(0.,1.,17)[None,:]
        w = np.repeat(rng.uniform(.70,1.19,(257,1)),17,0)
        amplitude = np.repeat(rng.uniform(-.058,.078,(257,1)),17,0)
        direction = np.tanh(16.*(u+.27))
        theta = u+direction*(.29+.38*(u>-.26))*w*t**1.51
        phi = .995-.062*np.cos(11*u)-(.642+amplitude)*w*t**1.062
        phi += .049*np.sin(6*u+t*4.)+.012*np.sin(28*u+3.7*t)
        extra = (.008+(.022+amplitude*.067)*np.sin(np.pi*t*.93)-.005*t**5)
        extra += rng.uniform(0.,.0018,(len(u),1))
        p = pose(sc.xyz(theta,phi,extra))
        r = rng.uniform(.000044,.000122,(len(u),1))*(1-.86*t**2.91)
        pieces.fibres('发丝 · 偏分额发',p,r,'hair')
    if tied:
        # Loose loop or gathered ponytail, with fine loose strands outside the tie.
        o = sc.o
        size = sc.h
        center = o+np.array([0,.025,-.127])*size
        pieces.mesh('发束 · 发髻',pose(oval(center,np.array([.044,.043,.042])*size,32,18)[0]),
                    oval(center,np.array([.044,.043,.042])*size,32,18)[1],'cap',level=2)
        count = 4450
        t = np.linspace(0,1,20)[None,:]
        angle = rng.uniform(0,np.pi*2,(count,1))
        spread = np.sqrt(rng.uniform(0,1,(count,1)))
        if cfg['hair']=='tail':
            h = rng.uniform(.19,.298,(count,1))*(t**1.39)
            width = .023+.014*np.sin(t*np.pi*2.7)+.011*t
            x = (.032*np.sin(t*4.4)+width*np.sin(angle+t)*spread)*size
            y = (.012*np.cos(angle+t)*spread+.025*np.sin(t*4.)-h)*size
            z = (width*np.cos(angle+t)*spread-.085*np.sin(t*2.5)-t*.020)*size
        else:
            angle = angle+t*3.
            x = .045*np.sin(angle)*size
            y = .041*np.cos(angle)*size
            z = ((.5-spread)*.047+.016*np.sin(3*t))*size
        p = center+np.stack((x,y,z),axis=2)
        pieces.fibres('发丝 · 束发',pose(p),rng.uniform(.000061,.000113,(count,1))*(1.-.89*t**4.),'hair')

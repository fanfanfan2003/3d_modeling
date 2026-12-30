"""Facial colour zoning, wet eye geometry and individual tapered brows and lashes."""
import numpy as np
from scipy.interpolate import LinearNDInterpolator, CubicSpline
from .body import MH, read_obj
from .pieces import smooth, tubes, oval, unit


def linear(color):
    c = np.array(list(bytes.fromhex(color[1:])))/255.
    return ((c+.055)/1.055)**2.4


def face_colors(a):
    # Low-frequency colour under procedural pores and MPFB lips/ear/nail masks.
    cfg = a.config
    q = (a.head['eye.L'] + a.head['eye.R'])/2
    k = (.117/(cfg['height']-q[1]))
    x,y,z = ((a.rest-q)*k).T
    col = np.tile(linear(cfg['skin']), (len(x),1))
    def blend(weight, tint):
        col[:] *= 1+np.clip(weight,0.,1.)[:,None]*(np.array(tint)-1)
    ax = np.abs(x)
    front = np.clip((z+.034)/.041,0.,1.)
    def spot(cx,cy,sx,sy):
        return front*np.exp(-((ax-cx)/sx)**2-((y-cy)/sy)**2)
    # Subtle vascularity, temples, eye trough, nose and follicle shadow.
    blend(spot(.042,-.031,.030,.022), (1.095,.788,.781))
    blend(spot(.033,.006,.026,.011), (.71,.63,.655))
    blend(spot(.030,-.011,.023,.006), (.82,.707,.78))
    blend(spot(.017,-.047,.011,.009), (.93,.679,.639))
    blend(spot(.014,-.051,.006,.004), (.49,.377,.295))
    blend(spot(.034,.017,.026,.009), (.83,.763,.732))
    blend(spot(.000,-.067,.020,.005), (.908,.803,.84))
    blend(spot(.000,-.097,.021,.005), (.79,.673,.70))
    blend(spot(.058,.027,.018,.016), (.747,.722,.725))
    if cfg.get('beard'):
        blend((spot(.001,-.103,.069,.028)+spot(.01,-.068,.023,.01))*cfg['beard'],
              (.435,.594,.677))
    # Hands show a little more warmth at knuckles and fingertips.
    fingers = np.zeros(len(x))
    for b in a.bones:
        if b.startswith('finger'):
            d = np.linalg.norm(a.rest-a.head[b],axis=1)
            fingers += np.exp(-(d/.012)**2)
    blend(fingers,(1.018,.842,.814))
    return col


def eyes(pieces):
    a = pieces.a
    folder = MH/'eyes/high-poly'
    verts, uv, groups = read_obj(folder/'high-poly.obj')
    f = np.array(groups['default'])
    d = np.loadtxt(folder/'high-poly.mhclo', skiprows=28)
    ids = d[:,:3].astype(int)
    centers = (a.rest[ids]*d[:,3:6,None]).sum(1)
    # Scale the fit offsets to the shaped head in each axis.
    factors = [abs(a.rest[i,axis]-a.rest[j,axis])/distance for axis,(i,j,distance)
               in enumerate([(5399,11998,1.6482),(791,881,2.7213),(962,5320,2.2795)])]
    q = centers+d[:,6:]*factors
    for suffix, sign in [('.L',1),('.R',-1)]:
        mask = q[:,0]*sign>0
        q[mask] = a.rigid('eye'+suffix,q[mask])
    pieces.mesh('双眼 · 虹膜角膜与巩膜', q, f[:,:,0], 'eye', uv=uv[f[:,:,1]],level=2)


def face_projector(a):
    e = a.head['eye.L']
    p = a.rest[a.trunk]
    p = p[(p[:,1]>e[1]-.14)&(p[:,2]>e[2]-.044)]
    # Reject points in the back of the mouth before constructing the frontal map.
    outward = []
    seen = set()
    for x,y,z in sorted(p, key=lambda q:-q[2]):
        key = (round(x*230),round(y*230))
        if key in seen:
            continue
        seen.add(key)
        outward.append((x,y,z))
    q = np.asarray(outward)
    return LinearNDInterpolator(q[:,:2], q[:,2],fill_value=np.nan)


def eyebrows(pieces, project):
    a = pieces.a
    rng = pieces.rng
    woman = a.config['sex']=='female'
    all_hairs = []
    for side,suffix in [(1,'.L'),(-1,'.R')]:
        e = a.head['eye'+suffix]
        width = abs(e[0])/.032
        count = int(710*a.config['brow'])
        u = rng.uniform(0,1,(count,1))
        v = np.clip(rng.normal(0,.48,(count,1)),-1.15,1.15)
        t = np.linspace(0,1,6)
        thick = ((.00385 if woman else .0054) * np.sin((u+.14)/1.15*np.pi)**.62)
        step = rng.uniform(.0035,.0077,(count,1))
        x = (abs(e[0])-.019*width+.043*width*u+step*(.43+.62*u)*t)*side
        y = (.014+(woman*.0036)+(.0041 if woman else .0026)*np.sin(u*np.pi*1.2) -
             .00265*u**3+thick*v + step*t*(.63-u) - .0012*t*t + e[1])
        z = project(x,y)-.00018+.00152*np.sin(t*np.pi*.78)+rng.uniform(0,.0007,(count,1))
        p = np.stack((x,y,z),axis=-1)
        all_hairs.append(a.rigid('head',p[np.isfinite(p).all(axis=(1,2))]))
    strands = np.concatenate(all_hairs)
    r = rng.uniform(.000043,.000089,(len(strands),1))*np.linspace(.92,.14,6)
    pieces.fibres('双眉 · 分束眉丝',strands,r,'brow')


def lashes(pieces):
    a = pieces.a
    rng = pieces.rng
    curves = []
    waterline = []
    woman = a.config['sex']=='female'
    for sign,side in [(1,'l'),(-1,'r')]:
        for upper in (True,False):
            idx = a.group_indices('helper-'+side+'-eyelashes-'+('2' if upper else '1'))
            src = a.rest[idx]
            # At each horizontal position choose the helper's innermost boundary.
            root = []
            for x in np.linspace(src[:,0].min()*1.,src[:,0].max(),13):
                w = np.argmin(src[:,2]+np.abs(src[:,0]-x)*3.5)
                if not root or w!=root[-1]:
                    root.append(w)
            arc = smooth(src[root], 68 if upper else 35)
            arc = arc[np.argsort(arc[:,0]*sign)]
            arc[:,2] += .0001
            waterline.append(tubes(a.rigid('head',arc),.00031 if upper else .0002,6))
            for i,q in enumerate(arc):
                u = i/(len(arc)-1)
                t = np.linspace(0,1,7)
                length = (.00655 if upper else .0037)*rng.uniform(.57,1.03)*(.62+.51*u)
                if woman:
                    length *= 1.23
                step = length*t
                v = q+np.stack((step*sign*(u-.4+rng.normal(0,.089)),
                                step*(.31*t+.26+rng.normal(0,.083))*(1 if upper else -1),
                                step*(1-.24*t)-.00064),axis=1)
                curves.append(a.rigid('head',v))
    pieces.fibres('眼睑 · 上下睫毛',curves,np.linspace(.000071,.000013,7),'brow')
    pieces.multi('眼睑 · 眼缘',waterline,'lid',level=0)


def stubble(pieces, project):
    a = pieces.a
    if not a.config.get('beard'):
        return
    rng = pieces.rng
    eye = a.head['eye.L']
    n = int(a.config['beard']*5400)
    x,y = rng.uniform(-.051,.051,n),rng.uniform(-.119,-.062,n)
    valid = ((abs(x)<.026)&(y>-.071)) | ((y<-.096)&(np.abs(x)<.04)) | ((abs(x)>.033)&(y<-.079))
    x,y = x[valid], y[valid]+eye[1]
    z = project(x,y)
    a0 = np.stack([x,y,z-.00088],axis=1)
    a0 = a0[np.isfinite(a0).all(1)]
    t = np.linspace(0.,1,4)[None,:,None]
    d = (rng.uniform(.00073,.00188,(len(a0),1,1))*np.array([.31,-.71,1.]))
    curves = a0[:,None,:]+t*(d+rng.normal(0,.00023,d.shape))
    pieces.fibres('下颌 · 短胡茬',a.rigid('head',curves),np.linspace(.000072,.000022,4),'beard')


def face(pieces, visible):
    a = pieces.a
    f, uv = visible
    pieces.mesh('面部 · 颈肩与双手',a.pose,f,'skin',uv=uv,color=face_colors(a),level=2)
    eyes(pieces)
    project = face_projector(a)
    eyebrows(pieces, project)
    lashes(pieces)
    stubble(pieces, project)

"""Metre-scale low trainers. Geometry for the rubber rand, tread, eyelets and laces."""
import numpy as np
from .pieces import smooth, tubes, loft, oval, grid


def shoe(pieces, side):
    a = pieces.a
    name = '左' if side>0 else '右'
    bone = 'foot.L' if side>0 else 'foot.R'
    foot = a.head[bone]
    dims = np.array([.971,1.,1.]) if a.config['sex']=='male' else np.array([.878,.925,.862])
    dims *= a.config['height']/(1.768 if a.config['sex']=='male' else 1.625)
    # Local y=0 follows the plantar plane, the sole adds 25 mm.
    def world(p):
        return a.rigid(bone, np.array(p)*(side,1,1)*dims + np.array([foot[0],0,foot[2]]))
    def mesh(label, m, material, level=1, solid=0):
        v, f = m
        pieces.mesh(name+label, world(v), f[:,::side], material, level=level, solid=solid)
    def metalaces(label, items, material):
        pieces.multi(name+label, ((world(v),f[:,::side]) for v,f in items), material, level=0)

    outline = np.array([[0,-78],[29,-72],[43,-51],[47,-13],[49,29],[57,66],
                        [65,105],[64,131],[54,161],[36,191],[17,205],[-5,209],
                        [-28,205],[-45,188],[-51,161],[-52,121],[-48,83],
                        [-39,46],[-36,22],[-40,-10],[-40,-44],[-31,-66]])*.001
    line = smooth(outline, 76, True)
    center = np.array([.005,.065])
    def sole(scale, y):
        x,z = ((line-center)*scale+center).T
        turn = np.maximum((z-.118)/.092,0)**2*.018+np.maximum((-z-.047)/.034,0)**2*.004
        return np.stack((x,turn+y,z),axis=1)
    rows = [sole(s,y) for s,y in [(.055,-.023),(.82,-.023),(.952,-.023),(.983,-.021),
                                  (.996,-.018),(.996,-.016),(.977,-.014),(.993,-.013),
                                  (1.,-.011),(1.,0.),(.985,.005),(.957,.006),(.912,.004)]]
    mesh('鞋底 · 橡胶围条',loft(*rows),'sole',1)
    mesh('鞋底 · 侧墙嵌条',tubes(sole(.99,-.0145),.00125,6,True),'tread',0)
    tread = []
    for z in np.linspace(-.061,.175,21):
        w = .031+.011*np.exp(-((z-.115)/.05)**2)
        ypos = -.022+.018*max((z-.118)/.092,0)**2
        p = [[.004-w,ypos,z+.005],[.004,ypos,z],[.004+w,ypos,z+.005]]
        tread.append(tubes(p,.0034,6))
    metalaces('鞋底 · 人字防滑条',tread,'tread')
    # The toe box and quarters are lofted over the same last as the outsole.
    angle = np.linspace(-np.pi/2,np.pi/2,29)
    shape = np.array([
        [-76,  3,  7, 68],[-71,  3, 29, 84],[-54,  2, 41, 99],
        [-15,  4, 44,100],[ 22,  6, 41,104],[ 40,  7, 44,101],
        [ 63,  7, 48, 89],[ 87,  7, 54, 73],[111,  6, 56, 61],
        [133,  5, 55, 54],[155,  1, 51, 48],[176, -3, 44, 46],
        [194, -4, 35, 44],[203, -4, 23, 40],[208, -5,  4, 33]])*.001
    rows = []
    for z,c,w,h in shape:
        x = c+w*np.sin(angle)
        floor = .0005+.018*max((z-.118)/.092,0)**2
        y = floor+(h-floor)*np.maximum(np.cos(angle),0.)**.737
        rows.append(np.stack((x,y,np.full_like(x,z)),axis=1))
    # Width-axis winding is reversed for the +Y surface.
    v,f = loft(*rows,closed=False)
    mesh('鞋 · 织物鞋面',(v,f[:,::-1]),'shoe',2,.0021)
    def upper(z,phi):
        zz = shape[:,0]
        c,w,h = [np.interp(z,zz,col) for col in shape[:,1:].T]
        return np.array([c+w*np.sin(phi), h*max(.0,np.cos(phi))**.737+.001,z])
    # Rounded leather collar and ribbed sock connect the trouser leg to the shoe.
    az = np.arange(30)*np.pi/15.
    def collar(rx,rz,y,c=0):
        return np.stack([.005+rx*np.sin(az),y+c*np.cos(az),-.005+rz*np.cos(az)],axis=1)
    collar_rows = [collar(*r) for r in [(.042,.055,.054,0),(.048,.065,.086,-.007),
                                      (.043,.063,.095,-.008),(.038,.06,.099,-.008),
                                      (.032,.054,.094,-.007),(.032,.051,.075,-.007)]]
    mesh('鞋 · 后跟包边',loft(*collar_rows),'accent',1,.002)
    mesh('袜 · 罗纹筒口',loft(collar(.033,.054,.068),collar(.036,.054,.106),
         collar(.034,.048,.14),collar(.036,.046,.17)),'sock',1)
    lace = []
    trims = []
    eyelets = []
    tongue = []
    for z in np.linspace(.027,.146,11):
        tongue.append([upper(z,t)+np.array([0,.003,0]) for t in np.linspace(-.51,.51,11)])
    v,f = loft(*tongue,closed=False)
    mesh('鞋 · 鞋舌',(v,f[:,::-1]),'shoe',1,.0014)
    for side2 in (-1,1):
        trims.append(tubes([upper(z,side2*.62) for z in np.linspace(.028,.149,22)],.0023,8))
        for z in np.linspace(.043,.135,6):
            p = upper(z,side2*.48)+[0,.004,0]
            r = np.arange(12)*np.pi/6
            ring = p+np.stack([.00335*np.sin(r),-.0026*side2*np.sin(r),.00335*np.cos(r)],axis=1)
            eyelets.append(tubes(ring,.00069,6,True))
        for z in np.linspace(.043,.116,5):
            path = [upper(z+t*.018, side2*(t*2-1)*.48)+[0,.0055+.0037*np.sin(t*np.pi)+.0013*side2,0]
                    for t in np.linspace(0,1,10)]
            lace.append(tubes(path,.00194,8))
    metalaces('鞋 · 鞋眼片',trims,'accent')
    metalaces('鞋 · 鞋眼',eyelets,'brass')
    metalaces('鞋 · 交叉编带',lace,'laces')
    # Toe reinforcement seam.
    pts = [upper(.144+.013*np.cos(t),t)+[0,.0017,0] for t in np.linspace(-1.33,1.33,38)]
    mesh('鞋 · 鞋头缝线',tubes(pts,.001,6),'stitch',0)


def footwear(pieces):
    for sign in (1,-1):
        shoe(pieces, sign)

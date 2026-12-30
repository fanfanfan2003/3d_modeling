"""Fitted metal rims, temple hinges, earrings and a knitted winter wrap."""
import numpy as np
from .pieces import tubes, loft, unit, oval, smooth, grid
from .face import face_projector


def signed(x,e):
    return np.sign(x)*np.abs(x)**e


def glasses(model):
    person = model.a
    shape = person.config
    v = .783 if shape['sex']=='male' else .967
    frame = 'silver_dark' if shape['sex']=='male' else 'brass'
    rims,pads,lens,pivot = [],[],[],[]
    th = np.linspace(0,np.pi*2,56,endpoint=False)
    center = (person.head['eye.L']+person.head['eye.R'])*.5
    unit_scale = (person.config['height']-center[1])/.117
    frame_width = abs(person.head['eye.L'][0])
    for sign,suffix in ((1,'.L'),(-1,'.R')):
        eye = person.head['eye'+suffix]
        origin = eye+np.array([sign*.0011,-.0018,.024])*unit_scale
        def to_world(q):
            delta = np.asarray(q)*np.array([sign,1.,1.])*unit_scale
            return person.rigid('head',delta+origin)
        def to_curve(xyz,width,n=8,closed=False):
            rims.append(tubes(to_world(xyz),width,n,closed))
        def outline(r,dz=0):
            x = .0249*signed(np.cos(th),v)*r
            y = .0172*signed(np.sin(th),v)*r
            return np.column_stack([x,y,dz-.154*x+y*.094-.0019*r*r])
        to_curve(outline(1.),.00118,10,True)
        to_curve(outline(.976,.00044),.000414,7,True)
        shell = [to_world(outline(r,.00019)) for r in [.012,.135,.414,.764,.944,.987]]
        points,faces = loft(*shell)
        lens.append((points,faces[:,::-sign]))
        # Hinge, rivets and a curved earpiece.
        to_curve([[.0248,.005,-.004],[.029,.005,-.004],[.032,.004,-.011]],.00181)
        arm = smooth([(.0316,.004,-.0105),(.038,.005,-.033),(.046,.002,-.075),
                      (.048,.001,-.098),(.048,-.002,-.114),(.046,-.012,-.132),
                      (.044,-.028,-.139)],28)
        to_curve(arm,.00147,8)
        to_curve(arm[-10:],np.linspace(.0023,.00184,10),8)
        for y in (.0031,.0061):
            pivot.append(oval(to_world((.028,y,-.0031)),(.00061,.00061,.00056),12,6))
        to_curve([(-.022,-.001,.002),(-.025,-.003,-.002),(-.024,-.005,-.008)],.00054)
        pads.append(oval(to_world((-.024,-.006,-.009)),(.0022,.0053,.0017),16,8))
    v = np.linspace(-1,1,19)
    bridge = np.column_stack([v*(frame_width-.022*unit_scale),
                              (.0051-.004*v**2)*unit_scale,
                              (.032-.0059*v**2)*unit_scale])
    rims.append(tubes(person.rigid('head',bridge+center),.00121,10))
    model.multi('眼镜 · 镜圈鼻梁与镜腿',rims,frame,level=1)
    model.multi('眼镜 · 硅胶鼻托',pads,'lens',level=1)
    model.multi('眼镜 · 弧面镜片',lens,'lens',level=1)
    model.multi('眼镜 · 铰链铆钉',pivot,'silver',level=1)


def earstuds(model):
    a = model.a
    side = []
    drops = []
    p = a.rest[a.trunk]
    for s,suffix in ((1,'.L'),(-1,'.R')):
        eye = a.head['eye'+suffix]
        q = p[(s*p[:,0]>.052)&(abs(p[:,1]-(eye[1]-.056))<.01)&(p[:,2]>eye[2]-.129)&(p[:,2]<eye[2]-.049)]
        if not len(q):
            continue
        lobe = a.rigid('head',q[np.argmax(q[:,0]*s)])
        side.append(oval(lobe,[.0023,.0025,.0025],16,8))
        u = np.linspace(0,2*np.pi,26,endpoint=False)
        ring=lobe+np.column_stack((np.cos(u)*.0032,.008*(np.sin(u)-1),np.cos(u)*.007))
        side.append(tubes(ring,.00071,8,True))
        drops.append(oval(lobe-(0,.017,0),(.0034,.0041,.0034),16,8))
    model.multi('耳饰 · 弧环耳钉',side,'brass',level=1)
    model.multi('耳饰 · 陶珠',drops,'sole',level=1)


def scarf(model):
    a = model.a
    p = a.head['neck01']
    e = a.head['eye.L']
    scale = np.clip(abs(e[0])/.031,.898,1.084)
    theta = np.linspace(0.,2*np.pi,68,endpoint=False)
    rows = []
    for i,t in enumerate(np.linspace(0,1,29)):
        height = -.067+.121*t-.036*np.cos(theta)+.018*np.cos(theta*2+4.6*t)
        r = .109-.013*t+.016*np.sin(np.pi*t)+.007*np.sin(6.65*theta+t*24)+.004*np.sin(theta*2-39*t)
        layer = np.stack([r*np.sin(theta),height,r*np.cos(theta)+.011],axis=1)
        rows.append(a.rigid('neck01',layer*scale+p))
    model.mesh('围巾 · 叠绕织物',*loft(*rows),'accent',level=1,solid=.0072)
    model.multi('围巾 · 锁边线',[tubes(row,.0039,8,True) for row in (rows[0],rows[-1])],'rib',level=0)


def wear(model):
    cfg=model.a.config
    if cfg.get('glasses'):
        glasses(model)
    if cfg.get('earrings'):
        earstuds(model)
    if cfg.get('scarf'):
        scarf(model)

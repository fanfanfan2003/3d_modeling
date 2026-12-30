"""Pattern lines traced on MakeHuman's CC0 helper-tights. Separate hems and seam rolls."""
from collections import defaultdict
from functools import lru_cache
import numpy as np
from .pieces import unit, tubes, loft, smooth, grid, oval


def edge(a,b):
    return (min(a,b),max(a,b))


def normals(p, f):
    n = np.zeros_like(p)
    x = np.cross(p[f[:,1]]-p[f[:,3]], p[f[:,2]]-p[f[:,0]])
    for k in range(f.shape[1]):
        np.add.at(n, f[:,k], x)
    return unit(n)


class Cutting:
    def __init__(self, a):
        self.a = a
        self.faces = f = np.array(a.groups['helper-tights'])[:,:,0]
        self.edges = edges = defaultdict(list)
        self.nbr = nbr = defaultdict(set)
        for i, face in enumerate(f):
            for x,y in zip(face, np.roll(face, -1)):
                edges[edge(x,y)].append(i)
                nbr[x].add(y)
                nbr[y].add(x)
        self.normal = normals(a.rest, f)

    @lru_cache(None)
    def loop(self, first, second):
        p = [first,second]
        while len(p)<190:
            prev,node = p[-2:]
            exclude = {prev,node}
            for n in self.edges[edge(prev,node)]:
                exclude.update(self.faces[n])
            next_pts = self.nbr[node] - exclude
            if len(next_pts)!=1:
                raise ValueError('Seam passes an irregular vertex')
            p.append(next_pts.pop())
            if p[-1] == first:
                return np.array(p[:-1])
        raise ValueError('Seam not closed')

    def cut(self, loops, start):
        borders = {edge(a,b) for loop in loops for a,b in zip(loop, np.roll(loop,-1))}
        centers = self.a.rest[self.faces].mean(axis=1)
        first = int(np.argmin(np.linalg.norm(centers-start, axis=1)))
        keep, stack = {first}, [first]
        while stack:
            cur = self.faces[stack.pop()]
            for a,b in zip(cur, np.roll(cur,-1)):
                e = edge(a,b)
                if e in borders:
                    continue
                for t in self.edges[e]:
                    if t not in keep:
                        stack.append(t)
                        keep.add(t)
        return self.faces[sorted(keep)]

    def smooth(self, v, indices, weight, count):
        q = v.copy()
        links = np.array([(i,j) for i in indices for j in self.nbr[i]])
        counts = np.bincount(links[:,0], minlength=len(v))
        for _ in range(count):
            sums = np.zeros_like(q)
            np.add.at(sums,links[:,0],q[links[:,1]])
            q[indices] += weight*(sums[indices]/counts[indices,None]-q[indices])
        return q


def cuffs(pieces, name, q, f, rings, depth, tone, contrast):
    # Shell joins are extracted from the actual cut, including mirrored sleeves.
    normals_ = normals(q,f)
    cords, topstitch = [], []
    for tag, boundary in enumerate(rings):
        rim = set(boundary)
        inner = {}
        for face in f:
            for i,j in zip(face, np.roll(face,-1)):
                if i in rim and j not in rim:
                    inner[i] = j
                if j in rim and i not in rim:
                    inner[j] = i
        if len(inner)<len(rim):
            continue
        a = q[boundary]
        b = q[[inner[k] for k in boundary]]
        vec = unit(b-a)
        normal = normals_[boundary]
        length = depth[tag]
        rows = [a + normal*d + vec*step for d, step in
                [(-.002, .001),(.0005,-.0008),(.0022,.001),(.0026,length-.002),
                 (.0019,length),(-.001,length+.001)]]
        pieces.mesh(name+' · '+str(tag+1),*loft(*rows), tone,level=2,solid=.0007)
        path = smooth(a+.0024*normal+vec*(length-.003), 120, True)
        cords.append(tubes(path,.00056,6,True))
        fine = smooth(a+.0028*normal+vec*(length-.0045), 168, True)
        topstitch.extend(np.stack((fine[::2],fine[1::2]),axis=1))
    pieces.multi(name+' · 锁边',cords,tone,level=0)
    pieces.fibres(name+' · 明线', topstitch,.00021,contrast)


def dress(pieces):
    a = pieces.a
    conf = a.config
    pattern = Cutting(a)
    loop = pattern.loop
    h = conf['height']
    s = h/1.768
    winter = conf.get('winter',False)
    x,y,z = (a.rest/s).T
    side = np.abs(x)
    tight = np.unique(pattern.faces)
    t = np.sign(x)
    # One degree of freedom per edge loop avoids jagged, uneven armholes.
    neck = loop(16555,17888)
    hems = loop(16514,17960)
    long = conf.get('long', winter)
    sleeves = ([loop(17173,17177),loop(15856,15860)] if long else
               [loop(17030,17031),loop(15718,15719)])
    borders = [neck,hems,*sleeves]
    f = pattern.cut(borders, np.array([0,1.27,.19])*s)
    idx = np.unique(f)
    assert 500 < len(f) < 1630, len(f)
    seed_phase = (conf['seed']%193)/193*2*np.pi
    angle = np.arctan2(x,z-.01)
    # Folds are generated on the closed tailoring helper. Displace in metres.
    arm = np.clip((side-.174)*13.,0.,1.)
    gathering = np.exp(-((y-1.028)/.109)**2)
    vertical = .0046*np.sin(angle*9.2 + np.sin(y*13)*.56 + seed_phase)
    vertical += .0029*np.sin(angle*16.1 - y*4.8)
    waves = .0088*gathering*np.sin(y*92.5 + x*18.+angle*1.63)
    loose = .017+(.012 if winter else 0)+.014*np.clip((1.34-y)*6,0.,1.)
    cuff = .02+.0048*np.sin(side*71+y*20.+z*20.)
    if winter:
        cuff += .01
    radii = ((loose+vertical+waves)*(1-arm)+cuff*arm)
    radii *= np.clip((1.54-y)*12.,.22,1.)
    radii[hems] = .024 if not winter else .034
    cloth_rest = a.rest+s*radii[:,None]*pattern.normal
    # Reduce conformity to the chest. Avoid an elastic look under the arms.
    rest = pattern.smooth(cloth_rest,idx,.426, 3)
    rest[neck] = cloth_rest[neck]
    if winter:
        rest[hems,1] -= .04
    # Ease the sleeves and build deeper vertical slack over the lower torso.
    slack = np.clip((1.336-y)/.232,0,1)*(1.-arm)
    ripples = slack*(.0054*np.sin(x*85.+y*3.1+seed_phase)*np.cos(z*8) +
                     .0061*np.sin(y*72.+angle*1.964+x*27))
    if conf['style'] in ('zip','coat'):
        ripples += .0055*np.cos(y*91.442+x*4.5+z*4.9)*(1.-arm)
    if long:
        ripples += (.0077*np.sin((side*1.19-y+z*.74)*49)*arm*
                    np.exp(-((side-.371)/.094)**2))
    rest[idx] += (ripples[:,None]*pattern.normal)[idx]
    cloth = a.deform(rest)
    pieces.mesh('上衣 · 衣身与袖笼',cloth,f,'top',level=2,solid=.0022)
    depth = [.016, .021 if not winter else .048, .041 if long else .016, .041 if long else .016]
    cuffs(pieces,'衣领与袖边',cloth,f,borders,depth,'rib','stitch')
    if conf['style'] in ('zip','coat','polo'):
        center = idx[(abs(x[idx])<.0015)&(z[idx]>.032)]
        center = center[np.argsort(y[center])]
        n = normals(cloth,f)
        high = conf['style']=='polo'
        if high:
            center = center[-7:]
        path = smooth(cloth[center]+.0049*n[center],117 if not high else 31)
        across = np.gradient(path,axis=0)
        width = unit(np.cross(across, np.array([0.,0.,1.])))
        rows = np.stack([path+width*dx for dx in (-.012,-.008,.008,.012)],axis=1)
        pieces.mesh('衣襟 · 贴边与防风条',rows.reshape(-1,3),grid(len(path),4,False),'rib',solid=.0018)
        for i in (-1,1):
            pieces.mesh('衣襟 · 双线',*tubes(path+i*.009*width,.00064,6),'stitch',level=0)
        if conf['style']=='zip':
            pieces.mesh('拉链 · 齿带',*tubes(path,.00264,8),'silver_dark',level=0)
            teeth = []
            for j,q in enumerate(path):
                offset = width[j]*.0034*(-1 if j%2 else 1)
                teeth.append(tubes(np.stack((q-offset*.7,q+offset)),.00144,5))
            pieces.multi('拉链 · 左右链牙',teeth,'silver',level=0)
            handle = path[-9]+np.array([.001,0,.004])
            pieces.mesh('拉链 · 滑块',*oval(handle,[.0047,.0069,.0035],12,8),'silver',level=1)
            tab_angle = np.linspace(0,np.pi*2,16,endpoint=False)
            knob = handle+np.column_stack([.0049*np.cos(tab_angle),-.014*(1+np.sin(tab_angle)),.0049-.0019*np.cos(tab_angle)])
            pieces.mesh('拉链 · 拉片',*tubes(knob,.0014,7,True),'silver',level=1)
        else:
            fasten = []
            for i in np.linspace(4,len(path)-5,3 if high else 6,dtype='i'):
                fasten.append(oval(path[i]+[0.,0.,.002],np.array([.0068,.0068,.0025]),14,7))
            pieces.multi('门襟 · 衣扣',fasten,'accent',level=1)
    # Trousers with a high enough waistband to remain under the shirt as hips rotate.
    waist = loop(15773,16056)
    feet = [loop(16634,16649),loop(15330,15345)]
    rings = [waist,*feet]
    fp = pattern.cut(rings,np.array([.095,.81,.14])*s)
    assert 450 < len(fp) < 1450, len(fp)
    ids = np.unique(fp)
    calf = np.clip((.75-y)*3.,0.,1.)
    shin = np.clip((.36-y)*6.,0.,1.)
    across = np.arctan2(x-t*(.111+(.90-y)*.097),z-.01)
    knee = np.exp(-((y-.494)/.111)**2)
    folds = (.0065*np.cos(y*77+x*57+z*16) + .0037*np.sin(y*142+across*1.3))*knee
    folds += .0062*shin*np.sin(y*123+x*27+across*1.84)
    folds += .0041*np.sin(4*across+y*3.42)*calf
    relief = (.008+calf*.011 + folds + shin*.009)*s
    pants = a.rest+pattern.normal*relief[:,None]
    pants = pattern.smooth(pants,ids,.213,1)
    for rim in feet:
        pants[rim,1] -= .024*s
    pants = a.deform(pants)
    pieces.mesh('长裤 · 膝褶与裤腰',pants,fp,'bottom',level=2,solid=.0024)
    cuffs(pieces,'折脚与腰头',pants,fp,rings,[.028,.019,.019],'hem','stitch')
    # Follow a consistent outside column of quads for the outseam.
    join = []
    under = []
    for sign in [-1,1]:
        samples = ids[(x[ids]*sign>0)&(y[ids]<.969)]
        n = normals(pants,fp)
        side_path = []
        for yy in np.linspace(.133,.937,24):
            proximity = (y[samples]-yy)**2+(z[samples]-.006)**2*.22
            j = samples[np.argmax(sign*x[samples]-proximity*29)]
            if not side_path or j != side_path[-1]:
                side_path.append(j)
        p = smooth(pants[side_path]+n[side_path]*.0003,100)
        join.append(tubes(p,.00151,6))
        under.extend(np.stack([p[:-1:2],p[1::2]], axis=1))
    pieces.multi('裤缝 · 双侧滚边',join,'hem',level=0)
    pieces.fibres('裤缝 · 走线',under,.00019,'stitch')
    # Visible skin is limited to face, neckline and exposed arms with articulated hands.
    body = np.array(a.groups['body'])
    fi, uv = body[:,:,0],body[:,:,1]
    cx,cy,cz = (a.rest[fi].mean(1)/s).T
    exposed = ((cy>1.397)&(np.abs(cx)<.141)) | ((np.abs(cx)>(.411 if long else .24))&(cy>.63))
    return fi[exposed], a.uv[uv[exposed]]

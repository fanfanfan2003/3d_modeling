"""Guangji bronze figures, inverse posing. The authored points use east/north/up
at the spring, no live capture. The CC0 MH08 shapes and skin weights come from
the project's local people library. Only the exposed areas of clothed castings
are emitted. No human skin, eye, hair or clothing textures are applied.
"""
from dataclasses import dataclass
from functools import lru_cache
from math import pi, tau
import numpy as np
from scipy.spatial.transform import Rotation
from people.body import Adult
from people.pieces import smooth, tubes, grid, oval, unit

# Copper alloy. The exposed metal is lighter on contact areas. All pieces,
# including garments, irises, water, braid and raised lips, use the same BRDF.
B='bronze:#463932'
TROUSER='bronze:#473b34'
SKIN='bronze:#4b4039'
DARK='bronze:#211d1c'
HIGH='bronze:#79604c'
RIM='bronze:#4c4038'
BUFF='bronze_polished:#967554'
GOLD='bronze_polished:#c89c63'
HAIR='bronze:#2d2825'
Z=np.array((0.,0.,1.))

def frame(front,up=Z):
    f=unit(front)
    l=unit(np.cross(up,f))
    return np.column_stack([l,np.cross(f,l),f])

def loft(g,rows,color,close=True,cap=False):
    a=np.array(rows)
    h,w,_=a.shape
    f=grid(h,w,close)
    g.geom(a.reshape(-1,3).tolist(),f.tolist(),color)
    if cap:
        g.face(a[0][::-1],color)
        g.face(a[-1],color)
    return a

def line(g,points,r,c=RIM,n=8,count=0,loop=False):
    p=smooth(points,count,loop) if count else np.array(points)
    v,f=tubes(p,r,n,loop)
    g.geom(v.tolist(),f.tolist(),c)
    return p

def bead(g,q,r,c=RIM,axes=None,n=16):
    p,f=oval(np.zeros(3),r,n,max(6,n//2))
    if axes is not None:p=p@axes.T
    g.geom((p+q).tolist(),f.tolist(),c)

def colors(g,weight,low,high,polish=.53):
    """Blend points within a single material, without introducing normal seams."""
    def rgb(key):
        return np.array(list(bytes.fromhex(key.partition('#')[2])))
    x=np.asarray(weight).ravel()
    pal=np.rint(np.linspace(rgb(low),rgb(high),48)).astype('uint8')
    keys=np.array([('bronze_polished:#' if i>=47*polish else 'bronze:#')+p.tobytes().hex()
                   for i,p in enumerate(pal)])
    g.c[-len(x):]=keys[np.clip(np.rint(47*x),0,47).astype(int)].tolist()

def align(u,v):
    u=unit(u)
    v=unit(v)
    a=np.cross(u,v)
    dp=np.clip(u@v,-1,1)
    if dp<-.999999:
        return Rotation.from_rotvec(pi*unit(np.cross(u,np.eye(3)[np.argmin(abs(u))]))).as_matrix()
    m=np.array([[0,-a[2],a[1]],[a[2],0,-a[0]],[-a[1],a[0],0]])
    return np.eye(3)+m+m@m/(1+dp)

def relocate(p,q,r,s,basis=np.eye(3),radius=1.):
    """Shortest swing to new segment, preserving roll, with axial stretch."""
    a=q-p
    b=s-r
    axis=unit(b)
    scale=np.linalg.norm(b)/np.linalg.norm(a)
    out=(radius*np.eye(3)+(scale-radius)*np.outer(axis,axis))@align(basis@a,b)@basis
    return out,r-out@p

def anchored(p,r,basis):
    return basis,r-basis@p

def mapped(t,p):
    return np.asarray(p)@t[0].T+t[1]

@dataclass
class Hand:
    # For a grip: pivot at handle centre. For relaxed fingers: middle knuckle.
    pivot:tuple
    axis:tuple            # direction towards index finger
    reach:tuple           # wrist to knuckles
    curve:float=0.        # 0 open; 1 tightly closed
    radius:float=0.       # handle radius in m

@dataclass
class Pose:
    label:str
    target_height:float
    skull:tuple
    look:tuple
    shoulders:tuple       # coordinates in anatomical left/right order throughout
    elbows:tuple
    hands:tuple
    hips:tuple
    knees:tuple
    ankles:tuple
    toes:tuple            # horizontal directions, not positions
    scale:float=1.
    headwidth:float=1.1

@lru_cache(None)
def base_actor(role,height):
    opts={
        '挑夫':dict(sex='male',muscle=.72,weight=.12,age=.54),
        '汲水者':dict(sex='male',muscle=.58,weight=.19,age=.41),
        '浣衣者':dict(sex='female',muscle=.16,weight=.17,age=.19),
        '童子':dict(sex='male',age=0.,shape={
            'macrodetails/asian-male-young':-1.,
            'macrodetails/asian-male-child':1.,
            'macrodetails/universal-male-young-averagemuscle-averageweight':-1.,
            'macrodetails/universal-male-child-averagemuscle-averageweight':1.})}
    return Adult(dict(height=height,**opts[role]))

def subdivide(v,f):
    """One shared-edge Catmull–Clark pass. Input contains quads only."""
    iv=np.arange(len(v))
    a=f.ravel()
    b=np.roll(f,-1,axis=1).ravel()
    key=np.minimum(a,b)*len(v)+np.maximum(a,b)
    edges,eidx,mul=np.unique(key,return_inverse=True,return_counts=True)
    i,j=edges//len(v),edges%len(v)
    mid=(v[i]+v[j])*.5
    centers=v[f].mean(1)
    new=mid*2
    np.add.at(new,eidx,np.repeat(centers,4,axis=0))
    new/=2+mul[:,None]
    new[mul==1]=mid[mul==1]
    C=np.zeros_like(v)
    R=np.zeros_like(v)
    np.add.at(C,a,np.repeat(centers,4,axis=0))
    np.add.at(R,a,mid[eidx])
    count=np.maximum(1,np.bincount(a,minlength=len(v)))[:,None]
    updated=(C+2*R)/(count*count)+(1-3/count)*v
    boundary=np.r_[i[mul==1],j[mul==1]]
    updated[boundary]=v[boundary]
    h=eidx.reshape(f.shape)+len(iv)
    k=np.broadcast_to((np.arange(len(f))+len(iv)+len(mid))[:,None],f.shape)
    out=np.stack((f,h,k,np.roll(h,1,axis=1)),axis=-1)
    return np.vstack((updated,new,centers)),out.reshape(-1,4)

class Cast:
    """Fit the armature to an individual set of authored contact points."""
    def __init__(self,d):
        self.pose=d
        self.role=d.label
        self.scale=d.scale
        self.A=base_actor(d.label,d.target_height)
        self.S,self.E,self.H,self.K,self.F=map(np.asarray,(d.shoulders,d.elbows,d.hips,d.knees,d.ankles))
        self.head=np.array(d.skull)
        self.face=frame(d.look)
        self.spine=self.S.mean(0)-self.H.mean(0)
        self.left=unit(self.S[0]-self.S[1])
        self.front=unit(np.cross(self.left,self.spine))
        self.up=np.cross(self.front,self.left)
        self.body=np.column_stack((self.left,self.up,self.front))
        self.anatomy()
        self.hand_frames=[]
        self.wrists=[]
        for i,end in enumerate(('.L','.R')):
            self.arm(i,end,d.hands[i])
            self.leg(i,end)
        # Reuse the published per-bone weight map, with individual affine maps
        # joining the landmarks instead of generic gait rotations.
        a=self.A
        a.transforms=self.maps
        self.v=a.deform(a.rest)
        self.f=np.array([[c[0] for c in f] for f in a.groups['body']],int)
        self.select()

    def anatomy(self):
        a=self.A
        at=a.head
        s=(at['upperarm01.L']+at['upperarm01.R'])*.5
        hip=(at['upperleg01.L']+at['upperleg01.R'])*.5
        scale=np.linalg.norm(self.S[0]-self.S[1])/(2*at['upperarm01.L'][0])
        trunk=anchored(s,self.S.mean(0),self.body@np.diag([scale,np.linalg.norm(self.spine)/(s[1]-hip[1]),.98]))
        self.hair_scale=self.pose.headwidth
        k=self.hair_scale
        skull=(at['eye.L']+at['eye.R'])*.5
        skull[2]=at['head'][2]
        self.head_origin=skull
        self.headmap=anchored(skull,self.head,self.face@np.diag([k,1+.7*(k-1),1+.65*(k-1)]))
        self.maps={b:trunk for b in a.bones}
        for b in a.weights:
            nm=b
            while nm and nm!='head':
                nm=a.bones[nm]['parent']
            if nm=='head':self.maps[b]=self.headmap
        root=at['neck01']
        end=at['head']
        neck=relocate(root,end,mapped(trunk,root),mapped(self.headmap,end),self.body,1.035)
        for j in (1,2,3):
            self.maps['neck0'+str(j)]=neck
        self.neck=mapped(trunk,root)

    def arm(self,i,end,hand):
        a=self.A
        side=1 if i==0 else -1
        head=lambda nm:a.head[nm+end]
        S,E,W=head('upperarm01'),head('lowerarm01'),head('wrist')
        kd=lambda j,k:f'finger{j}-{k}'
        def wrist_axes(idx,d):
            x=unit(idx)
            y=unit(d-x*(x@d))
            return np.column_stack((x,y,side*np.cross(x,y)))
        middle=head(kd(3,1))
        rest=wrist_axes(head(kd(2,1))-head(kd(5,1)),middle-W)
        dest=wrist_axes(hand.axis,np.asarray(hand.reach))
        index,down,back=dest.T
        pivot=np.asarray(hand.pivot)
        knuckle=pivot
        if hand.radius:
            knuckle=pivot+back*(hand.radius+.008)-down*.024
        k=1.08 if self.role!='童子' else 1.025
        R=dest@rest.T
        palm=anchored(middle,knuckle,R*k)
        wrist=mapped(palm,W)
        self.wrists.append(wrist)
        self.hand_frames.append(dest)
        upper=relocate(S,E,self.S[i],self.E[i],self.body,1.18)
        lower=relocate(E,W,self.E[i],wrist,R,1.23)
        for j in ['01','02']:
            self.maps['upperarm'+j+end]=upper
            self.maps['lowerarm'+j+end]=lower
        self.maps['wrist'+end]=palm
        for j in range(1,5):
            self.maps[f'metacarpal{j}'+end]=palm
        for j in range(1,6):
            src=[head(kd(j,k)) for k in (1,2,3)]+[a.tail[kd(j,3)+end]]
            dst=[mapped(palm,src[0])]
            if hand.radius:
                r=hand.radius
                if j==1:
                    # Thumb rests behind the bar and closes over the index.
                    off=[(.042,-.031,-r-.008),(.049,-.011,-r-.012),(.038,.006,-r-.006)]
                    dst.extend([pivot+dest@q for q in off])
                else:
                    width=(dst[0]-pivot)@index
                    a1=(j-3.3)*.0018
                    t=(1,.92,.75) if j==5 else (1,1,1)
                    off=[(width+a1,-.002,r+.01),
                         (width+a1,(r+.006)*t[1],.014),
                         (width,(r+.006)*t[2],-.012 if j!=5 else -.005)]
                    dst.extend([pivot+dest@q for q in off])
            else:
                for seg in range(3):
                    vec=R@(src[seg+1]-src[seg])*k
                    turn=Rotation.from_rotvec(-side*hand.curve*index*(seg+1)*(.19 if j==1 else .79))
                    dst.append(dst[-1]+turn.apply(vec))
            for seg in range(3):
                self.maps[kd(j,seg+1)+end]=relocate(src[seg],src[seg+1],dst[seg],dst[seg+1],R,k)

    def leg(self,i,end):
        a=self.A
        at=a.head
        h,k,f=[at[b+end] for b in ('upperleg01','lowerleg01','foot')]
        foot=frame((*self.pose.toes[i],0.))
        origin=self.F[i].copy()
        bare=self.role in ('童子','浣衣者')
        if bare:origin[2]=.136+f[1]
        link=anchored(f,origin,foot)
        for nm in a.weights:
            if nm.endswith(end) and (nm.startswith('toe') or nm.startswith('foot')):
                self.maps[nm]=link
        for j in ('01','02'):
            self.maps['upperleg'+j+end]=relocate(h,k,self.H[i],self.K[i],self.body)
            self.maps['lowerleg'+j+end]=relocate(k,f,self.K[i],origin,foot,1.04)

    def select(self):
        a=self.A
        # Keep the unbroken shoulder, forearm, neck, face, calf and feet.
        # Hidden faces behind the trousers and shirt are not exported.
        arm=np.zeros(len(a.rest))
        for nm,(i,w) in a.weights.items():
            if 'arm' in nm or nm.startswith(('finger','metacarpal','wrist')):
                arm[i]+=w
        height=a.rest[:,1]
        leg=np.mean([a.head['lowerleg01.L'][1],a.head['foot.L'][1]])
        bare=self.role in ('童子','浣衣者')
        exposed=(height>a.head['upperarm01.L'][1]-.16*self.scale)|(arm>.18)
        if bare:exposed|=height<leg+.065*self.scale
        self.f=self.f[exposed[self.f].all(1)]
        # Compress the invisible chest into the vest lining. Preserve free arms.
        at=a.head['upperarm01.L'][1]
        w=np.clip((at+.048*self.scale-height)/(.12*self.scale),0.,1.)*np.clip(1.-arm*2,0.,1.)
        w[height<leg]=0.
        p=self.v-self.S.mean(0)
        self.v-=w[:,None]*(.22*(p@self.front)[:,None]*self.front+.17*(p@self.left)[:,None]*self.left)

    def finish(self,g):
        i,rev=np.unique(self.f.ravel(),return_inverse=True)
        v,f=subdivide(self.v[i],rev.reshape(self.f.shape))
        if self.role in ('童子','浣衣者'):
            # Set each bare foot down independently after smoothing, allowing
            # for the 2 mm difference between centre slabs and perimeter stones.
            foot=((v[:,None,:2]-self.F[None,:,:2])**2).sum(-1).argmin(1)
            radius=np.maximum(np.max(abs(v[:,:2]),1),np.sum(abs(v[:,:2]),1)/np.sqrt(2))
            surface=np.where(radius>1.59,.134,.136)
            for i in [0,1]:
                ids=(foot==i)&(v[:,2]<.249)
                lift=(v[ids,2]-surface[ids]).min()
                v[ids,2]-=lift*np.clip((.249-v[ids,2])/.061,0.,1.)
        g.geom(v.tolist(),f.tolist(),SKIN)
        # Visitors have polished the crown, fingertips and toes by touching.
        q=(v-self.head)@self.face
        k=np.clip((q[:,1]/self.hair_scale-.043)/.072,0,1)
        # Keep the highlight mask on the crown even when looking down.
        k*=np.clip((.199-np.linalg.norm(q,axis=1))/.036,0.,1.)
        if self.role not in ('挑夫','童子'):k*=.1
        for pivot in (h.pivot for h in self.pose.hands):
            k=np.maximum(k,.64*np.exp(-np.sum((v-pivot)**2,1)/.0042))
        if self.role in ('童子','浣衣者'):
            k=np.maximum(k,.395*np.clip((.204-v[:,2])/.05,0.,1.))
        colors(g,k,SKIN,GOLD if self.role=='童子' else 'bronze:#a18c77')
        self.eyes(g)

    def eyes(self,g):
        a=self.A
        k=self.hair_scale
        for end,sign in (('.L',1),('.R',-1)):
            center=mapped(self.headmap,a.head['eye'+end])
            bead(g,center,.014*k,HIGH,self.face,20)
            bead(g,center+.0132*k*self.face[:,2],(.005*k,.005*k,.0019),DARK,self.face)
            # Slightly raised cast eyebrows, with tapered ends.
            points=[]
            eye=a.head['eye'+end]
            ids=a.trunk
            q=a.rest[ids]
            for r in np.linspace(-1,1,14):
                x=eye[0]+sign*r*.024*self.scale
                y=eye[1]+(.019+.005*(1-r*r)-.003*r)*self.scale
                w=((q[:,0]-x)**2+(q[:,1]-y)**2)
                w[q[:,2]<eye[2]]+=100
                near=np.argpartition(w,4)[:4]
                z=np.average(q[near,2],weights=1/(w[near]+1.e-7))
                points.append(mapped(self.headmap,[x,y,z]))
            line(g,points,.0037*self.scale*np.sin(np.linspace(.2,3.04,len(points))),DARK,7)

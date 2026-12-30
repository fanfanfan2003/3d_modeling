"""Fit the 2017 tower and rounded front, cross-check against exit 3.
Input coordinates in the west entrance file are pixels relative to (1960, 680).
Z is height above the ENU ground. Priors are provisional. See README.md.
"""
import sys
from pathlib import Path
import csv
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'src'))
from station_detail import CAMERAS as ST
import numpy as np
from math import *
from scipy.optimize import least_squares
class Rig:
 def __init__(self,pose,w=4096):
    eye,target,lens,_,_,_,angle=pose
    self.eye=np.array(eye)
    forward=np.subtract(target,eye)
    forward/=np.linalg.norm(forward)
    right=np.cross(forward,[0,0,1])
    right/=np.linalg.norm(right)
    up=np.cross(right,forward)
    a=radians(angle)
    self.axes=np.array([cos(a)*right+sin(a)*up,sin(a)*right-cos(a)*up,forward])
    self.center=np.array([w*.5,w*.375])
    self.f=w*lens/36
 def ray(self,u,v):
    return np.array([* (([u,v]-self.center)/self.f),1])@self.axes
 def xy(self,x,y,z):
    p=self.axes@([x,y,z]-self.eye)
    return self.f*p[:2]/p[2]+self.center
 def at(self,u,v,h):
    d=self.ray(u,v)
    return self.eye+d*(h-self.eye[2])/d[2]
 def plane(self,u,v,x,y,az):
    a=radians(az)
    n=np.array([cos(a),sin(a),0]); r=np.array([sin(a),-cos(a),0])
    o=np.array([x,y,0]);d=self.ray(u,v)
    s=self.eye+d*(o-self.eye).dot(n)/d.dot(n)
    return np.array([(s-o).dot(r),s[2]])
a,b=[Rig(ST[n]) for n in ('exit1','station')]
# The initial fit used this 4.5 degree exit orientation. The final station, shifted
# to 8.71 degrees during the joint street alignment, is tested by check.py.
c=Rig(((18.489289014,124.298420668,1.954),
       (18.660604713,112.299643608,2.242034623),28.082,4/3,None,5.6,-.889))
De=pi/180
def pose(ex,ey,ez,yaw,pitch,roll,lens):
 return ((ex,ey,ez),(ex+sin(yaw*De),ey+cos(yaw*De),ez+tan(pitch*De)),lens,4/3,None,5.6,roll)
def xy(pt,x,y,ang):
 u,v,z=pt;t=radians(ang)
 return np.array([x+u*cos(t)-v*sin(t),y+u*sin(t)+v*cos(t),z])
def clock(C,ps):
 tx,ty,ta,w,zt,collar,r,c,h,rd=ps[:10]
 def loc(u,v,z):return C.xy(*xy((u,v,z),tx,ty,ta))-[1960,680]
 def out():
  z=zt;zc=zt+collar;zd=zc+c
  for w1,z1,pts in [
   (w,z,[(0,0),(1145,430),(1491,455)]),
   (w+.76,z+collar*.34,[(0,0),(1133,378),(1500,403)]),
   (w+.65,zc,[(937,405),(1130,280),(1493,316)]),
   (r+.85,zc+2*c,[(931,195),(1107,65),(1423,95)])]:
   for (i,j),point in zip([(-1,-1),(1,-1),(1,1)],pts):
    if point[0]>0:yield loc(i*w1*.5,j*w1*.5,z1)-point
  for point,pt in [((0,-r/2-.14,zd),(1041,248)),((r/2+.14,0,zd),(1262,206)),((0,-r/2-.41,zc+2*c+h),(1012,73)),((r/2+.41,0,zc+2*c+h),(1263,17))]:yield loc(*point)-pt
  yield (loc(w/2,-w/2,9)[0]-1215,0)
 return np.ravel(list(out()))
def bow(C,ps):
 bx,by,ba,w,ro,bo,hg,hb,hm,xe,depth=ps[10:]
 def loc(u,v,z):return C.xy(*xy((u,v,z),bx,by,ba))-[1960,680]
 def out():
  for u,z,pt in [(0,bo+hg,(595,547)),(0,bo-.7,(590,655)),(0,hb,(615,867)),(0,hm,(647,1337)),(0,.36,(667,1643))]:
   yield loc(u,0,z)-pt
  for i,pt in enumerate([(454,757),(618,761),(755,780)]):
   ax=(i-1)*w/3/ro;yield loc(sin(ax)*ro,ro*(1-cos(ax)),hb+(bo-hb)*.47)-pt
  b=w/ro/2
  for s,pt in [(-1,(385,631)),(1,(797,667))]:
   yield loc(s*ro*sin(b),ro*(1-cos(b)),bo+.12)-pt
  for s,pt in [(-1,(388,705)),(1,(800,733))]:
   yield loc(s*ro*sin(b),ro*(1-cos(b)),bo-(bo-hb)*.27)-pt
  yield loc(-w/2-xe,depth,bo+.05)-[64,604]
  yield loc(-w/2-xe,depth,bo-(bo-hb)*.27)-[80,687]
  yield loc(w/2+xe,depth,bo+.05)-[970,671]
 return np.ravel(list(out()))
cam=[-28,-7,1.7,110,13.67,0,28.8]
s0=[51,-74,160,11.9,41.8,4.7,9.6,3.45,1.95,3.65,64,-52,205,12.75,18.5,34.01,3,25.98,10.4,8.91,1.6]
limits=[3,4,1.8,1.,4,1.,1.,1.,.7,.4,6,7,7,1.8,7.,3,1.,3,1.8,1.1,.6]
def joint(x,disp=False):
 C=Rig(pose(*x[:7]),4032)
 ps=x[7:];tx,ty,ta,w,zt,collar,r,d,h,rd,bx,by,ba,bspan,rho,bo,hg,hb,hm,xe,depth=ps
 out=np.r_[clock(C,ps),bow(C,ps)]
 at=zt+collar+d*2+h
 right_apex=xy((r*.5+.41,0,at),tx,ty,ta)
 left_apex=xy((0,-r*.5-.41,at),tx,ty,ta)
 corner=xy((-w/2,-w/2,0),tx,ty,ta)
 other=xy((bspan/2+xe,depth,0),bx,by,ba)
 angle_shift=xy((other[0]-corner[0],other[1]-corner[1],0),0,0,-ba)
 post17=C.xy(*xy((bspan/2+xe-.585,depth-1.04,bo-.4),bx,by,ba))-[1960,680]
 post17b=C.xy(*xy((bspan/2+xe-.585,depth-1.04,hm),bx,by,ba))-[1960,680]
 medali=C.xy(*xy((-bspan/2-xe*.75,depth,(bo+hb)*.5-.6),bx,by,ba))-[1960,680]
 medalo=C.xy(*xy((bspan/2+xe*.25,depth,(bo+hb)*.5-.6),bx,by,ba))-[1960,680]
 meda17=C.xy(*xy((0,0,bo+hg),bx,by,ba))-[1960,680]
 arch3=c.xy(*left_apex);arch3w=c.xy(*right_apex);rod3=c.xy(tx,ty,at+2.3)
 if disp:print('3',arch3,arch3w,rod3,'pts',post17,post17b,medali,medalo,'corner',corner,other,angle_shift,meda17)
 return np.r_[out/6,(x[:7]-cam)/[7,7,.12,5,1.,.8,.4],(ps-s0)/np.array([3,6,1.8,2.5,7,1.5,2.,1.,.7,.4,6,7,14,2.8,7.,5,1.,4,2.8,1.8,.9]),[(w-r-1.8)/.6],(arch3-[1557,716])/10,(arch3w-[1705,734])/10,(rod3-[1610,658])/15,(angle_shift[:2]-[0,0])/.8,(post17-[983,682])/18,(post17b-[1021,1315])/24,(medali-[167,776])/12,(medalo-[867,826])/12]

def calculate():
 x=least_squares(joint,cam+s0,max_nfev=350).x
 # Final similarity adjustment. Resolve paving clearance, then place the roadside fence at the east curb.
 scale,rot=1.048,4.
 def T(x0,y0,z):
  return np.round(xy(((x0-x[7])*scale,(y0-x[8])*scale,z*scale),65.23,-89.75,rot),3)
 p=x[7:]
 print("Raw",x)
 print("Eye",T(*x[:3]),x[3]-rot,x[4:7])
 print("Hualian",T(*p[:2],0),p[2]+rot,p[3:10]*scale)
 print("Arc",T(*p[10:12],0),p[12]+rot,p[13:]*scale)
 # Ray bundle on features common to the two photographs of the silver corner.
 # Roof outlines and the partially occluded logo are lower-confidence controls.
 pairs=[
    ("玻璃塔顶左",1981,292,189,553),
    ("玻璃塔顶折点",2044,282,221,542),
    ("玻璃塔顶右",2120,302,323,560),
    ("圆徽估计中心",2321,205,645,435),
    ("弧墙顶线左",2202,20,453,300),
    ("侧檐顶",1808,77,59,305),
    ("侧檐折角",1878,1,114,271),
    ("侧墙广告框上楣",1879,554,46,810)]
 with Path(__file__).with_name('rays.csv').open('w',encoding='utf-8-sig',newline='') as fp:
    out=csv.writer(fp)
    out.writerow(["部位","1号图u","1号图v","2号图u","2号图v","拟合X","拟合Y","拟合Z","1号误差u","1号误差v","2号误差u","2号误差v"])
    for name,u,v,s,t in pairs:
        fit=least_squares(lambda p:np.r_[a.xy(*p)-[u,v],b.xy(*p)-[s,t]],[-34,55,40])
        out.writerow([name,u,v,s,t,*np.round(fit.x,3),*np.round(fit.fun,2)])
if __name__=='__main__':calculate()

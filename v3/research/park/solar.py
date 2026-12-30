"""Estimate sun angles for the south gate using two shadow boundaries.
The working camera and the two plane constraints are documented in README.md.
"""
from pathlib import Path
import csv
import numpy as np
from PIL import Image,ImageOps
from scipy.optimize import least_squares
from camera_fit import camera,fit
from scipy.ndimage import gaussian_filter
from math import atan2,degrees,hypot,sin,cos

HERE=Path(__file__).resolve().parent
SOURCE=HERE.parents[2]/'references/江阴老城中心/park/images/P05_yimen_front_2017.jpg'
def photo(key):
 return ImageOps.exif_transpose(Image.open(SOURCE))
d,_=fit()
def flat(k,u,v,axis,value):
 def residual(vs):
  p=list(vs)
  p.insert(axis,value)
  return np.subtract(camera(k,p,d),[u,v])
 return np.round(1000*least_squares(residual,[0,1]).x)
records=[]
arr=np.asarray(photo('P05').crop((107,695,1157,1403)).resize((1100,742)),float)
sig=gaussian_filter(arr[:,:,0]-arr[:,:,2],4)
def project(u,v,plane):
 i=(u*1050/1100+107)*750/1280
 j=(v*708/742+695)*1000/1707
 x,y=flat("P05",i,j,*plane)/1000
 return [round(i,2),round(j,2),float(x),float(y)]
def boundary(plane,n,a,b,r,f):
 h=np.gradient(sig,axis=n)
 points=[]
 for u in range(a,b,12):
  if n==1 and 213<u<286:continue
  p=round(f(u))
  if n==0:
   t=max(1,p-r);j=t+np.argmax(h[t:p+r,u])
   if h[j,u]<.32:continue
   q=project(u,j,plane)
  else:
   t=max(1,p-r);j=t+np.argmax(h[u,t:p+r])
   if h[u,j]<.32:continue
   q=project(j,u,plane)
  points.append(q)
  records.append(["地坪" if n==0 else "东墙",*q])
 z=np.asarray(points)
 x0,x1=(z[:,2],z[:,3]) if n==1 else (z[:,3],z[:,2])
 m,c=np.polyfit(x0,x1,1)
 r=least_squares(lambda t:t[0]*x0+t[1]-x1,x0=(m,c),loss='soft_l1',f_scale=.05)
 print(n,len(points),r.x,points[::4])
 return float(r.x[0])
a=boundary((2,0),0,140,830,24,lambda x:744-.272*x)
b=boundary((0,2.295),1,45,426,21,lambda y:1086-.606*y)
x=a*cos(-.148)-sin(-.148)
y=a*sin(-.148)+cos(-.148)
print('ENU',x,y,b,'az',180+degrees(atan2(x,y)),'alt',degrees(atan2(-b,hypot(x,y))))

with open(HERE/'solar_edges.csv','w',encoding='utf-8-sig') as fp:
 w=csv.writer(fp)
 w.writerow(['面','P05_u','P05_v','地面X或东墙Y_m','地面Y或东墙Z_m'])
 w.writerows(records)
from math import sin,cos,pi,atan2,hypot,radians,degrees,asin
from datetime import datetime
def solar(dt):
 d=dt.timetuple().tm_yday
 h=dt.hour+dt.minute/60
 g=2*pi/365*(d-1+(h-12)/24)
 eq=229.18*(.000075+.001868*cos(g)-.032077*sin(g)-.014615*cos(2*g)-.040849*sin(2*g))
 t=.006918-.399912*cos(g)+.070257*sin(g)-.006758*cos(2*g)+.000907*sin(2*g)-.002697*cos(3*g)+.00148*sin(3*g)
 ha=radians((h*60+eq+4*120.267-480)/4-180)
 p=radians(31.908)
 x=cos(t)*sin(ha);y=sin(p)*cos(t)*cos(ha)-cos(p)*sin(t);z=-(sin(p)*sin(t)+cos(p)*cos(t)*cos(ha))
 return [round(v,4) for v in (x,y,z,degrees(atan2(x,y))+180,-degrees(asin(z)),degrees(t))]
if __name__=='__main__':
 for minute in range(0,41,5):
  t=datetime(2017,12,16,15,minute)
  print(t,solar(t))

from math import sin,cos
from scipy.optimize import least_squares
import numpy as np
def projected(y,z,d,a,b,c,f,h,**kw):
 D=d*cos(a)+(z-h)*sin(a)
 return (b+y*f/D,c+f*(d*sin(a)-(z-h)*cos(a))/D)
P=dict(d=4.2,a=.62,b=600,c=398,f=795,h=1.56,z0=3.78,z1=4.7,z2=5.95,y1=1.56)
S=dict(d=.5,a=.14,b=8,c=10,f=55,h=.12,z0=.18,z1=.3,z2=.4,y1=.25)
def scores(X):
 q=dict(zip(P,X))
 r=[(v-P[k])/S[k] for k,v in q.items()]
 p=lambda y,z: projected(y,z,**q)
 for y,z,u,v,t in [(0,q['z2'],605,265,10),(0,q['z1'],606,407,3),(0,q['z0'],607,526,3),(-3.15,q['z0'],132,529,9),(3.15,q['z0'],1087,527,9),(-q['y1'],q['z0'],367,525,5),(q['y1'],q['z0'],846,520,5),(-q['y1'],q['z1'],390,403,5),(q['y1'],q['z1'],825,411,5)]:
  a,b=p(y,z);r.extend([(u-a)/t,(v-b)/t])
 return r
res=least_squares(scores,list(P.values()))
print(dict(zip(P,map(float,res.x))))
print(np.round(res.fun,1))

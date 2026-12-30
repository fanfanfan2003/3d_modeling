"""Fit idealized public stair and facade geometry using three front photographs.
Usage: python3 fit.py ; needs numpy, scipy. No image files or requests.
Coordinates below are on a 1320x990 grid, converted from 4096x3072.
Photos by 4084470 0.smil (CC BY 4.0), Wikimedia Commons. See README.md.
"""
from math import hypot,radians,sin,cos
import numpy as np
from scipy.optimize import least_squares

# Each riser: L bottom, R bottom, L top, R top. Entry 2 bottom is cropped.
steps=[
 [[181,722,1196,700,181,704,1196,681],
  [235,694,1138,676,235,675,1138,659],
  [286,668,1086,654,286,650,1086,637]],
 [[None,825,None,822,None,799,None,796],
  [50,786,1327,778,51,761,1326,754],
  [132,747,1247,741,132,723,1247,717]],
 [[239,745,1161,720,239,729,1161,705],
  [287,722,1110,698,287,705,1110,682],
  [333,697,1063,678,333,681,1063,662]]]
# Horizontal pairs on the front wall and roof. Each: L x,y, R x,y.
portal=[
 [[376,600,937,588],[375,385,934,382],[532,360,786,359],
  [239,248,1095,251],[240,201,1096,206]],
 [[332,643,1029,636],[337,386,1023,384],[524,354,839,353],
  [119,195,1252,195],[120,136,1250,136]],
 [[413,631,925,618],[408,425,917,419],[546,378,803,376],
  [301,352,1034,350],[301,330,1034,328]]]
# Bottom edges have a plinth, so ground height is allowed to differ slightly.
joints=[[114,111,107],[167,158,150],[106,103,99]]
F=27*hypot(1320,990)/hypot(36,24)
def projection(camera,xyz,f=F):
    x,d,h,yaw,tilt,roll=camera
    yaw,tilt,roll=map(radians,[yaw,tilt,roll])
    u,v,z=(np.asarray(xyz)-np.asarray([x,-d,h])).T
    a,b=u*cos(yaw)-v*sin(yaw),u*sin(yaw)+v*cos(yaw)
    Y,Z=b*cos(tilt)+z*sin(tilt),b*sin(tilt)-z*cos(tilt)
    return np.array([660+f*(a*cos(roll)-Z*sin(roll))/Y,
                     495+f*(a*sin(roll)+Z*cos(roll))/Y]).T

start=[-.75,8.8,1.67,3.8,1.2,-.5, -.14,6.25,1.67,.3,2.2,-.3, -1.1,9.8,1.7,3.5,2.7,-1.,
       7.5,.35,.99, 3.5,6.45,2.44,3.0,2.75, 2.8,7.75,3.47,.411, 1.4,7.45,3.28,.231, 1.0]
fields=['top_width','tread','joint','post_depth','clear_span','clear_head',
        'sign_width','sign_center_z','steel_overhang','steel_width','steel_soffit','steel_fascia',
        'curve_overhang','curve_width','curve_soffit','curve_fascia','curve_sign_proj']
def calculate(p,f=F,log=False):
    w,t,j,dp,c,H,s,z,o,U,e,l,oa,Ua,ea,la,sa=p[18:]
    dif=[]
    def add(a,b,r):dif.extend(np.atleast_1d((np.asarray(a)-b)/r))
    for i in range(3):
        camera=p[6*i:6*i+6]
        def pair(width,depth,height):
            return projection(camera,[[-width/2,depth,height],[width/2,depth,height]],f).ravel()
        vp=projection(camera,[[0,1e5,0]],f)[0]
        # External tile grids are references, not guaranteed parallel to the porch.
        add(vp,[[597,514],[673,551],[594,542]][i],[[20,12],[40,26],[20,12]][i])
        for k in range(3):
            dim=w+(2-k)*2*t
            q=np.r_[pair(dim,k*t,k*.15),pair(dim,k*t,(k+1)*.15)]
            v=steps[i][k]
            if v[0] is not None:
                add(q[::2],v[::2],4)
                add(q[1::2],v[1::2],1.8)
            else:
                add(q[1::2].reshape(2,2).mean(1),[823.6,798.2],1.6)
            width=pair(j,k*t,(k+.5)*.15)
            add(width[2]-width[0],joints[i][k],1.8)
        if i==2:o,U,e,l=oa,Ua,ea,la
        rows=[pair(c,dp,.45),pair(c,dp,.45+H),
              pair(s,dp-(sa if i==2 else .08),.45+z),
              pair(U,dp-o,e),pair(U,dp-o,e+l)]
        for r,(q,v) in enumerate(zip(rows,portal[i])):
            add(q[::2],v[::2],5 if r<2 else 3)
            add(q[1::2],v[1::2],6 if r==0 else 3)
        if log:
            print(i+1,'vp',vp.round(2),'camera',camera.round(3))
            print('portal residual px',np.round(np.asarray(rows)-portal[i],1))
    return dif
def solve(f=F):
    return least_squares(lambda p: calculate(p,f),start,loss='soft_l1',x_scale='jac')
if __name__=='__main__':
    print('equivalent f',F)
    result=solve()
    p=result.x
    calculate(p,log=True)
    for name,x in zip(fields,p[18:]):print(name,round(x,3))
    for mult in [.95,1.05]:
        print('test f multiplier',mult,solve(F*mult).x[18:].round(3))

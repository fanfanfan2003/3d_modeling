"""Multi-view adjustment from visually picked landmarks. Inputs are in the view sizes below.
Python 3 + numpy + scipy + csv. All position estimates are in metres.
"""
from math import pi, sin, cos, tan
import numpy as np, csv
from scipy.optimize import least_squares
V={'P02':(1280,850),'P05':(750,1000),'P06':(1280,960),'P26':(563,1000)}
W=23.
#  Parameters  centre, prior standard scale, lower, upper
model={
 'wall_depth':(6.5,.50,5.5,7.6),
 'eave_projection':(.36,.215,.05,.95),
 'post_x':(2.41,.16,2.,2.8),
 'post_z':(.18,.067,.08,.33),
 'strip_z':(2.854,.24,2.45,3.21),
 'doorhead':(3.09,.21,2.68,3.53),
 'eave_z':(3.73,.23,3.21,4.2),
 'ridge_z':(5.8,.42,4.9,6.97),
 'plaque_half':(.305,.07,.22,.41),
 'plaque_head':(3.69,.2,3.12,4.21),
 'plaque_foot':(2.875,.2,2.42,3.21),
 'plaque_standoff':(.34,.18,.03,.72),
 'sill_z':(1.036,.196,.75,1.36),
 'wing_post_x':(6.79,.42,5.93,7.48),
 'inner_wall_x':(2.207,.16,1.91,2.63),
 'plaque_tilt_y':(.123,.125,-.06,.45),
 'side_tablet_south_y':(-2.46,.40,-3.,-1.61),
 'side_tablet_north_y':(-1.29,.55,-1.75,-.34),
 'side_tablet_z0':(1.30,.22,.80,1.68),
 'side_tablet_z1':(2.12,.22,1.79,2.61),
}
params={'P02':[.09,-19.86,1.57,-.01,.094,0,855,0.],
        'P05':[.054,-9.21,1.521,-.019,.063,.011,790,0],
        'P06':[20.601,-13.112,1.533,-.98,.076,.003,1060,0.],
        'P26':[.59,-11.208,1.489,-.083,.034,.02,1350,0.]}
for k,(w,h) in V.items():
 for name,init,st in zip(['cx','cy','cz','yaw','tilt','roll','f','k1'],params[k],
     [15,10,.255,.8,.33,.047,{'P02':26,'P05':144,'P06':123,'P26':172}[k],.051]):
  model[k+'_'+name]=(init,st,init-4*st,init+4*st)
data={}
def pts(key,sig,**kwargs):
 for name,xy in kwargs.items():data[key,name]=(*xy,sig)
pts('P02',4,
   wall_SW=(40,601),wall_SE=(1235,592),eave_W=(41,404),eave_E=(1240,399),
   ridge_W=(164,304),ridge_E=(1113,301),
   strip_foot_W=(511,588),strip_foot_E=(763,586),
   strip_head_W=(512,449),strip_head_E=(761,450),
   foot_W=(511,595),foot_E=(764,594),
   wing_foot_W=(277,596),wing_foot_E=(991,594),
   sill_W=(269,538),sill_E=(995,536))
pts('P02',2,plaque_TW=(620,404),plaque_TE=(653,403),plaque_BW=(620,445),plaque_BE=(653,444),
    beam_W=(518,434),beam_E=(751,434))
pts('P05',4,foot_W=(58,811),foot_E=(692,816),strip_foot_W=(56,794),strip_foot_E=(697,798),
    strip_head_W=(69,446),strip_head_E=(686,453),beam_W=(94,409),beam_E=(666,414),
    back_W=(211,691),back_E=(530,697),beam_back_W=(219,487),beam_back_E=(528,490),
    wall_SW0=(78,811),wall_SE0=(672,807),joint_W=(169,727),joint_E=(579,728),
    inner_LW=(116,613),inner_LE=(634,618),inner_UW=(116,515),inner_UE=(634,524),
    inner_LW2=(159,606),inner_LE2=(591,608),inner_UW2=(159,523),inner_UE2=(591,528))
pts('P05',2.3,plaque_TW=(340,322),plaque_TE=(424,324),plaque_BW=(342,437),plaque_BE=(423,437))
pts('P06',5,
   wall_SW=(224,637),wall_SE=(774,725),eave_W=(220,500),eave_E=(735,392),ridge_W=(353,417),ridge_E=(977,221),
   foot_W=(372,654),foot_E=(461,662),wing_foot_W=(300,644),wing_foot_E=(587,689),
   sill_E=(589,623),sill_W=(302,599),eave_NE=(1151,451),wall_SE0=(469,664),wall_SW0=(378,652),
   inner_UW2=(460,546),inner_LW2=(459,586),inner_UW=(408,546),inner_LW=(408,584))
pts('P06',3,plaque_TW=(394,475),plaque_TE=(406,473),plaque_BW=(404,515),plaque_BE=(420,513))
pts('P26',4,plaque_TW=(253,146),plaque_TE=(368,151),plaque_BW=(245,315),plaque_BE=(357,320),
    beam_back_W=(25,396),beam_back_E=(416,407),joint_E=(506,722),back_E=(418,656),
    inner_LE2=(530,554),inner_UE2=(530,449))
# Western and eastern base corners in the oblique photo are partly hidden.
pts('P06',14,wall_SW=(232,637),wall_SE=(774,725),wall_SE0=(464,664),wall_SW0=(378,652))
def camera(k,p,d):
 x,y,z,a,b,r,f,k1=[d[k+'_'+q] for q in ('cx','cy','cz','yaw','tilt','roll','f','k1')]
 dx,dy,dz=np.subtract(p,(x,y,z))
 u=dx*cos(a)-dy*sin(a)
 v=dx*sin(a)+dy*cos(a)
 dep=v*cos(b)+dz*sin(b)
 vv=v*sin(b)-dz*cos(b)
 u,v=(u*cos(r)-vv*sin(r))/dep,(u*sin(r)+vv*cos(r))/dep
 g=f*(1+k1*(u*u+v*v))
 w,h=V[k]
 return w/2+u*g,h/2+v*g
def landmarks(d):
 y=d['wall_depth']*.5
 ep=d['eave_projection']
 out={}
 out['eave_NE']=(W*.5,y+ep,d['eave_z'])
 for i,s in zip('WE',(-1,1)):
  x=s*d['post_x']
  a=s*d['inner_wall_x']
  out['wall_S'+i]=(W*.5*s,-y,0)
  out['wall_S'+i+'0']=(a,-y,0)
  out['eave_'+i]=(W*.5*s,-y-ep,d['eave_z'])
  out['ridge_'+i]=(W*.5*s,0,d['ridge_z'])
  out['wing_foot_'+i]=(s*d['wing_post_x'],-y,0)
  out['sill_'+i]=(s*d['wing_post_x'],-y,d['sill_z'])
  out['foot_'+i]=(x,-y,0)
  out['strip_foot_'+i]=(x,-y-.11,d['post_z'])
  out['strip_head_'+i]=(x,-y-.11,d['strip_z'])
  out['beam_'+i]=(a,-y,d['doorhead'])
  out['beam_back_'+i]=(a,y,d['doorhead'])
  out['back_'+i]=(a,y,0)
  out['joint_'+i]=(a,0,0)
  out['plaque_T'+i]=(s*d['plaque_half'],-y-d['plaque_standoff']-d['plaque_tilt_y'],d['plaque_head'])
  out['plaque_B'+i]=(s*d['plaque_half'],-y-d['plaque_standoff'],d['plaque_foot'])
  for suffix,which in zip(('','2'),('south','north')):
   out['inner_L'+i+suffix]=(a,d['side_tablet_'+which+'_y'],d['side_tablet_z0'])
   out['inner_U'+i+suffix]=(a,d['side_tablet_'+which+'_y'],d['side_tablet_z1'])
 return out
def fit():
 x,sig,lo,hi=map(np.array,zip(*model.values()))
 def obj(v):
  d=dict(zip(model,v))
  l=landmarks(d)
  r=list((v-x)/sig)
  for (k,q),(i,j,t) in data.items():
   a,b=camera(k,l[q],d);r.extend(((a-i)/t,(b-j)/t))
  return r
 rs=least_squares(obj,x,bounds=(lo,hi),loss='soft_l1',f_scale=1.7,x_scale='jac')
 d=dict(zip(model,rs.x))
 return d,landmarks(d)
if __name__=='__main__':
 d,l=fit()
 for k,v in d.items():print(k,round(v,4))
 for (k,q),(i,j,t) in data.items():
  a,b=camera(k,l[q],d)
  print(k,q,(i,j),round(a-i,1),round(b-j,1))

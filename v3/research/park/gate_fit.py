from camera_fit import *
V['P09']=(1280,850)
names=['cx','cy','cz','yaw','tilt','roll','f','k1']
initial=[9,-15,1.55,-.49,.13,0,855,0,12,3.68,7.55,2.25,5.23,6.23,2.4,.42,4.1,2.75]
scale=[10,10,.23,.65,.15,.02,42,.041,9,.85,1.4,.5,.9,1.35,.95,.084,.9,.56]
def obj(v,show=False):
 d={'P09_'+p:w for p,w in zip(names,v)}
 r=list((v-initial)/scale)
 D,B,H,L,K,U,M,P,N,Q=v[8:]
 for s,f in zip((-1,1),[
 [(464,552),(457,442),(525,374),(693,553),(308,593),(305,190),(300,487),(308,310),(307,255),(92,624),(86,455)],
 [(1268,579),(1276,413),(1231,312),(875,575),(687,613),(688,91),(688,465),(680,253),(680,178),(672,696),(665,418)]]):
  pts=[(11.5*s,D-3.15,P),(11.5*s,D-3.93,3.72+P),(11.5*s,D,6.56+P),(2.426*s,D-3.15,P),(s*B,0,P),(s*B,0,H),(s*B,-.49,L),(s*B,-.4,K),(s*B,-.4,U),(s*N,-M,.0),(s*N,-M,Q)]
  for p,(i,j),t in zip(pts,f,[13,6,5,20,11,6,14,9,9,18,19]):
   u,w=camera('P09',p,d)
   r.extend([(u-i)/t,(w-j)/t])
   if show:print((i,j),round(u),round(w),round(np.hypot(u-i,w-j),1))
 return r
sol=least_squares(obj,initial,loss='soft_l1',f_scale=1.4)
print(dict(zip(names+'gap half_span height base_top lintel sill lion_offset plinth_h lion_x lion_h'.split(),sol.x.round(4).tolist())))
obj(sol.x,True)

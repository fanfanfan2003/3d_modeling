"""Provisional placements from partial car silhouettes in E17.
1240 x 930 display coordinates, top 704 rows omitted when taking notes.
The user's shared scene uses the same camera. Use frontal detail of the yellow
taxi as the priority. A crowded or occluded frame does not constrain all axes.
"""
from fit import *
from math import pi
from scipy.optimize import least_squares
from traffic_detail import Vehicle
# role, initial east,north,heading, WB,width,height priors, visible side
# and (landmark, u, v-704, pixel tolerance). Priors are sufficient to reject
# a few accidental depth minima but are not measurements of vehicle models.
VIEWS={
 'grey':('saloon',[-9.86,-6.33,-1.53,2.733,1.806,1.423],-1,[
  ('frontwheel',968,105,3),('rearplate',729,80,5),('trunk',721,61,8),
  ('taillight',764,77,6),('aftcorner',812,52,8),('top',845,33,4),
  ('mirror',922,63,5),('B',871,66,8),('hood',988,82,7)]),
 'blue':('saloon',[-12.63,-10.6,-1.66,2.845,1.825,1.437],-1,[
  ('rearplate',1179,94,5),('trunk',1178,72,6),('taillight',1214,91,6),
  ('rearbumper',1146,124,8),('rearwheel',1188,139,13),('aftcorner',1239,57,16)]),
 'silver':('saloon',[-6.44,-12.12,1.521,2.70,1.792,1.438],1,[
  ('frontwheel',1025,81,3),('backwheel',1085,74,3),('hood',970,50,8),
  ('top',1042,25,5),('mirror',1038,44,4),('B',1061,47,6),('taillight',1095,54,6)]),
 'white':('saloon',[-3.09,-8.22,1.61,2.782,1.817,1.451],1,[
  ('headlight',699,59,7),('hood',681,51,7),('frontplate',673,68,6),
  ('top',782,24,7),('B',804,40,8),('screen',727,50,6)]),
 'yellow':('cab',[-3.86,-12.82,1.633,2.596,1.706,1.398],1,[
  ('beacon',864,19,3),('top',867,26,5),('taillight',933,55,5),
  ('B',886,40,9),('rearbumper',940,61,9)]),
 'left_wagon':('suv',[-4.22,2.453,1.53,2.693,1.812,1.571],1,[
  ('frontwheel',80,117,5),('frontpatch',83,142,5),('top',209,29,5),
  ('mirror',152,55,5),('B',211,58,6),('rearpost',273,44,11),('screen',126,62,7)]),
 'near_wagon':('estate',[-16.28,.18,-1.563,2.815,1.93,1.521],-1,[
  ('rearpost',653,158,10),('trunk',527,203,15),('top',809,93,9),
  ('roofrear',619,114,11),('mirror',1059,217,10),('Btop',865,130,9),
  ('Ctop',739,137,7),('screen',1110,219,15)]),
 'near_nose':('saloon',[-15.41,5.897,-1.553,2.73,1.855,1.411],-1,[
  ('headlight',71,219,7),('hood',107,193,7),('frontplate',108,222,9)])}

def points(spec,side):
    wagon=spec.kind in ('estate','suv')
    z=.321 if wagon else .279
    h=.119 if spec.kind=='suv' else (.053 if wagon else 0)
    roof=1.613 if wagon else (1.383 if spec.kind=='cab' else 1.436)
    return {
      'frontwheel':(1.294,side*.812,z),'rearwheel':(-1.294,-side*.81,z),
      'backwheel':(-1.294,side*.812,z),'frontpatch':(1.294,side*.81,.0),
      'rearplate':(-2.324,0,.587+h),'frontplate':(2.224,0,.422+h),
      'taillight':(-2.196,side*.648,.801+h),'headlight':(2.147,side*.594,.625+h),
      'trunk':(-2.231,side*.177,.98+h),'rearbumper':(-2.285,-side*.54,.295+h),
      'top':(-.382,0,roof+.013),'hood':(2.074,side*.17,.782+h),
      'mirror':(.664,side*.958,.928+h),'B':(-.15,side*.809,.904+h),
      'Btop':(-.124,side*.682,roof-.076),'Ctop':(-1.097,side*.689,roof-.095),
      'aftcorner':(-1.023,side*.685,roof-.122),'screen':(.908,side*.714,.879+h),
      'beacon':(-.328,0.,roof+.154),'rearpost':(-1.961,side*.751,roof-.266),
      'roofrear':(-1.914,side*.54,roof-.048)}

def residuals(p,key,weighted=False):
    kind,start,side,marks=VIEWS[key]
    x,y,a,b,w,h=p
    spec=Vehicle(key,kind,'', (x,y),a,b,w,h)
    sx,sy,sz,z0=spec.dimensions()
    coords=points(spec,side)
    q=np.array([coords[name] for name,*_ in marks])*[sx,sy,sx]
    q[:,2]+=np.maximum(q[:,2]/sx-z0,0.)*(sz-sx)
    xyz=np.stack([np.array(spec.pt(*v)) for v in q])
    uv=project(xyz)*1240/W-[0,704]
    refs=np.array([m[1:3] for m in marks])
    if not weighted:return uv-refs
    tol=np.array([m[3] for m in marks])
    priors=(np.subtract(p,start)/[1.6,2.2,.16,.12,.065,.105])
    return np.r_[((uv-refs)/tol[:,None]).ravel(),priors]

def fit(key):
    start=np.array(VIEWS[key][1])
    d=np.array([3.8,4.6,.68,.321,.169,.204])
    return least_squares(lambda x:residuals(x,key,True),start,bounds=(start-d,start+d),loss='soft_l1').x

if __name__=='__main__':
    for k in VIEWS:
        p=fit(k)
        r=residuals(p,k)
        print(k,p.round(3),'rms',round(np.sqrt((r**2).sum()/len(r)),2),r.round().astype(int).tolist())

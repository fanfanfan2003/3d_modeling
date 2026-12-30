"""Cross-check the constructed west corner against all four source photographs.
No Blender API is invoked. Render via the project MCP client before testing routes.
"""
import csv
from pathlib import Path
import json, struct, sys
from math import degrees, hypot
import numpy as np
from shapely.geometry import Polygon
from shapely import contains_xy
from calibrate import Rig, ST
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
WORK=ROOT/'work/v3/clock'
for p in ('src','v2/src','v3/src'):sys.path.insert(0,str(ROOT/p))
from clock_detail import REPLACE, TOWER, BOW, CAMERAS, PATHS, local
from clock_bow import FRONT, PLAN, A, B, C, D, curve as bow
from clock_people import angle, curve, back

def save(name,header,rows):
    with (HERE/name).open('w',encoding='utf-8-sig',newline='') as f:
        writer=csv.writer(f)
        writer.writerow(header.split())
        writer.writerows(rows)

def feature_points():
    p=[]
    def add(source,name,xyz,u,v):
        p.append((source,name,xyz,u,v))
    for title,x,y,z,u,v in [
        ('塔身雨线下角',7.116,-7.116,42.536,1145,430),
        ('塔身雨线右角',7.116,7.116,42.536,1491,455),
        ('挑檐中折角',7.489,-7.489,44.464,1133,378),
        ('挑檐右侧',7.489,7.489,44.464,1500,403),
        ('北钟心',0,-6.672,52.42,1041,248),('西钟心',6.672,0,52.42,1262,206),
        ('北山花',0,-6.694,59.99,1012,73),('西山花',6.694,0,59.99,1263,17),
        ('西小窗左',7.061,-3.97,41.54,1215,465),('西小窗右',7.061,-1.10,41.54,1287,471)]:
        add('E17',title,local(TOWER,x,y,z),u+1960,v+680)
    for title,x,y,z,u,v in [
        ('华联主山花',0,-.415,39.674,595,547),('山花扇窗底',0,.137,35.31,590,655),
        ('左端压顶',-19.044,3.14,36.49,64,604),('左角徽圆心',-16.486,2.92,30.105,165,776),
        ('右角徽圆心',11.369,1.777,30.105,867,826),('三拱中檐下缘',0,-.31,26.935,615,867),
        ('腰线中点',0,-.62,10.743,647,1337),
        ('華',.056,-.324,24.228,621,961),('聯',.056,-.324,20.748,631,1058),
        ('商',.056,-.324,17.412,634,1154),('厦',.056,-.324,13.718,642,1257),
        ('表画左上角',-3.978,.003,6.992,540,1448),('表画右下角',2.656,-.134,4.157,715,1537),
        ('主门中点',-.65,-.021,.348,667,1643)]:
        add('E17',title,local(BOW,x,y,z),u+1960,v+680)
    for x,u,v in [(-5.872,454,757),(0,618,761),(5.872,755,780)]:
        y=(bow(x+2.936)+bow(x-2.936))/2-.316
        add('E17','拱心白键 '+str(x),local(BOW,x,y,31.298),u+1960,v+680)
    for i,(x,y,z,u,v) in enumerate([(0,-6.694,59.99,1557,716),(6.694,0,59.99,1705,734),
                                    (0,0,65.091,1610,658)]):
        add('X3',['北山花','西山花','天线上端'][i],local(TOWER,x,y,z),u,v)
    for title,z,u,v,s,t in [('玻璃梯顶折角',36.34,2044,282,221,542),
                             ('玻璃梯顶左',36.34,1981,292,189,553),
                             ('玻璃梯顶右',36.34,2120,302,323,560)]:
        a,b0=7.916,17.945
        theta=(a+b0)/2
        w=hypot(*np.subtract(curve(a),curve(b0)))*.936
        x,y={'玻璃梯顶折角':(-w*.306,-1.079),'玻璃梯顶左':(-w*.5/.936,0),
             '玻璃梯顶右':(w*.306,-1.079)}[title]
        pt=local((*curve(theta),angle(theta)),x,y,z)
        add('X1',title,pt,u,v)
        add('X2',title,pt,s,t)
    for src,title,z,u,v in [('X1','圆徽',43.076,2321,205),('X1','人',36.48,2320,433),
                            ('X1','民',31.26,2325,575),('X2','商',24.921,636,918),
                            ('X2','場',19.682,638,1071)]:
        add(src,title,local((*curve(36.1,.055),angle(36.1)),0,-.334,z),u,v)
    for i,(u,v) in enumerate([(311,1414),(487,1423),(652,1433),(791,1440)]):
        t=19.369+i*9.095
        add('X2','服饰大卖'[i],local((*curve(t,2.136),angle(t)),0,-.319,8.79),u,v)
    for src,title,t,z,u,v in [('X2','金带左顶',0,14.341,34,1227),
                              ('X2','金带左底',0,3.825,23,1599),
                              ('X3','金带东端顶',69.68,14.341,3858,1227),
                              ('X3','金带东端底',69.68,3.825,3867,1556)]:
        add(src,title,(*curve(t,1.929),z),u,v)
    return p

def project():
    cameras={'E17':Rig(CAMERAS['clock_west'],4032),'X1':Rig(ST['exit1']),
             'X2':Rig(ST['station']),'X3':Rig(ST['exit3'])}
    rows=[]
    for ref,what,p,u,v in feature_points():
        uv=cameras[ref].xy(*p)
        err=hypot(uv[0]-u,uv[1]-v)
        rows.append((ref,what,*np.round(p,3),u,v,*np.round(uv,2),round(err,2)))
    save('anchors.csv','编号 部位 X_m Y_m Z_m 目标u 目标v 投影u 投影v 残差px',rows)
    for key in cameras:
        d=np.array([l[-1] for l in rows if l[0]==key])
        print(key,len(d),'median, rms, max',np.round([np.median(d),np.sqrt(np.mean(d*d)),max(d)],2))

def evaluate(k,p,t,catmull):
    if not catmull:return (1-t)*p[k]+t*p[k+1]
    a,b,c,d=p[max(0,k-1)],p[k],p[k+1],p[min(k+2,len(p)-1)]
    return b+.5*t*(c-a+t*(2*a-5*b+4*c-d+t*(3*b-3*c+d-a)))

def cast(path,faces,owners,names,method):
    eye=np.array([p for p,_,_ in path])
    goal=np.array([p for _,p,_ in path])
    low=eye.min(axis=0)[:2]-2
    high=eye.max(axis=0)[:2]+2
    mi,ma=faces.min(axis=1),faces.max(axis=1)
    mask=((mi[:,:2]<high)&(ma[:,:2]>low)).all(axis=1)&(mi[:,2]<6)
    tri=faces[mask]; who=owners[mask]
    mi,ma=mi[mask],ma[mask]
    ab,ac=tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]
    det=ab[:,0]*ac[:,1]-ab[:,1]*ac[:,0]
    stats=[]
    for i in range((len(eye)-1)*36+1):
        k=min(i//36,len(eye)-2)
        t=i/36-k
        cam=evaluate(k,eye,t,method)
        direction=evaluate(k,goal,t,method)-cam
        # Conservative XY distance to each torso-height triangle projection. A strict
        # cylinder-vs-triangle test would clip the triangles at the upper/lower ends.
        use=(ma[:,2]>cam[2]-1.22)&(mi[:,2]<cam[2]+.23)
        s=np.flatnonzero(use&((mi[:,:2]<cam[:2]+2.5)&(ma[:,:2]>cam[:2]-2.5)).all(axis=1))
        nearest,what=2.5,'>2.5m'
        if len(s):
            a=tri[s,:,:2];b=np.roll(a,-1,axis=1)
            e=b-a;w=cam[:2]-a
            h=np.clip((w*e).sum(axis=2)/np.maximum((e*e).sum(axis=2),1e-10),0,1)
            d2=((w-h[:,:,None]*e)**2).sum(axis=2).min(axis=1)
            sign=e[:,:,0]*w[:,:,1]-e[:,:,1]*w[:,:,0]
            inside=(sign>0).all(axis=1)|(sign<0).all(axis=1)
            d2[inside]=0
            j=d2.argmin()
            nearest=float(np.sqrt(d2[j]))
            what=names[who[s[j]]]
        # Vertical ray through the camera centre, to the nearest horizontal surfaces.
        s=np.flatnonzero((abs(det)>1.e-11)&((mi[:,:2]<=cam[:2])&(ma[:,:2]>=cam[:2])).all(axis=1))
        dx,dy=(cam[:2]-tri[s,0,:2]).T
        u=(dx*ac[s,1]-dy*ac[s,0])/det[s]
        v=(ab[s,0]*dy-ab[s,1]*dx)/det[s]
        good=(u>=-1.e-7)&(v>=-1.e-7)&(u+v<=1.0000001)
        z0=(tri[s,0,2]+u*ab[s,2]+v*ac[s,2])[good]
        elev=cam[2]-max(z0[z0<cam[2]],default=-99)
        head=min(z0[z0>cam[2]],default=99)-cam[2]
        stats.append((i,nearest,what,elev,head,np.arctan2(*direction[:2])))
    nearest=min(stats,key=lambda r:r[1])
    yaw=np.unwrap([r[-1] for r in stats])
    return [len(stats),round(np.linalg.norm(np.diff(eye,axis=0),axis=1).sum(),3),
            round(1000*nearest[1]-250),nearest[0],nearest[2],
            round(min(p[3] for p in stats),3),round(max(p[3] for p in stats),3),
            round(min(p[4] for p in stats),3),round(degrees(max(abs(np.diff(yaw)))),3)]

def routes():
    rows=[]
    for year in ('2017','2025'):
        data=np.load(WORK/(year+'.npz'))
        meta=json.loads(str(data['meta']))
        faces,owners,names=[],[],[]
        for i,part in enumerate(meta['groups']):
            v,f=data[f'v{i}'],data[f'f{i}']
            faces.append(v[f])
            owners.append(np.full(len(f),i))
            names.append(part['name'])
        faces,owners=np.concatenate(faces),np.concatenate(owners)
        for key,path in PATHS.items():
            for method in (False,True):
                r=cast(path,faces,owners,names,method)
                row=[year,key,'Catmull-Rom' if method else 'linear',*r]
                print(*row)
                rows.append(row)
    save('paths.csv','期别 路线 方法 样本 折线长m 躯干余量mm 最近样本 最近构件 眼高下限m 眼高上限m 头顶余量m 最大相邻转角度',rows)

if __name__=='__main__':
    project()
    if all((WORK/(y+'.npz')).is_file() for y in ('2017','2025')):
        routes()

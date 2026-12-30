"""Plan-level clearance tests against the retained context and the active street.
Run from the project root. V2 contains the original GLB in Y-up coordinates.
"""
from pathlib import Path
import sys,json,struct,csv
import numpy as np
from shapely.geometry import Polygon,box
from shapely import contains_xy
from shapely.affinity import rotate,translate
from shapely.ops import unary_union
ROOT=Path(__file__).resolve().parents[3]
for p in ('src','v2/src','v3/src'):sys.path.insert(0,str(ROOT/p))
from clock_detail import REPLACE, TOWER, BOW, local
from clock_bow import PLAN
from clock_people import curve,back
from station_detail import EXITS
from survey import roads

def bodies():
    tower=Polygon([local(TOWER,7.116*s,7.116*t,0)[:2]
                   for s,t in ((-1,-1),(1,-1),(1,1),(-1,1))])
    building=Polygon([local(BOW,*pt,0)[:2] for pt in PLAN])
    people=Polygon([back(-61.92+20.52*i/12) for i in range(13)]+[curve(i*2) for i in range(1,46)]
                   +[(-16.4,91.21),(-62.1,92.778)])
    wing=Polygon([(-92.62,49.7),(-62.87,44.467),(-63.242,90.392),(-89.72,90.451)])
    return {'华联':tower.union(building),'人民商场':people,'商场西邻':wing}

def glb(year):
    with (ROOT/f'v2/model/jiangyin-{year}.glb').open('rb') as f:
        n=struct.unpack('<I',f.read(20)[12:16])[0]
        blob=json.loads(f.read(n))
        seen=set()
        for node in blob['nodes']:
            name=node['name']
            if name in REPLACE or not name.startswith(('03 · ','20 · ')):continue
            for prim in blob['meshes'][node['mesh']]['primitives']:
                i=prim['attributes']['POSITION']
                if i in seen:continue
                seen.add(i)
                accessor=blob['accessors'][i]
                bv=blob['bufferViews'][accessor['bufferView']]
                f.seek(28+n+accessor.get('byteOffset',0)+bv['byteOffset'])
                v=np.frombuffer(f.read(12*accessor['count']),dtype='<f4').reshape(-1,3)
                yield name,v[:,[0,2,1]]*[1,-1,1]

def run():
    data=[]
    buildings=bodies()
    for n,p in buildings.items():
        assert p.is_valid
        for props,line in roads:
            if p.distance(line)>19:continue
            road=str(props['osm_id'])
            # Same road widths as district.width in V2, including 35 m for the pedestrian mall.
            width={'744523157':35}.get(road,
                       {'tertiary':10,'primary':10,'secondary':8.5,'residential':6.5,'service':4}.get(props['highway'],6))
            data.append([n,props.get('name',''),road,'中线减半宽',round(p.distance(line)-width/2,3)])
        for number,x,y,angle,_ in EXITS:
            entrance=translate(rotate(box(-4.05,-10.48,4.05,10.48),angle,origin=(0,0),use_radians=True),x,y)
            data.append([n,'S1 '+str(number)+' 号口','2025','站体矩形净距',round(p.distance(entrance),3)])
    for year in ('2017','2025'):
        counts={k:0 for k in buildings}
        for name,v in glb(year):
            for k,p in buildings.items():
                count=contains_xy(p,v[:,0],v[:,1]).sum()
                if count:print(year,k,name,count)
                counts[k]+=count
        for k,n in counts.items():
            data.append([k,'V2 保留商业与周边建筑',year,'进占主体的顶点数',n])
    with Path(__file__).with_name('parcels.csv').open('w',encoding='utf-8-sig',newline='') as fp:
        w=csv.writer(fp)
        w.writerow(['主体','参照','编号或期别','方法','距离m或顶点个数'])
        w.writerows(data)
    for row in data:print(*row)
if __name__=='__main__':run()

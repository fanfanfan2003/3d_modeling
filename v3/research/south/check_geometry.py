"""Check generated frontage geometry in the cache before the MCP import."""
import json
from pathlib import Path
import numpy as np
from south_detail import ROWS,frame,REPLACE
from shapely.geometry import Polygon
from shapely.affinity import translate,rotate
from district import walk,asphalt,ped,station


def region(i):
    _,d,_,bays = ROWS[i]
    x,y,a=frame(i)
    w=sum(bays)
    rect = Polygon([(-w/2,0),(w/2,0),(w/2,d),(-w/2,d)])
    wall=translate(rotate(rect,a,origin=(0,0),use_radians=True),x,y)
    return dict(block=REPLACE[i],position=[x,y,a],bays_m=list(bays),length_m=w,depth_m=d,
                pedestrian_edge_m=round(wall.distance(ped),6),carriageway_m=round(wall.distance(asphalt),6))


def validate(year):
    file=Path('work/v3/south')/(year+'.npz')
    with np.load(file,allow_pickle=False) as a:
        meta=json.loads(str(a['meta']))
        assert meta['year']==year and meta['replace']==list(REPLACE)
        assert sum('分格玻璃' in g['name'] for g in meta['groups'])==12
        assert sum('品类示意' in g['name'] for g in meta['groups'])==int(year=='2025')
        total=0
        repeats={}
        for i,g in enumerate(meta['groups']):
            vertices=np.ascontiguousarray(a[f'v{i}'])
            faces=a[f'f{i}']
            pos=vertices[faces].astype(np.float64)
            area=.5*np.linalg.norm(np.cross(pos[:,1]-pos[:,0],pos[:,2]-pos[:,0]),axis=1)
            assert np.isfinite(pos).all() and area.min()>=1.e-12,(g['name'],area.min())
            total+=len(faces)
            ids=np.unique(vertices.view('V12').ravel(),return_inverse=True)[1]
            canonical=np.ascontiguousarray(np.sort(ids[faces],axis=1).astype('int32'))
            count=len(faces)-np.unique(canonical.view('V12')).size
            if count: repeats[g['name']]=int(count)
        return dict(year=year,triangles=total,lights=len(meta['lights']),groups=len(meta['groups']),
                    duplicate_triangles_in_groups=repeats,controls=[region(i) for i in range(3)])


if __name__=='__main__':
    result=[validate(y) for y in ('2017','2025')]
    print(json.dumps(result,ensure_ascii=False))
    Path('work/south-check.json').write_text(json.dumps(result,ensure_ascii=False,indent=1)+'\n',
                                             encoding='utf-8',newline='\n')

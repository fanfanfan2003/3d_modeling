"""Validate SHA-256, native grid alignment and local SCL flags in each polygon."""
import csv,hashlib,json
from pathlib import Path
import numpy as np
import rasterio
from rasterio.features import geometry_mask
from shapely.ops import transform,unary_union
from shapely.geometry import shape, mapping,box
from pyproj import Transformer
root=Path(__file__).resolve().parent
p=Transformer.from_crs(4326,32651,always_xy=True)
def layer(n):
    return [transform(p.transform,shape(x['geometry'])) for x in json.loads((root.parent/'fieldwork'/(n+'.geojson')).read_text())['features']]
areas=[transform(p.transform,box(120.26,31.904,120.276,31.915))]+layer('districts')+[unary_union(layer('walk')).buffer(20)]
records=[]
manifest=json.loads((root/'manifest.json').read_text())
for row in manifest:
    f=root/row['file']
    assert hashlib.sha256(f.read_bytes()).hexdigest()==row['sha256']
    with rasterio.open(f) as r:
        assert r.crs.to_epsg()==32651 and list(r.bounds)==row['bounds_epsg32651']
        assert r.res==(row['gsd_m'],)*2 and r.tags()['SOURCE']==row['source']
        assert r.shape==tuple(row['window_col_row_width_height'][2:][::-1])
        if row['asset']!='scl': continue
        a=r.read(1)
        for n,x in zip(['江阴老城采样框','中山公园面','澄江福地面','步行街中心线两侧各20m含圆端'],areas):
            arr=a[geometry_mask([mapping(x)],a.shape,r.transform,invert=True)]
            values=[int((arr==j).sum()) for j in range(12)]
            flagged=sum(values[j] for j in (3,8,9,10))
            records.append([f.name,n,len(arr),flagged,round(100*flagged/len(arr),3)]+values)
with (root/'quality.csv').open('w',newline='',encoding='utf-8-sig') as fp:
    wr=csv.writer(fp,lineterminator='\n')
    wr.writerow(['file','zone','total','cloud_or_shadow','flagged_pct']+['class_'+str(j) for j in range(12)])
    wr.writerows(records)
print(len(manifest),'files verified;',len(records),'SCL checks')

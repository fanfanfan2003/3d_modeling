"""Extract Earth Search asset windows, keeping the native 51STR grid & values intact."""
from pathlib import Path
from math import floor,ceil
import json,sys,hashlib,os
from concurrent.futures import ThreadPoolExecutor
from collections import Counter
import rasterio as rio
from rasterio.warp import transform_bounds
from rasterio.windows import from_bounds,Window
from pyproj import Transformer
import numpy as np
root=Path(__file__).resolve().parent
bbox=[120.260,31.904,120.276,31.915]
epsg=32651
utm=transform_bounds('EPSG:4326','EPSG:32651',*bbox)
inv=Transformer.from_crs(epsg,4326,always_xy=True)
def crop(pair):
    r,key=pair
    asset=r['assets'][key]
    href=asset['href']
    assert href.startswith('https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/51/S/TR/')
    name=href.rsplit('/',1)[1]
    assert name in ['TCI.tif','SCL.tif','B02.tif','B03.tif','B04.tif','B08.tif']
    fn=root/(r['id'].split('_')[2]+'_'+name)
    meta=r['properties']
    credit='Contains modified Copernicus Sentinel data 2026'
    with rio.Env(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR',CPL_VSIL_CURL_USE_HEAD='NO',GDAL_HTTP_MAX_RETRY='2',GDAL_HTTP_RETRY_DELAY='2',GDAL_HTTP_TIMEOUT='45'):
        with rio.open(href) as src:
            assert src.crs.to_epsg()==epsg and src.res==(asset['gsd'],)*2
            a=from_bounds(*utm,transform=src.transform)
            c,l=floor(a.col_off),floor(a.row_off)
            w=Window(c,l,ceil(a.col_off+a.width)-c,ceil(a.row_off+a.height)-l)
            tr=src.window_transform(w)
            raw=src.read(window=w)
            assert raw.shape[-2:]==(w.height,w.width)
            desc=src.descriptions
            if not any(desc):desc=('R','G','B') if key=='visual' else (asset['title'],)
            tags=dict(SOURCE=href,ACQUIRED=meta['datetime'],NOTICE=credit,STAC_ID=r['id'],SOURCE_COL=c,SOURCE_ROW=l,CONTENT=asset['title'],METHOD='Integer pixel window, no warp or resampling')
            if key not in ('visual','scl'):tags['UNITS']='Native stored DN, no extra calibration applied'
    kw=dict(driver='GTiff',width=w.width,height=w.height,count=raw.shape[0],dtype=raw.dtype,crs='EPSG:32651',transform=tr,compress='deflate')
    if key=='visual':kw['photometric']='RGB'
    else:kw['nodata']=0
    with rio.open(fn,'w',**kw) as dst:
        dst.descriptions=desc
        dst.update_tags(**tags)
        dst.write(raw)
    with rio.open(fn) as check:
        assert check.transform==tr and np.array_equal(check.read(),raw)
        bounds=list(check.bounds)
    entry=dict(file=fn.name,asset=key,source=href,stac='https://earth-search.aws.element84.com/v1/collections/sentinel-2-l2a/items/'+r['id'],acquisition=meta['datetime'],tile_cloud_pct=meta['eo:cloud_cover'],view_azimuth=meta.get('view:azimuth','未知'),incidence_angle=meta.get('view:incidence_angle','未知'),sun_azimuth=meta.get('view:sun_azimuth','未知'),sun_elevation=meta.get('view:sun_elevation','未知'),window_col_row_width_height=[c,l,w.width,w.height],bounds_epsg32651=bounds,corner_wgs84={a:inv.transform(*tr.__mul__(p)) for a,p in zip(['NW','NE','SE','SW'],[(0,0),(w.width,0),(w.width,w.height),(0,w.height)])},gsd_m=asset['gsd'],dtype=str(raw.dtype),sha256=hashlib.sha256(fn.read_bytes()).hexdigest(),credit=credit)
    if key=='scl':entry['class_count']={str(k):v for k,v in sorted(Counter(raw.ravel().tolist()).items())}
    print(fn.name,entry.get('class_count',''),raw.shape,flush=True)
    return entry
if __name__=='__main__':
    if len(sys.argv)>1:
        catalog={r['id']:r for f in ('stac.json','summer.json') for r in json.load(open(f))['features']}
        req=[(catalog[aid],k) for arg in sys.argv[1:] for aid,keys in [arg.split(':')] for k in keys.split(',')]
    else:
        from urllib.request import urlopen
        old=json.loads((root/'manifest.json').read_text())
        catalog={u:json.load(urlopen(u,timeout=45)) for u in sorted(set(o['stac'] for o in old))}
        req=[(catalog[o['stac']],o['asset']) for o in old]
    with ThreadPoolExecutor(max_workers=3) as pool:
        data=list(pool.map(crop,req))
    dest=root/'manifest.json'
    if len(sys.argv)>1 and dest.exists():data.extend(json.loads(dest.read_text()))
    data={e['file']:e for e in data[::-1]}
    dest.write_text(json.dumps([data[k] for k in sorted(data)],ensure_ascii=False,indent=2)+'\n')

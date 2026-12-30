"""Validate physical files, not links, and count the records behind the scene."""
import csv,json,hashlib
import xml.etree.ElementTree as et
from pathlib import Path
from collections import Counter
from PIL import Image
from shapely.geometry import shape
from survey import M,frame,footprints,roads,park,fudi,geo

def audit():
    counts=Counter(); issues=[];rows=[]; seen={}
    for path in sorted(Path('references').rglob('*')):
        if not path.is_file():continue
        k=path.suffix.lower()
        counts[k]+=1
        digest=hashlib.sha256(path.read_bytes()).hexdigest()
        info=''
        try:
            if k in ('.jpg','.jpeg','.png','.tif'):
                with Image.open(path) as im:
                    im.load()
                    info=f'{im.width}×{im.height} '+str(im.getexif().get(306,''))
            elif k in ('.geojson','.json'):
                f=json.loads(path.read_text(encoding='utf-8-sig'))
                if k=='.geojson':
                    features=f['features']
                    empty=invalid=0
                    for a in features:
                        s=shape(a['geometry'])
                        empty+=int(s.is_empty);invalid+=int(not s.is_valid)
                    info=f'{len(features)} features, {empty} empty, {invalid} invalid'
                    if empty or invalid:issues.append([str(path),info])
            elif k=='.csv':
                data=list(csv.reader(path.open(encoding='utf-8-sig')))
                info=str(len(data)-1)+' rows'
                if any(len(row)!=len(data[0]) for row in data):issues.append([str(path),'inconsistent column count'])
            elif k=='.osm':et.parse(path)
            else:path.read_text(encoding='utf-8-sig')
        except Exception as e:issues.append([str(path),str(e)])
        rows.append([str(path),path.stat().st_size,digest,info,seen.get(digest,'')])
        seen[digest]=str(path)
    with open('v2/research/files.csv','w',encoding='utf-8-sig') as f:
        w=csv.writer(f);w.writerow(['file','bytes','sha256','decoded','same_content_as']);w.writerows(rows)
    expected=json.loads((M/'observations/manifest.json').read_text())
    checked=0
    for item in expected:
        name=M/'observations'/item['file']
        if not name.exists() or hashlib.sha256(name.read_bytes()).hexdigest()!=item['sha256']:
            issues.append([str(name),'manifest SHA-256 mismatch'])
        else:checked+=1
    notes=list(csv.DictReader((M.parent/'street/supplemental/index.csv').open(encoding='utf-8-sig')))
    timed=sum(1 for e in notes if ':' in e['视频时间码'])
    summary=dict(verified_satellite_files=checked,street_supplemental=len(notes),timed_notes=timed,files=len(rows),types=counts,issues=issues,unique_bytesets=len(seen),buildings_in_frame=len(footprints),roads=len(roads),park_area=park.area,fudi_area=fudi.area)
    print(summary)
    Path('v2/research/check.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2))
if __name__=='__main__':audit()

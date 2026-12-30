"""Read the archived WGS84 data. Recreate road & control layers and the enlarged map."""
import csv,json,sys,os
from math import hypot
from pathlib import Path
import xml.etree.ElementTree as ET
from shapely.geometry import shape, mapping, Point, LineString, box, Polygon
from shapely.ops import transform
from pyproj import Geod, Transformer
from PIL import Image, ImageDraw, ImageFont
from functools import lru_cache

out=Path(__file__).resolve().parent
src=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else out.parent
def features(k):
    return json.loads((src/(k+'.geojson')).read_text())['features']
def write(name,rows):
    with (out/name).open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0].keys(),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)
def geo(name,fs):
    c=dict(type='FeatureCollection',name=name,description='Jiangyin, Jiangsu, CN | WGS84 lon,lat | © OpenStreetMap contributors | ODbL 1.0 https://www.openstreetmap.org/copyright',features=fs)
    (out/(name+'.geojson')).write_text(json.dumps(c,ensure_ascii=False,separators=(',',':'))+'\n')
def feat(g,p):return dict(type='Feature',properties=p,geometry=mapping(g))
L={r['id']:r for r in csv.DictReader((src/'landmarks.csv').open(encoding='utf-8-sig'))}
P={k:(float(v['lon_wgs84']),float(v['lat_wgs84'])) for k,v in L.items()}
g=Geod(ellps='WGS84')
local=f'+proj=aeqd +lon_0={P["P05"][0]} +lat_0={P["P05"][1]} +ellps=WGS84 +units=m +type=crs'
xy=Transformer.from_crs('EPSG:4326',local,always_xy=True).transform
osm=ET.parse(src/'raw/osm_jiangyin_old_city_20261230.osm')
nodes={n.get('id'):n for n in osm.findall('node')}
ways={w.get('id'):[n.get('ref') for n in w.findall('nd')] for w in osm.findall('way')}
road={f['properties']['osm_id']:f for f in features('roads_all')}
keep={f['properties']['osm_id'] for f in features('main_roads')}
frame=box(120.260,31.904,120.276,31.915)
roads=[]
for k,f in road.items():
    seg=shape(f['geometry']).intersection(frame)
    if seg.is_empty or seg.length==0:continue
    props=dict(f['properties'])
    props.pop('length_m',None)
    props.update(in_frame_m=round(g.geometry_length(seg),2),main=k in keep)
    if not props.get('name'): props['name']='未知'
    if k=='841180688':props['note']='OSM 的青果路北段标名待核，不等同东端口以南的青果路'
    roads.append(feat(seg,props))
geo('roads_clip',roads)
print('roads / main',len(roads),sum(r['properties']['main'] for r in roads))
SEQ=ways['744523157'][::-1]
assert SEQ[0]==L['P05']['osm_id'] and SEQ[-1]==L['P06']['osm_id'] and len(SEQ)==5
path=[tuple(float(nodes[k].get(a)) for a in ('lon','lat')) for k in SEQ]
assert path==list(shape(road['744523157']['geometry']).coords)[::-1]
trip=[g.inv(*a,*b) for a,b in zip(path,path[1:])]
d=[0.]
for _,_,length in trip:d.append(d[-1]+length)
assert hypot(*xy(*path[0]))<0.01 and g.inv(*g.fwd(*path[1],trip[1][0],d[-1]/2-d[1])[:2],*P['P03'])[2]<0.01
masks=[f for f in features('parks')+features('landuse') if f['properties']['osm_id'] in ('263045206','1218064301')]
assert shape(masks[0]['geometry']).contains(Point(P['P02']))
for m,k in zip(masks,('P01','P04')):
    u=transform(xy,shape(m['geometry']))
    assert u.centroid.distance(Point(xy(*P[k])))<0.1 and u.contains(Point(xy(*P[k])))
geo('districts',masks)
ids=['P05','JX','S','N','P06']
desc=['西端 · 虹桥路口','进贤街接点','南侧无名步行支路接点','北侧支路接点（路名待核）','东端 · 高巷路与青果路口']
for k,p in zip(ids,path):P[k]=p
rows=[]
for k,name,h in zip(ids+['P03','P04','P01','P02'],desc+['人民中路步行街','澄江福地','中山公园','江苏学政衙署仪门'],d+[d[-1]/2]+[None]*3):
    v=P[k]
    nod=k in ids
    x,y=xy(*v)
    if nod:
        nid=SEQ[ids.index(k)]
        n=nodes[nid]
        url='https://www.openstreetmap.org/node/'+nid
        date=n.get('timestamp')
        basis='步行街中心线与其他道路共用节点'
        ways_here='|'.join(z for z in road if nid in ways[z])
    else:
        url=L[k]['osm_url']
        date=L[k]['osm_timestamp']
        basis=L[k]['point_role']
        ways_here='不适用'
    rows.append(dict(id=k,name=name,lon_wgs84=v[0],lat_wgs84=v[1],crs='WGS84 / EPSG:4326',x_east_m=round(x,2),y_north_m=round(y,2),chainage_m=round(h,2) if h is not None else '不适用',role=basis,source=url,version_utc=date,joined_ways=ways_here,accuracy_m='未知',inference='未知',license='© OpenStreetMap contributors / ODbL 1.0'))
write('anchors.csv',rows)
geo('anchors',[feat(Point(P[r['id']]),r) for r in rows])
ss=[]
for i,(az,_,length) in enumerate(trip):
    q=dict(id='R'+str(i+1),start=ids[i],end=ids[i+1],from_m=round(d[i],2),to_m=round(d[i+1],2),length_m=round(length,2),azimuth_deg=round(az%360,2),left_view_deg=round((az-90)%360,2),right_view_deg=round((az+90)%360,2),source='https://www.openstreetmap.org/way/744523157',license='© OpenStreetMap contributors / ODbL 1.0',note='方位为计算值，左右为向东行进时的建议取景方向，实际机位与镜头方位未知')
    ss.append(q)
write('walk.csv',ss)
geo('walk',[feat(LineString(path[i:i+2]),r) for i,r in enumerate(ss)])
print('lengths',d)
# Render a closer plate, WGS84. X/Y scales match the local ellipsoidal distance at mid-latitude.
west,south,east,north=120.2646,31.90565,120.2726,31.91190
W=1950
sx=W/(east-west)
m=g.inv(west,(north+south)/2,east,(north+south)/2)[2]
H=round(g.inv(west,south,west,north)[2]*W/m)
sy=H/(north-south)
def pix(p):return round((p[0]-west)*sx),round((north-p[1])*sy)
def line(points,colour,width):draw.line([pix(p) for p in points],fill=colour,width=width,joint='curve')
def polygon(f,colour,stroke,width=2):
    shp=shape(f['geometry'])
    if not shp.intersects(view):return
    draw.polygon([pix(p) for p in shp.exterior.coords],fill=colour,outline=stroke,width=width)
view=box(west,south,east,north)
blue='#133b54';amber='#8e4715';green='#07594a';clay='#b63c23';gray='#3e5a68';paper='#fbfaf6'
base=Image.new('RGB',(W,H),'#f4f2eb')
draw=ImageDraw.Draw(base)
for f,c in zip(masks,['#b9dfca','#ffdba8']):polygon(f,c,c)
for f in features('buildings_overture'):polygon(f,'#d4d8d6','#b2beba')
for f,c in zip(masks,[green,amber]):polygon(f,None,c,4)
for f in features('water'):
    shp=shape(f['geometry'])
    if shp.geom_type=='Polygon':polygon(f,'#94d6e8','#5a97b1')
    elif shp.geom_type=='LineString':line(shp.coords,'#70bdd6',7)
for j in (0,1):
    for f in roads:
        p=f['properties']
        w=24 if p['main'] else 13
        s=shape(f['geometry'])
        for l in s.geoms if s.geom_type=='MultiLineString' else [s]:
            line(l.coords,['#95a3ab','#ffffff'][j],w+(5 if j==0 else 0))
line(path,'#ffffff',34)
line(path,clay,22)
@lru_cache(None)
def font(sz,bold=False):
    return ImageFont.truetype(os.environ.get('CJK_TTC','/System/Library/Fonts/Hiragino Sans GB.ttc'),sz,index=int(bold))
def t(x,y,s,size=32,col=blue,anchor='lm',bold=False,halo=0):
    draw.text((x,y),s,fill=col,font=font(size,bold),anchor=anchor,stroke_width=halo,stroke_fill=paper)
def place(a,b,s,**kw):t(*pix((a,b)),s,anchor='mm',halo=5,**kw)
for a,b,s in [(120.26528,31.90852,'人民中路'),(120.26633,31.91005,'虹桥北路'),(120.26640,31.90710,'虹桥南路'),(120.26728,31.91116,'寿山路'),(120.26955,31.91019,'寿山路'),(120.27147,31.90860,'高巷路'),(120.27199,31.90655,'人民中路'),(120.27036,31.90622,'青果路'),(120.26761,31.90712,'进贤街'),(120.26831,31.90660,'中街'),(120.26737,31.90603,'布政坊巷'),(120.26812,31.90590,'小塔巷'),(120.2693,31.90618,'北锁巷'),(120.26572,31.90653,'中街')]:
    place(a,b,s,size=30,col=gray,bold=True)
for k,dx,dy,s,colour,sz in [('P01',0,-70,'中山公园',green,55),('P02',30,-55,'学政衙署仪门',green,30),('P04',0,-65,'澄江福地',amber,52),('P03',0,83,'人民中路步行街',clay,45),('P05',-95,80,'西端',blue,36),('P06',125,-14,'东端',blue,36),('JX',35,62,'JX',blue,27),('S',-18,62,'S',blue,28),('N',16,-62,'N',blue,28)]:
    a,b=pix(P[k])
    r=22 if k in ['P01','P03','P04'] else 14 if k in ['P05','P06','P02'] else 10
    draw.ellipse((a-r-5,b-r-5,a+r+5,b+r+5),fill='white')
    draw.ellipse((a-r,b-r,a+r,b+r),fill=colour)
    t(a+dx,b+dy,s,sz,colour,'mm',True,5)
# Direction and scale are inside the same georeferenced map frame.
draw.rounded_rectangle((W-144,35,W-35,219),18,fill=paper)
nx=W-90
t(nx,75,'北',33,anchor='mm',bold=True)
draw.polygon([(nx,106),(nx-30,197),(nx,175),(nx+30,197)],fill=blue)
draw.polygon([(nx,116),(nx,171),(nx+22,189)],fill='white')
v=round(W*50/m)
draw.rounded_rectangle((35,H-154,120+v*2,H-28),16,fill=paper)
for j in range(2):
    x=75+j*v
    draw.rectangle((x,H-80,x+v,H-63),fill=blue if j==0 else paper,outline=blue,width=3)
for j,s in enumerate(['0','50','100 m']):t(75+j*v,H-114,s,25,anchor='mm',bold=True)
import rasterio,numpy as np
from rasterio.transform import from_bounds
with rasterio.open(out/'detail_wgs84.tif','w',driver='GTiff',width=W,height=H,count=3,dtype='uint8',crs='EPSG:4326',transform=from_bounds(west,south,east,north,W,H),photometric='RGB',compress='deflate') as f:
    f.write(np.asarray(base).transpose(2,0,1))
    f.update_tags(credit='© OpenStreetMap contributors (ODbL), Overture 2026-12-16.0 incl. Shi et al. (CC BY 4.0) doi:10.5281/zenodo.8174931',type='Cartography, not imagery',date='2026-12-30')
img=Image.new('RGB',(2800,H+494),paper)
draw=ImageDraw.Draw(img)
t(90,95,'江阴老城  /  人民中路步行街',75,bold=True)
t(94,195,'江苏省无锡市江阴市     ·     连接街巷与地标详图     /     WGS84，先经度后纬度',36,gray)
t(2704,105,'01    /    街区定位',42,clay,'rm',True)
t(2704,189,'2026.12.30    制图',32,gray,'rm')
img.paste(base,(90,315))
draw.rectangle((90,315,90+W,315+H),outline=blue,width=3)
for a,x,anch in [(west,90,'lm'),(east,90+W,'rm')]:
    for b,y in [(north,274),(south,355+H)]:t(x,y,f'{a:.5f}° E     {b:.5f}° N',26,gray,anch)
x=2116
t(x,337,'三个地标',46,bold=True)
for j,(k,n,c) in enumerate([('P03','步行街  /  中点',clay),('P04','澄江福地  /  面质心',amber),('P01','中山公园  /  面质心',green)]):
    y=462+166*j
    draw.ellipse((x,y-13,x+26,y+13),fill=c)
    t(x+52,y,k+'   '+n,35,c,bold=True)
    t(x+52,y+63,'%.6f,  %.6f'%P[k],32,gray)
draw.line((x,939,2710,939),fill='#96aaa8',width=2)
t(x,1014,'从西口沿街向东',43,bold=True)
t(x,1084,'中心线里程  /  米',30,gray)
for j,(k,n,h) in enumerate(zip(ids,['虹桥路口','进贤街','南侧步行支路','北侧支路','高巷口'],d)):
    y=1190+j*104
    if j<4:draw.line((x+14,y,x+14,y+104),fill=clay,width=6)
    draw.ellipse((x+3,y-11,x+25,y+11),fill=clay)
    t(x+52,y,k,33,clay,bold=True)
    t(x+148,y,n,32,blue)
    t(2704,y,f'{h:.2f}',32,blue,'rm',True)
draw.line((x,1692,2710,1692),fill='#96aaa8',width=2)
for j,n in enumerate(['灰色块为建筑足迹。','线宽不代表路宽。','质心不能用来定位入口。','地块边界与楼栋均待实测。']):t(x,1772+j*79,n,32,gray)
t(90,H+435,'© OpenStreetMap contributors  ·  ODbL 1.0      /      Overture Maps 2026-12-16.0  ·  Shi et al. (2024)  ·  CC BY 4.0  ·  doi:10.5281/zenodo.8174931',27,gray)
img.resize((2240,round(img.height*.8)),Image.Resampling.LANCZOS).save(out/'detail.png')

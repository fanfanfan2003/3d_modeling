"""Read the WGS84 feature packages without executing third-party scripts."""
import json
from pathlib import Path
from shapely.geometry import shape,box
from shapely.affinity import affine_transform
M=Path('references/江阴老城中心/map')
OX,OY=120.266511,31.9082347
KX,KY=94585,110885
frame=box(-105,-248,566,355)
def geo(name):
    for f in json.load(open(M/(name+'.geojson')))['features']:
        geom=affine_transform(shape(f['geometry']),[KX,0,0,KY,-KX*OX,-KY*OY])
        yield f['properties'],geom
roads=[(p,s) for p,s in geo('roads_all') if s.intersects(frame)]
footprints=[(p,s) for p,s in geo('buildings_overture') if s.intersects(frame)]
park,fudi=[s for p,s in geo('fieldwork/districts')]
if __name__=='__main__':
    for p,s in roads:
        print(p['osm_id'],p.get('name','-'),p['highway'],p.get('oneway',''),[(round(x),round(y)) for x,y in s.simplify(2).coords])
    for p,s in footprints:
        x,y=s.centroid.coords[0]
        if -105<x<566 and -228<y<20 and not s.intersects(park) and not s.intersects(fudi):
            print(p['overture_id'][:4],*map(round,(x,y,s.area)),[round(v) for v in s.bounds])
    print(len(footprints),len(roads))

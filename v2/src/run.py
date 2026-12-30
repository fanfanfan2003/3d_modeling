import sys, json
from pathlib import Path
from quality import Scene
import district
from shapely.ops import unary_union
from epoch import YEAR,MODEL,MONTH,OLD
stage=int(sys.argv[1])
assert 0<=stage<=3
g=Scene()
info={'target':MONTH}
import catalog
catalog.record()
district.ground(g,stage)
if '--base' not in sys.argv:
    import boulevard
    parcels=boulevard.build(g,stage)
else:parcels=[]
if '--partial' not in sys.argv:
    import fudi,garden
    info['fudi']=fudi.build(g,stage)
    info['garden']=garden.build(g,stage)
exclude=unary_union(parcels).buffer(1)
used=district.urban(g,stage,exclude)
info['green']=district.summer(g,stage,exclude)
info['context']=len(used)
info['tree_instances']=len(catalog.instances)
prefix=MODEL if stage==3 and len(sys.argv)==2 else f'work/v2/{YEAR}/pass{stage}'
Path(prefix).parent.mkdir(parents=True,exist_ok=True)
info.update(g.check(not prefix.startswith('work')))
if not prefix.startswith('work'):
    Path(f'v2/data/context-{YEAR}.json').write_text(json.dumps(dict(fields=['overture_id','used_area_m2','floors','basis'],items=used),indent=1))
    Path(f'v2/data/stats-{YEAR}.json').write_text(json.dumps(info,ensure_ascii=False,indent=2,default=str))
Path(prefix+"-plants.json").write_text(json.dumps(catalog.instances,ensure_ascii=False))
print({k:v for k,v in info.items() if k!="labels"},flush=True)
g.save(prefix+'.glb')
if stage==3:
    import surfaces
    surfaces.classify(prefix+'.glb')

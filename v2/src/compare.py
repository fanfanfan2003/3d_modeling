"""Compare two exports by actual mesh streams and camera parameters."""
import hashlib,json,struct
from pathlib import Path
data=Path('v2/data')
def read(name):
    return json.loads((data/name).read_text())

def inventory(year,month):
    raw=Path(f'v2/model/jiangyin-{year}.glb').read_bytes()
    length=struct.unpack_from('<I',raw,12)[0]
    doc=json.loads(raw[20:20+length])
    meta=doc['asset']['extras']
    stats=read('stats-'+year+'.json')
    assert meta['targetMonth']==stats['target']==year+'-'+month
    assert meta['originWGS84']==[120.266511,31.9082347]
    result={}
    for mesh in doc['meshes']:
        buffers=set()
        count=0
        obj=hashlib.sha256()
        for primitive in mesh['primitives']:
            idx=primitive['indices']
            seg=doc['accessors'][idx]['count']
            count+=seg
            obj.update((doc['materials'][primitive['material']]['name']+' '+str(seg)).encode())
            for number in [idx,*primitive['attributes'].values()]:
                buffers.add(doc['accessors'][number]['bufferView'])
        for i in sorted(buffers):
            view=doc['bufferViews'][i]
            start=28+length+view['byteOffset']
            obj.update(raw[start:start+view['byteLength']])
        assert mesh['name'] not in result
        result[mesh['name']]=(count//3,obj.hexdigest())
    assert sum(row[0] for row in result.values())==stats['triangles']
    assert sum('S1 中山公园站' in n for n in result)==(3 if year=='2025' else 0)
    return result

cam=read('cameras-2017.json')
assert len(cam)==20 and cam==read('cameras-2025.json')
assert read('context-2017.json')==read('context-2025.json')
a,b=inventory('2017','12'),inventory('2025','09')
change,common=[],[]
for name in sorted(set(a)|set(b)):
    before=a.get(name,(0,None))
    after=b.get(name,(0,None))
    target=common if before[1]==after[1] else change
    target.append([name,before[0],after[0]])
print('cameras',len(cam),'identical groups',len(common),'different groups',len(change))
report=dict(cameras=len(cam),fields=['group','triangles_2017','triangles_2025'],changed=change,identical=common)
(data/'differences.json').write_text(json.dumps(report,indent=1,ensure_ascii=False))

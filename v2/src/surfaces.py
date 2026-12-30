"""Split triangle sets by surface finish without duplicating position or colour streams."""
import json,struct
from pathlib import Path
import numpy as np
from epoch import MONTH

glass='385466 97b4bb 435e68 48646a 677885 28536e 71828a 4a5961 566271 829196 4e606a 466570 394d58 5a7580 506570 48626a 45606b 3a5058 45555a 252e30 303738 343c3c 2b3032 253341'
finishes=[
    ('反射窗面',glass,.19,.43,1),
    ('拉丝金属','aeb2b4 91a1a1 cda35b',.31,.62,1),
    ('S1 · 夹层玻璃','c1e5ea',.09,.23,.24),
    ('公园水面','4b837d 447772',.146,.33,1),
    ('棚灯','fff5c7',.25,.07,1),
]
def classify(path):
    raw=Path(path).read_bytes()
    l=struct.unpack_from('<I',raw,12)[0]
    doc=json.loads(raw[20:20+l])
    chunk=bytearray(raw[28+l:])
    doc['asset']['copyright']='© OpenStreetMap contributors (ODbL), Overture Maps Foundation and building data providers (see v2/README.md). Contains modified Copernicus Sentinel data 2026'
    doc['asset']['extras']={'targetMonth':MONTH,'originWGS84':[120.266511,31.9082347],'metresPerDegree':[94585,110885],'north':'-Z','up':'Y','note':'Approximate heights, inferred geometry. Read v2/research before use.'}
    access=doc['accessors'];views=doc['bufferViews']
    assert len(doc['materials'])==1,'Classify the raw export once only'
    keys=[];values=[]
    for k,(label,shades,r,m,alpha) in enumerate(finishes,1):
        data=dict(name=label,doubleSided=True,pbrMetallicRoughness=dict(roughnessFactor=r,metallicFactor=m,baseColorFactor=[1,1,1,alpha]))
        if alpha!=1:data.update(alphaMode='BLEND')
        if label=='棚灯':data.update(emissiveFactor=[1,.94,.73])
        doc['materials'].append(data)
        for code in shades.split():
            keys.append(int(code,16));values.append(k)
    lut=dict(zip(keys,values))
    def arr(i,dtype,n):
        a=access[i]
        start=views[a['bufferView']]['byteOffset']
        return np.frombuffer(chunk,dtype,offset=start,count=a['count']*n).reshape((-1,n))
    for mesh in doc['meshes']:
        prim=mesh['primitives'][0]
        idx=prim['indices']
        tris=arr(idx,'<u4',1).reshape((-1,3))
        rgb=arr(prim['attributes']['COLOR_0'],'<u2',4)[tris[:,0],:3]/65535.
        c=np.rint(np.where(rgb<.0031308,rgb*12.92,1.055*rgb**(1/2.4)-.055)*255).astype('i')
        colors=c @ np.array([65536,256,1])
        unique,offsets=np.unique(colors,return_inverse=True)
        kinds=np.array([lut.get(k,0) for k in unique])[offsets]
        groups=np.unique(kinds)
        if len(groups)==1:
            prim['material']=int(groups[0]);continue
        case=access[idx]
        mesh['primitives']=[]
        rearranged=tris[np.argsort(kinds,kind='stable')]
        tris[:]=rearranged
        n=0
        for i,k in enumerate(groups):
            count=int(np.count_nonzero(kinds==k)*3)
            a=dict(case,count=count,byteOffset=n*4)
            if not i:access[idx]=a
            else:access.append(a)
            mesh['primitives'].append(dict(prim,indices=(len(access)-1 if i else idx),material=int(k)))
            n+=count
    primitives=[p for mesh in doc['meshes'] for p in mesh['primitives']]
    used=sorted({p['material'] for p in primitives})
    doc['materials']=[doc['materials'][i] for i in used]
    for p in primitives:p['material']=used.index(p['material'])
    text=json.dumps(doc,ensure_ascii=False,separators=(',',':')).encode()
    text+=b' '*(-len(text)%4)
    with open(path,'wb') as out:
        out.write(struct.pack('<4sIIII',b'glTF',2,len(chunk)+len(text)+28,len(text),0x4e4f534a))
        out.write(text);out.write(struct.pack('<I4s',len(chunk),b'BIN\0'));out.write(chunk)

if __name__=='__main__':
    import sys
    classify(sys.argv[1])

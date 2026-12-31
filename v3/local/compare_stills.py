"""Audit two native PNG sets under identical single-shot settings. Run with Pillow + numpy."""
import json
from pathlib import Path
import sys

import numpy as np
from PIL import Image

FIELDS = ('blender','model','chosen','active_cards','cycles_device','camera','width','height',
          'samples','tile','denoise','transform','exposure')


def read(folder):
    data = json.loads((folder/'blender.json').read_text(encoding='utf-8'))
    assert not data.get('issue') and not data['missing_assets']
    assert data['chosen']=='OPTIX' and data['cycles_device']=='GPU'
    source = folder/data['file']
    assert source.stat().st_size==data['size_bytes']
    with Image.open(source) as image:
        assert image.size==(data['width'],data['height']) and image.format=='PNG'
        a = np.asarray(image.convert('RGB'),dtype=np.float32)/255
    return {k:data[k] for k in FIELDS}, {
        'libraries':data['libraries'],'render_seconds':data['render_seconds'],
        'black_clip_pct':round(float(100*np.mean(a.max(axis=2)<.025)),4),
        'white_clip_pct':round(float(100*np.mean(a.min(axis=2)>.981)),4),
        'median_rgb':[int(x) for x in np.rint(255*np.median(a,axis=(0,1)))]}


def compare(before,after,name):
    settings,a = read(before/name)
    other,b = read(after/name)
    if settings!=other:
        raise ValueError({k:(settings[k],other[k]) for k in FIELDS if settings[k]!=other[k]})
    return dict(settings=settings,before=a,after=b)


if __name__=='__main__':
    src,dst,out,*keys=sys.argv[1:]
    records=[compare(Path(src),Path(dst),key) for key in keys]
    if not records:
        raise ValueError('Missing views')
    Path(out).write_text(json.dumps(records,ensure_ascii=False,indent=1)+'\n',encoding='utf-8',newline='\n')
    for r in records:
        print(r['settings']['model'],r['settings']['camera'],r['before'],r['after'])

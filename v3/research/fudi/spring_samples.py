"""Compare W colour regions and rafter centres at two intermediate scan lines.

Reuses the archived material rectangles. W is a 2016 fitting reference. The
render and the hand readings do not constitute an independent survey.
"""
import argparse
import csv
import json
from pathlib import Path

import numpy as np
from PIL import Image

from verify_photo import W,OUT,EXTRA,extract,lab,rgb


def sample(before,after):
    a,b=[np.asarray(Image.open(p).convert('RGB')) for p in (before,after)]
    assert a.shape==b.shape and abs(a.shape[1]/a.shape[0]-3568/2368)<.002
    src=np.asarray(Image.open(W).convert('RGB'))
    with (OUT/'materials.csv').open(encoding='utf-8-sig') as fp:
        boxes=[(row[1],list(map(int,row[4:8]))) for row in csv.reader(fp) if row[0]=='IMG-2016-01']
    rows=[]
    for name,xy in boxes+EXTRA:
        ref=extract(src,xy)
        row=dict(location=name,rectangle=xy,photo=rgb(ref))
        for key,img in [('before',a),('after',b)]:
            p=extract(img,xy)
            d=lab(p)-lab(ref)
            row[key]=dict(median=rgb(p),de76=round(float(np.linalg.norm(d)),2),dL=round(float(d[0]),2))
        rows.append(row)
    def stats(k):
        return dict(median_delta_E76=round(float(np.median([q[k]['de76'] for q in rows])),3),
                    median_dL=round(float(np.median([q[k]['dL'] for q in rows])),3),
                    darker=sum(q[k]['dL']<0 for q in rows))
    return dict(size=[a.shape[1],a.shape[0]],before=stats('before'),after=stats('after'),
                improved_count=sum(q['after']['de76']<q['before']['de76'] for q in rows),
                boxes=rows)


def between_rows(records):
    # Approximate centres read on W between the two calibration lines. The
    # high red-channel contrast helps separate these timbers from the gaps.
    controls=[(778,[1506,1553,1602,1649,1698,1747,1795,1843,1892,1941,1984,2031,2075]),
              (806,[1498,1546,1595,1645,1694,1745,1793,1843,1892,1942,1987,2033,2077])]
    out=[]
    for y,x in controls:
        errs=[]
        for r,t in zip(records['rafters'],x,strict=True):
            a,b=r['head_px'],r['tip_px']
            px=a[0]+(b[0]-a[0])*(y-a[1])/(b[1]-a[1])
            errs.append(round(px-t,3))
        out.append(dict(y=y,x=x,signed_dx=errs,mean_abs_px=round(float(np.mean(np.abs(errs))),3),
                        max_abs_px=round(float(np.max(np.abs(errs))),3)))
    return out


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    for arg in ('before','after','old_geometry','new_geometry','output'):
        cli.add_argument(arg,type=Path)
    ns=cli.parse_args()
    row=sample(ns.before,ns.after)
    print(row['before'],row['after'],row['improved_count'])
    for label,f in [('before',ns.old_geometry),('after',ns.new_geometry)]:
        old=json.loads(f.read_text(encoding='utf8'))[0]
        assert old['master']=='jiangyin-2017.blend'
        row[label]['intermediate_rows']=between_rows(old)
    ns.output.write_text(json.dumps(row,indent=1,ensure_ascii=False)+'\n',encoding='utf8',newline='\n')

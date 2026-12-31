"""E17 matched crops on the original raster, before and after a V3 change."""
from pathlib import Path
import sys,json
import numpy as np
from PIL import Image
from colour import lab,hexcolor,REF,P

EXTRA=[
 ('天光','西口左上',43,39,202,152),('天光','高云间',498,136,644,205),
 ('天光','楼间薄云',388,359,483,404),('天光','右侧暖光',1090,108,1189,214),
 ('街景','宣传亭下沿格栅',250,716,265,723),('街景','宣传亭浅墙',257,687,273,701),
 ('街景','樟树西南侧',500,520,580,625),('街景','樟树分枝',583,538,658,632),
 ('街景','宣传亭后叶团',246,571,336,645),('街景','左侧远景',345,560,410,650),
 ('街景','信息牌',481,744,551,766),('街景','主楼右侧广告',1057,407,1112,435),
 ('街景','右侧竖窗',1008,539,1030,582),('街景','显示屏',1067,520,1142,579),
 ('街景','红灯箱',1007,633,1041,709),('街景','右前车道',1049,797,1116,814),
 ('街景','出租车门',323,846,417,871),('街景','出租车前轮',455,855,493,891),
 ('街景','旅行车侧窗',661,861,783,895)]


def sample(inputs):
    files=[next(REF.glob('renmin*.jpg'))]+[Path(p) for p in inputs]
    images=[Image.open(p).convert('RGB') for p in files]
    assert all(im.height*4==im.width*3 for im in images)
    def region(im,rect):
        r=tuple(round(u*im.width/4032) for u in rect)
        return np.median(np.asarray(im.crop(r)),axis=(0,1))
    parts=[('钟楼与华联',name,rect) for name,*rect in P['E17']]
    parts.extend((cat,name,[round(u*4032/1240) for u in rect]) for cat,name,*rect in EXTRA)
    records=[]
    for cat,name,rect in parts:
        ref,*samples=[region(im,rect) for im in images]
        row=dict(region=cat,name=name,rect=rect,E17=hexcolor(ref),renders=[])
        for rgb in samples:
            d=lab(rgb)-lab(ref)
            row['renders'].append(dict(rgb=hexcolor(rgb),dL=round(float(d[0]),2),
                                      de76=round(float(np.linalg.norm(d)),2)))
        records.append(row)
    summary={}
    for category in ('钟楼与华联','天光','街景'):
        d=np.array([[m['de76'] for m in q['renders']] for q in records if q['region']==category])
        entry=dict(n=len(d),median_deltaE76=np.median(d,axis=0).round(3).tolist(),
                   improved=int((d[:,0]>d[:,-1]).sum()))
        print(category,entry)
        summary[category]=entry
    return dict(rasters=[list(i.size) for i in images],summary=summary,records=records)


if __name__=='__main__':
    before,after,out=sys.argv[1:]
    result=sample([before,after])
    Path(out).write_text(json.dumps(result,ensure_ascii=False,indent=1)+'\n',
                         encoding='utf8',newline='\n')

"""Regional image comparisons in camera space. No pixel reproduction."""
from pathlib import Path
import csv,sys
import numpy as np
from PIL import Image
HERE=Path(__file__).resolve().parent
BASE=HERE.parents[2]
REF=BASE/'references/江阴老城中心/street/licensed'
OUT=BASE/'work/v3/clock'
sys.path.insert(0,str(HERE.parent/'park'))
from compare_regions import lab, hexcolor
P={
 'E17':[
    ('西钟面浅圈',3182,838,3259,942),
    ('钟楼石柱',3080,799,3134,933),
    ('山花石面',3189,742,3258,799),
    ('钟楼高窗之间',3156,1177,3383,1193),
    ('钟楼东墙',3120,1394,3191,1523),
    ('北高窗下间墙',3031,1516,3099,1559),
    ('三拱中央白键',2568,1459,2588,1501),
    ('拱侧青玻璃',2531,1468,2558,1509),
    ('右翼石墙',2832,1629,2889,1939),
    ('左侧幕墙',2494,1623,2527,1774),
    ('右侧幕墙',2719,1680,2758,1929),
    ('竖字金属板',2568,1866,2627,1891),
    ('门头石材',2548,2038,2646,2069),
    ('表画白底',2515,2138,2579,2164),
    ('表画灰底',2727,2153,2780,2186),
    ('门洞',2556,2241,2614,2282),
    ('门柱',2677,2164,2693,2194),
 ],
 'X1':[
    ('顶层弧窗',1348,464,1646,518),('红色广告',1444,575,1734,615),
    ('半透梯井',2011,367,2095,546),('圆徽',2292,181,2346,225),
    ('银色铝板',2182,165,2249,472)],
 'X2':[
    ('左塔银色铝板',95,365,170,752),('玻璃梯井暗带',227,911,307,1065),
    ('金带顶格',123,1239,316,1273),('左段金色百叶',74,1310,228,1510),
    ('银墙下段',417,794,477,1112),
 ]}
def compare():
 rows=[]
 for key,pts in P.items():
  path=next(REF.glob('renmin*.jpg' if key=='E17' else '*exit'+key[-1]+'_*.jpg'))
  fn='clock_west' if key=='E17' else 'clock_ref'+key[-1]
  shot=OUT/('2017' if key=='E17' else '2025')/(fn+'.jpg')
  if not shot.exists():
    print('Missing MCP render',shot)
    continue
  ref=Image.open(path);test=Image.open(shot)
  w,h=ref.size
  for name,x,y,u,v in pts:
    # Compare median RGB independently on each unmodified raster.
    a,b=[np.median(np.asarray(im.crop(tuple(round(i*q) for i,q in zip((x,y,u,v),
          (im.width/w,im.height/h)*2))).convert('RGB')),axis=(0,1)) for im in (ref,test)]
    diff=lab(b)-lab(a)
    rows.append([key,fn,*test.size,name,x,y,u,v,hexcolor(a),hexcolor(b),
                 *np.round(diff,2),round(np.linalg.norm(diff),2)])
    print(name,hexcolor(a),hexcolor(b),rows[-1][-1])
  errors=[r[-1] for r in rows if r[0]==key]
  print(key,'median',np.median(errors),'max',max(errors))
 with (HERE/'colour.csv').open('w',encoding='utf-8-sig',newline='') as fp:
  w=csv.writer(fp)
  w.writerow('参考 模型机位 渲染宽 渲染高 取样点 左 上 右 下 照片RGB 渲染RGB dL da db DeltaE76'.split())
  w.writerows(rows)
if __name__=='__main__':compare()

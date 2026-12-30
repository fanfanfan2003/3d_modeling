"""Image-space material check. Daylight, weather, shadow, exposure and colour processing differ."""
from pathlib import Path
import csv
from functools import lru_cache
import numpy as np
from PIL import Image,ImageOps

HERE=Path(__file__).resolve().parent
BASE=HERE.parents[2]
REF=BASE/'references/江阴老城中心/park/images'
OUT=BASE/'work/v3/park'
# Bounds are on the camera working raster, with identical crop on both images.
controls={
    'P02': ('park_front',1280,850,[
        ('灰色瓦面',258,328,401,387), ('右窗下墙',1018,553,1155,581),
        ('中央纵铺',603,647,663,688),('东侧砖带',1045,626,1176,667),
        ('深灰铺地',396,719,597,781)]),
    'P05': ('park_walk',750,1000,[
        ('近距瓦面',262,209,496,278), ('西侧联板',54,520,69,686),
        ('通道西壁',97,627,146,696), ('通道东壁',589,633,640,693),
        ('中心石板',324,870,421,922),('匾下深木横枋',206,378,303,404),
        ('东柱石脚',681,799,706,811)]),
    'P06': ('park_side',1280,960,[
        ('山墙',814,434,1021,589),('东侧勒脚',961,670,1017,682),
        ('东绿篱',852,627,939,682),('东人字砖',648,854,914,931),
        ('文保碑',627,616,673,658),('右侧屋瓦',669,376,742,384)]),
    'P09': ('park_arch',1280,850,[
        ('右柱石色',648,285,686,402),('石狮躯干',642,468,703,547),
        ('下台铺地',363,726,556,811),('正面匾额',379,243,480,263)]),
}


def lab(pixel):
    srgb=np.asarray(pixel)/255.
    linear=np.where(srgb<.04045,srgb/12.92,((srgb+.055)/1.055)**2.4)
    xyz=np.array([[.4124564,.3575761,.1804375],[.2126729,.7151522,.0721750],
                  [.0193339,.1191920,.9503041]]) @ linear
    t=xyz/np.array([.95047,1,1.08883])
    x,y,z=np.where(t>.008856,t**(1/3),t*(841/108)+4/29)
    return np.array([116*y-16,500*(x-y),200*(y-z)])


def hexcolor(arr):
    return '#%02x%02x%02x'%tuple(arr.astype('int'))


def save():
    rows=[]
    for k,(name,w,h,patches) in controls.items():
        ref=ImageOps.exif_transpose(Image.open(next(REF.glob(k+'_*.jpg'))))
        shot=Image.open(OUT/'2017'/(name+'.jpg'))
        imgs=[np.array(a.convert('RGB').resize((w,h))) for a in [ref,shot]]
        for ident,x,y,u,v in patches:
            a,b=[np.median(t[y:v,x:u,:],axis=(0,1)) for t in imgs]
            delta=lab(b)-lab(a)
            error=round(np.linalg.norm(delta),2)
            rows.append([k,name,*shot.size,ident,x,y,u,v,hexcolor(a),hexcolor(b),*np.round(delta,2),error])
            print(ident,hexcolor(a),hexcolor(b),np.round(delta,2),error)
    with (HERE/'color_check.csv').open('w',encoding='utf-8-sig') as fp:
        wr=csv.writer(fp)
        wr.writerow('参考 模型机位 渲染宽 渲染高 取样点 左 上 右 下 参考RGB 中位渲染RGB L差 a差 b差 DeltaE76'.split())
        wr.writerows(rows)


if __name__=='__main__':
    save()

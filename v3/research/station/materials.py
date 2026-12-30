"""Compare fixed 4:3 reference swatches and test renders in display space.
Metric is CIE 1976 distance on median sRGB after D65 conversion. This is
a pixel check of a lit image, never a physical reflectance measurement.
"""
import csv
import sys
from pathlib import Path
import numpy as np
from PIL import Image
ROOT=Path(__file__).resolve().parents[3]
source=ROOT/'references/江阴老城中心/street/licensed'
default=ROOT/'work/v3/station/2025'
keys={1:'exit1',2:'station',3:'exit3'}
skip={'站牌字与底混合','玻璃透景','扶梯扶手','盲道'}
def photo(no):
    return next(source.glob(f'zhongshan*exit{no}_*.jpg'))

def rgb_to_lab(rgb):
    c=np.asarray(rgb)/255.
    c=np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
    xyz=np.array([[.4124564,.3575761,.1804375],[.2126729,.7151522,.0721750],[.0193339,.1191920,.9503041]])@c
    xyz=xyz/[.95047,1.,1.08883]
    k=6/29
    x,y,z=np.where(xyz>k**3,np.cbrt(xyz),xyz/(3*k*k)+4/29)
    return np.array([116*y-16,500*(x-y),200*(y-z)])

def sample(im,box):
    k=np.array([im.width/4096,im.height/3072]*2)
    return np.median(np.asarray(im.crop(tuple(np.rint(box*k).astype(int)))).reshape(-1,3),axis=0)

def compare(folder,ext):
    swatches=list(csv.DictReader(Path(__file__).with_name('swatches.csv').open()))
    tohex=lambda v:'#'+'%02x%02x%02x'%tuple(np.rint(v).astype(int))
    rows=[]
    for i,key in keys.items():
        render=folder/(key+ext)
        if not render.is_file():continue
        original=Image.open(photo(i)).convert('RGB')
        estimate=Image.open(render).convert('RGB')
        assert abs(estimate.width/estimate.height-4/3)<.01, f'Expected a 4:3 frame at {render}'
        for row in swatches:
            if int(row['exit'])!=i or row['surface'] in skip:continue
            box=np.array([int(row[k]) for k in ('u0','v0','u1','v1')])
            a,b=sample(original,box),sample(estimate,box)
            diff=rgb_to_lab(b)-rgb_to_lab(a)
            rows.append([i,row['surface'],tohex(a),tohex(b),round(diff[0],2),round(np.linalg.norm(diff),2)])
    return rows
if __name__=='__main__':
    out=csv.writer(sys.stdout)
    out.writerow(['exit','patch','photo_rgb','render_rgb','render_minus_photo_Lstar','delta_E76'])
    out.writerows(compare(Path(sys.argv[1]) if len(sys.argv)>1 else default,
                          sys.argv[2] if len(sys.argv)>2 else '.jpg'))

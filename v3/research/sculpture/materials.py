"""Representative W sample medians and 92nd percentiles in display sRGB.
Frames have separate exposure and lights. These are not metal reflectances.
"""
import csv,sys
from pathlib import Path
import numpy as np
from PIL import Image
ROOT=Path(__file__).resolve().parents[3]
BOXES={'颅顶':(216,69,267,101),'前额':(211,108,259,135),
       '提桶上臂':(121,264,150,321),'前襟':(176,311,269,382),
       '小腿':(279,645,304,729),'裤腿':(258,471,308,538),
       '木桶':(61,652,199,695),'边沿地砖':(365,720,398,758)}

def compare(path):
    ref=next((ROOT/'references/江阴老城中心/street/licensed').glob('guang*jpg'))
    frames=[Image.open(file).convert('RGB') for file in (ref,path)]
    for im in frames:
        assert abs(im.width/im.height-3568/2368)<.005
    for name,box in BOXES.items():
        area=np.array(box)+[2325,1150]*2
        row=[name,*area]
        for im in frames:
            b=area*im.width/3568
            p=np.asarray(im.crop(tuple(b.round().astype(int)))).reshape(-1,3)
            for q in (.5,.92):
                row.append('#'+np.quantile(p,q,axis=0).round().astype('uint8').tobytes().hex())
        yield row

if __name__=='__main__':
    out=csv.writer(sys.stdout,lineterminator='\n')
    out.writerow(['surface','u0','v0','u1','v1','photo_p50','photo_p92','model_p50','model_p92'])
    out.writerows(compare(Path(sys.argv[1]) if len(sys.argv)>1 else ROOT/'work/v3/sculpture/2017/fudi_spring.jpg'))

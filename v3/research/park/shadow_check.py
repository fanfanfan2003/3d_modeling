"""Measure displacement of a simulated December shadow from the photograph."""
from pathlib import Path
import numpy as np
from scipy.ndimage import gaussian_filter
from PIL import Image
import csv
HERE=Path(__file__).resolve().parent
shot=np.asarray(Image.open(HERE.parents[2]/'work/v3/park/2017/park_walk.jpg').resize((750,1000)),float)
# Measure the strongest local luminance gradient close to the P05 boundary.
# Exclude the centre lamp, the post and the wall plaques where contrast is ambiguous.
luma=gaussian_filter(np.dot(shot[...,:3],[.2126,.7152,.0722]),2.3)
gy,gx=np.gradient(luma)
rows=[]
for sample in csv.DictReader(open(HERE/'solar_edges.csv',encoding='utf-8-sig')):
 u=round(float(sample['P05_u']))
 v=round(float(sample['P05_v']))
 if sample['面']=='东墙':
  if v>607 or 465<v<556:continue
  j=u-21+int(np.argmax(gx[v,u-21:u+22]))
  delta=j-u
  strength=gx[v,j]
  uv=j,v
 else:
  if 351<u<409:continue
  j=v-21+int(np.argmax(gy[v-21:v+22,u]))
  delta=j-v
  strength=gy[j,u]
  uv=u,j
 rows.append([sample['面'],u,v,*uv,delta,round(strength,3)])
for target in ('地坪','东墙'):
 values=np.array([r[-2] for r in rows if r[0]==target])
 print(target,len(values),round(np.median(np.abs(values)),2),round(np.mean(values),2),max(abs(values)))
with (HERE/'shadow_check.csv').open('w',encoding='utf-8-sig') as f:
 wr=csv.writer(f)
 wr.writerow('投影面 P05_u P05_v 模型u 模型v 沿取样轴偏差px 梯度'.split())
 wr.writerows(rows)

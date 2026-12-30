"""Compare the W study against the licensed October 2016 west view.
Only scalar data is written. Use an untouched render, horizontal FOV of a
24 mm lens on a 36 mm sensor, and the same near-1.507 aspect ratio as W.

    python v3/research/fudi/verify_photo.py work/v3/fudi/2017/fudi_spring.jpg
"""
import argparse
import csv
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter

OUT = Path(__file__).resolve().parent
REF = OUT.parents[2]/'references/江阴老城中心/street/licensed'
W = REF/'guangji_spring_west_2016_CC-BY-SA-4.0_maomao.jpg'

EXTRA = [
 ('左前柱下半',[457,1325,507,1461]),('右前柱',[3013,1037,3056,1275]),
 ('左前鼓础',[442,1548,526,1581]),('右前鼓础',[3002,1558,3077,1587]),
 ('右侧矮墙',[3270,1419,3380,1494]),('左侧矮墙',[73,1445,238,1501]),
 ('石碑底座',[1529,1746,1701,1909]),('井圈前砖',[901,1919,1114,2013]),
 ('中部木梁',[1530,899,1788,921]),('左侧绿墙',[545,1071,664,1201]),
 ('绿墙上方底招',[630,942,691,970]),('左店玻璃',[43,1093,104,1260]),
 ('西侧井台',[1174,1710,1320,1755]),('东侧光井',[2091,232,2255,437])]


def lab(x):
    p = np.array(x)/255.
    channels = np.where(p>.04045, ((p+.055)/1.055)**2.4, p/12.92)
    xyz = np.array([[.4124564,.3575761,.1804375],
                    [.2126729,.7151522,.0721750],
                    [.0193339,.119192,.9503041]]) @ channels
    scaled = xyz/np.array([.95047,1,1.08883])
    x,y,z = np.where(scaled>.008856, np.cbrt(scaled), 7.787*scaled+16/116)
    return np.array([116*y-16,500*(x-y),200*(y-z)])


def rgb(values):
    return '#%02X%02X%02X' % tuple(np.round(values).astype(int))


def extract(arr, xy):
    scale = [arr.shape[1]/3568,arr.shape[0]/2368]*2
    x1,y1,x2,y2 = (np.array(xy)*np.array(scale)).round().astype(int)
    region = arr[y1:y2,x1:x2,:].reshape((-1,3))
    if not len(region):
        raise ValueError('Resolution is too low for this ROI')
    return np.median(region, axis=0)


def write(filename, headers, rows):
    with (OUT/filename).open('w', encoding='utf-8-sig') as fp:
        table = csv.writer(fp, lineterminator='\n')
        table.writerow(headers)
        table.writerows(rows)


def color(ref, img, save):
    with (OUT/'materials.csv').open(encoding='utf-8-sig') as fp:
        samples = [(r[1],list(map(int,r[4:8]))) for r in csv.reader(fp)
                   if r[0]=='IMG-2016-01']
    result = []
    for name, xy in samples + EXTRA:
        v, p = extract(ref,xy), extract(img,xy)
        diff = lab(p)-lab(v)
        d = np.linalg.norm(diff)
        print(name, rgb(v), rgb(p), round(d,1), 'ΔL', round(diff[0],1))
        result.append([name,*xy,rgb(v),rgb(p),round(d,2),round(diff[0],2)])
    print('median ΔE76', np.median([a[-2] for a in result]))
    if save:
        write('render-samples.csv',
              ['W原图位置','x0','y0','x1','y1','照片中位数','渲染同位置中位数',
               'ΔE76','ΔL* 渲染减实拍'], result)


def overlap(n, m):
    """Area weights for a pixel grid. No output image is generated."""
    x = np.arange(n)
    low = np.arange(m)[:,None]*n/m
    high = low+n/m
    return np.maximum(0, np.minimum(x+1,high)-np.maximum(x,low))*m/n


def statistics(roi):
    lightness = roi @ [.299,.587,.114]
    resid = lightness-gaussian_filter(lightness, 2.42)
    return [lightness.mean(),lightness.std(),resid.std()]


def grain(ref, img, save):
    result = []
    boxes = [('底座',(325,389,465,433)), ('碑面左缘',(319,304,343,348))]
    for label, rect in boxes:
        # Match the smaller sample's dimensions by box integration on the larger ROI.
        crops = []
        for image in (ref,img):
            x0,y0,x1,y1 = np.round(np.array(rect)*image.shape[1]/810).astype(int)
            crops.append(image[y0:y1,x0:x1].astype(float))
        H,W = np.min([q.shape[:2] for q in crops],axis=0)
        for name, roi, image in zip(('W 实拍','MCP 预览'),crops,(ref,img)):
            h,w = roi.shape[:2]
            y = overlap(h,H)
            x = overlap(w,W)
            integrated = np.stack([y @ roi[:,:,k] @ x.T for k in range(3)], axis=-1)
            values = [*roi.mean(axis=(0,1)),*statistics(roi),statistics(integrated)[-1]]
            row = [name,image.shape[1],image.shape[0],label,*rect,W,H,
                   *[round(float(q),2) for q in values]]
            result.append(row)
            print(*row)
    if save:
        write('grain.csv',
              ['来源','宽','高','部位','810宽x0','810宽y0','810宽x1','810宽y1',
               '统一采样列数','统一采样行数','R均值','G均值','B均值','灰度均值',
               '灰度标准差','原像素σ=2.42高通标准差','统一采样σ=2.42高通标准差'],result)


def plate_glass(save):
    """Front/back two-pass straight-through estimate, excluding internal re-bounces.
    The Blender mixes also contain a reflective metallic lobe and surface smudging.
    This table evaluates the shader weights only and is not a radiometric calibration.
    """
    n = 1.48
    F0 = .03746
    tint = np.array([0xc4,0xd7,0xd6])/255
    color = ((tint+.055)/1.055)**2.4
    rows = []
    for deg in (0,15,30,42,45,55,60,65,70,75,80,85):
        theta = np.radians(deg)
        mu = np.cos(theta)
        r = F0+(1-F0)*(1-mu)**5
        # Fresnel reference, air-to-glass. Transmittance excludes absorption.
        ct = np.sqrt(1-(np.sin(theta)/n)**2)
        rs = ((mu-n*ct)/(mu+n*ct))**2
        rp = ((n*mu-ct)/(n*mu+ct))**2
        reference = (rs+rp)/2
        pair = (1-r)**2
        weighted = pair*(.935+.065*color)**2
        rows.append([deg,*[round(float(x),5) for x in
                          (reference,r,r-reference,pair,*weighted)]])
    if save:
        write('glass.csv',
              ['入射角度','空气至玻璃菲涅耳平均值','单面 Schlick 权重','权重减参考',
               '两界面直通权重','含色调直通 R','含色调直通 G','含色调直通 B'],rows)
    return rows


if __name__=='__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('render',type=Path)
    cli.add_argument('--save',action='store_true')
    args = cli.parse_args()
    reference = np.array(Image.open(W).convert('RGB'))
    render = np.array(Image.open(args.render).convert('RGB'))
    assert reference.shape[:2]==(2368,3568)
    assert abs(render.shape[1]/render.shape[0]-3568/2368)<.005
    color(reference,render,args.save)
    grain(reference,render,args.save)
    plate_glass(args.save)

"""Review native Cycles frames and their depth/normal/light passes.

Flow is reconstructed by the actual camera matrices. Exclude newly hidden
surfaces and invalid depths from temporal differences. Report outliers for
inspection, without implying a score of geographic or photographic fidelity.
"""
import csv
import json
import sys
from pathlib import Path

import numpy as np
import OpenEXR
from PIL import Image
from scipy.ndimage import gaussian_filter, label, find_objects, map_coordinates


def percent(x):
    return round(float(100*np.mean(x)),4) if x.size else None


def luma(a):
    return a[...,0]*.2126+a[...,1]*.7152+a[...,2]*.0722


def linear(a):
    return np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4)


class Cleaner:
    def __init__(self):
        global oidn
        import oidn
        self.dev = oidn.NewDevice()
        oidn.CommitDevice(self.dev)

    def clean(self, img, albedo=None, normal=None):
        buf = np.empty_like(img)
        height,width,_ = img.shape
        f = oidn.NewFilter(self.dev,'RT')
        arrays = dict(color=img,output=buf)
        if albedo is not None:
            arrays.update(albedo=np.clip(albedo,0.,1.),normal=np.clip(normal,-1.,1.))
        for k,a in arrays.items():
            assert a.flags.c_contiguous and a.dtype==np.float32
            oidn.SetSharedFilterImage(f,k,a,oidn.FORMAT_FLOAT3,width,height)
        oidn.CommitFilter(f)
        oidn.ExecuteFilter(f)
        if oidn.GetDeviceError(self.dev):
            raise RuntimeError('OIDN render filter failed')
        oidn.ReleaseFilter(f)
        assert np.isfinite(buf).all()
        return np.clip(.946*buf+.054*img,0,1)

    def close(self):
        oidn.ReleaseDevice(self.dev)


def largest_zone(mask):
    blobs, n = label(mask)
    if not n:
        return None
    counts = np.bincount(blobs.ravel())
    k = int(np.argmax(counts[1:]))+1
    sy,sx = find_objects(blobs)[k-1]
    return [int(counts[k]),sx.start,sy.start,sx.stop,sy.stop]


def read_frame(folder, key, cleaner, target, guide=True):
    rgb = np.asarray(Image.open(folder/(key+'.png')).convert('RGB'),dtype='f')/255.
    exr = OpenEXR.File(str(folder/(key+'.exr')))
    channels = exr.channels()
    prefix = next(k[:-len('Depth.Z')] for k in channels if k.endswith('.Depth.Z'))
    def get(name):
        # Cycles changed the names of the diffuse passes in recent EXRs.
        if prefix+name not in channels:
            name = {'DiffDir':'Diffuse Direct','DiffCol':'Diffuse Color'}[name]
        return channels[prefix+name].pixels
    def vec(name):
        return np.stack([get(name+'.'+c) for c in 'XYZ'],axis=-1)
    depth = get('Depth.Z')
    assert rgb.shape[:2] == depth.shape
    normal = vec('Normal')
    albedo = get('Denoising Albedo')
    if not all(np.isfinite(a).all() for a in (get('Combined'), normal, albedo)):
        raise ValueError('Invalid frame channels '+key)
    if cleaner is None:
        # The OptiX walkthrough already used Blender OIDN before display conversion.
        img = rgb
    elif guide:
        img = cleaner.clean(rgb, np.ascontiguousarray(albedo,dtype='f'),vec('Denoising Normal'))
    else:
        img = cleaner.clean(rgb)
    target.mkdir(exist_ok=True,parents=True)
    Image.fromarray(np.rint(255*img).astype('uint8')).save(target/(key+'.jpg'),quality=96,subsampling=0)
    # The EXR is in scene-linear space. Clipping is evaluated on the actual display output.
    out = luma(linear(img))
    light = gaussian_filter(luma(get('DiffDir')),1.32)
    valid = (depth>0.) & (depth<4000.) & np.isfinite(depth)
    values = depth[valid]
    low = np.max(img,axis=-1)<.025
    high = np.min(img,axis=-1)>.981
    dark = valid & (out<.004)
    central = np.s_[int(.32*len(depth)):int(.68*len(depth)),int(.32*depth.shape[1]):int(.68*depth.shape[1])]
    stats = dict(frame=key,width=depth.shape[1],height=len(depth),
                 median_Y=round(float(np.median(out)),5),
                 dark_pct=percent(dark),black_clip_pct=percent(low),white_clip_pct=percent(high),
                 geometry_pct=percent(valid),
                 min_depth_m=round(float(values.min()),4) if values.size else None,
                 near_center_pct=percent(depth[central]<.38),
                 black_zone=largest_zone(low),white_zone=largest_zone(high))
    return dict(stats=stats,y=gaussian_filter(out,.83),light=light,depth=depth,normal=normal,
                valid=valid,diffuse=luma(get('DiffCol')))


def continuity(before, after):
    """Compare the same visible surfaces. Cycles perspective depth is measured along the optical axis."""
    cam0, cam1 = before['cam'],after['cam']
    h,w = before['depth'].shape
    y,x = np.nonzero(before['valid'])
    if not len(x):
        return dict(overlap_pct=0.)
    ray = np.column_stack(((x+.5-w*.5)/cam0['f_px'],(h*.5-y-.5)/cam0['f_px'],-np.ones_like(y)))
    xyz = ray*before['depth'][y,x,None]
    delta = np.linalg.inv(np.asarray(cam1['matrix']))@np.asarray(cam0['matrix'])
    q = xyz@delta[:3,:3].T+delta[:3,3]
    u,v = q[:,0],q[:,1]
    z = -q[:,2]
    scale = cam1['f_px']/np.maximum(z,.001)
    next_x = u*scale+w*.5-.5
    next_y = -v*scale+h*.5-.5
    xn = np.clip(np.rint(next_x).astype(int),0,w-1)
    yn = np.clip(np.rint(next_y).astype(int),0,h-1)
    projected = z
    err = abs(after['depth'][yn,xn]-projected)
    aligned = np.einsum('ij,ij->i',before['normal'][y,x],after['normal'][yn,xn])>.917
    good = ((z>.02)&(next_x>1)&(next_x<w-2)&(next_y>1)&(next_y<h-2)&
            (err < .016+.008*projected)&aligned)
    valid = int(good.sum())
    stats = dict(overlap_pct=percent(good),matched_pixels=valid)
    if valid<32:
        return stats
    x,y = x[good],y[good]
    def compare(k):
        return before[k][y,x],map_coordinates(after[k],[next_y[good],next_x[good]],order=1,mode='nearest')
    y0,y1 = compare('y')
    l0,l1 = compare('light')
    d0,d1 = compare('diffuse')
    ev = np.log2((y1+.012)/(y0+.012))
    stable = (np.minimum(d0,d1)>.031)&(abs(d0-d1)<.085)
    flicker = (abs(ev)>1.35)&stable
    direct_change = (abs(np.log2((l1+.14)/(l0+.14)))>1.5)&(np.maximum(l1,l0)>.82)
    unstable_light = direct_change&flicker
    stats.update(shift_EV=round(float(np.median(ev)),4),
                 p95_abs_EV=round(float(np.percentile(abs(ev),95)),4),
                 flash_pct=percent(flicker[stable]),
                 light_jump_pct=percent(unstable_light[stable]))
    mark = np.zeros((h,w),bool)
    mark[yn[good][unstable_light],xn[good][unstable_light]] = True
    stats['jump_zone'] = largest_zone(mark)
    return stats


def warnings(stats):
    reasons = []
    for key,threshold,msg in [('black_clip_pct',.65,'黑位截断'),('white_clip_pct',.65,'亮部截断'),
                              ('dark_pct',17,'暗区占比'),('near_center_pct',2.,'近物挡镜'),
                              ('flash_pct',4.2,'相邻帧亮度变化'),('light_jump_pct',1.4,'照明跳变')]:
        if (stats.get(key) or 0)>threshold:
            reasons.append(msg)
    if abs(stats.get('shift_EV',0))>.52:
        reasons.append('曝光变化')
    if stats.get('overlap_pct',100.)<12:
        reasons.append('重合不足')
    return reasons


def report(src, target, keys=None, guide=True):
    src, target = Path(src),Path(target)
    if keys is None:
        cameras = json.loads((src/'cameras.json').read_text())
        assert len(cameras)>=2
    else:
        cameras = [dict(key=k) for k in keys]
    device = src/'device.json'
    precleaned = device.exists() and json.loads(device.read_text(encoding='utf-8')).get('denoise')=='OpenImageDenoise CPU'
    cleaner = None if precleaned else Cleaner()
    records = []
    last = None
    for camera in cameras:
        frame = read_frame(src,camera['key'],cleaner,target,guide)
        stats = frame['stats']
        if keys is None:
            frame['cam'] = camera
            stats['distance_m'] = round(camera['metres'],3)
            if last:
                stats.update(continuity(last, frame))
            last = frame
        stats['review'] = '、'.join(warnings(stats))
        print(stats['frame'],stats['median_Y'],stats['review'],flush=True)
        records.append(stats)
    if cleaner is not None:
        cleaner.close()
    name = 'frames' if keys is None else 'stills'
    previous = target/(name+'.json')
    if keys and previous.exists():
        updated = {r['frame']: r for r in json.loads(previous.read_text(encoding='utf-8'))}
        updated.update({r['frame']: r for r in records})
        records = [updated[k] for k in sorted(updated)]
    (target/(name+'.json')).write_text(json.dumps(records,ensure_ascii=False,indent=1)+'\n',encoding='utf-8',newline='\n')
    keys = list(dict.fromkeys(k for r in records for k in r))
    with (target/(name+'.csv')).open('w',newline='',encoding='utf-8-sig') as f:
        writer = csv.DictWriter(f,fieldnames=keys)
        writer.writeheader()
        writer.writerows(records)


if __name__=='__main__':
    src, target, *keys = sys.argv[1:]
    report(src,target,keys or None)

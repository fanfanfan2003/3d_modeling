"""CPU render denoising for Blender builds without the OIDN Cycles option."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
import oidn as od
dev=od.NewDevice()
od.CommitDevice(dev)
for p in sys.argv[1:]:
    path=Path(p)
    img=np.array(Image.open(path).convert('RGB'),dtype='f')/255
    h,w,_=img.shape
    result=np.empty_like(img)
    filt=od.NewFilter(dev,'RT')
    for k,a in [('color',img),('output',result)]:od.SetSharedFilterImage(filt,k,a,od.FORMAT_FLOAT3,w,h)
    od.CommitFilter(filt)
    od.ExecuteFilter(filt)
    assert not od.GetDeviceError(dev)
    od.ReleaseFilter(filt)
    # Preserve small signs and fine branches.
    final=Image.fromarray(np.clip((result*.91+img*.09)*255,0,255).astype('uint8'))
    final.save(path.with_suffix('.jpg'),quality=94,subsampling=0)
od.ReleaseDevice(dev)

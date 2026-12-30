"""Load a self-contained .blend, check the year and camera rig, then batch-render."""
from pathlib import Path
import bpy,json,sys
args=sys.argv[sys.argv.index('--')+1:]
s=bpy.context.scene
year=s['targetMonth'][:4]
assert year in ('2017','2025') and year in bpy.data.filepath
root=Path('work/v2')/year
root.mkdir(parents=True,exist_ok=True)
cameras={ob.name:dict(pos=list(ob.location),rot=list(ob.rotation_euler),ratio=ob['width_height_ratio'],mm=ob.data.lens,ortho_m=ob.data.ortho_scale if ob.data.type=='ORTHO' else 0) for ob in s.objects if ob.type=='CAMERA'}
assert len(cameras)==20 and 'station' in cameras and 'yimen' in cameras
assert sum('S1 中山公园站' in ob.name for ob in s.objects)==(0 if year=='2017' else 3)
assert sum(ob.type=='LIGHT' for ob in s.objects)==(1 if year=='2017' else 10)
assert bpy.data.objects['植被 · 交换模型树冠'].hide_render
stats=json.loads(Path(f'v2/data/stats-{year}.json').read_text())
trees=[ob for ob in s.objects if ob.name.startswith('树木 ')]
assert stats['tree_instances']==len(trees) and len({ob.data.name for ob in trees})==6
assert not any(im.filepath for im in bpy.data.images if im.type=='IMAGE' and not im.packed_file)
Path(f'v2/data/cameras-{year}.json').write_text(json.dumps(cameras,indent=1))
print('Validated',year,len(trees),'trees and',len(cameras),'cameras',flush=True)
s.render.use_persistent_data=True
for arg in args:
    label,width,samples=arg.split(',')
    s.camera=bpy.data.objects[label]
    s.render.resolution_x=int(width)
    s.render.resolution_y=round(int(width)/cameras[label]['ratio'])
    s.cycles.samples=int(samples)
    s.render.filepath=str((root/(label+'.png')).resolve())
    bpy.ops.render.render(write_still=True)

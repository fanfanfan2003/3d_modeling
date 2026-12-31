"""Blender MCP district assembly. Link tiles relative to each saved ENU master."""
import bpy
from pathlib import Path
from mathutils import Vector
import json
import sys
from look import save, setup, camera
from daylight import daylight

ROOT = Path('v3/model')
BASE = Path('v2/model')
DEFAULTS = ['terrain','paving','canopy','park','fudi','mall','clock','traffic','south']

# Only remove legacy groups after the child collection has loaded.
OLD = {'terrain':['01 ·','02 ·'], 'station':['11 · S1'],
       'canopy':['树木 ','植被 · 交换模型树冠'],
       'mall':['13 ·','14 ·','16 ·'], 'west':['17 · 2017']}
HIDE = ['15 · 临时陈设','17 · 2017']
EMPTY = {'mall':['13 ·','14 ·','16 ·'],'west':['17 · 2017']}
RETAIN = {'overview','plan','park','fudi','west','tower','hall','street','square','east','plaza','lane'}
CAMERAS = {
    'shopfront':((130.565,-42.334,1.681),(160.186,-38.093,5.275),22.8,1.5),
    'window_line':((144.419,-38.882,1.659),(164.231,-39.207,2.89),27,1.5),
    'street_eye':((121.767,-41.081,1.658),(182.993,-60.7,5.606),29,1.68),
    'shop_lamp':((134.065,-47.087,1.734),(159.02,-44.303,4.457),28.3,1.57),
    'street_low':((136.466,-46.213,1.193),(158.743,-49.84,3.322),24.0,1.636),
    'south_arch':((56.154,-21.661,1.601),(59.142,7.472,3.529),29,1.5)
}


def collection(asset, name):
    assert asset.exists(),asset
    with bpy.data.libraries.load(str(asset.resolve()), link=True,relative=True) as (src,dst):
        if name not in src.collections:
            raise ValueError((str(asset),name,src.collections[:8]))
        dst.collections = [name]
    coll = dst.collections[0]
    assert not coll.is_missing
    return coll


def assemble(year,destination,requested='',mode='sun',people=True):
    folder = Path(destination)
    master = folder/f'jiangyin-{year}.blend'
    root = BASE/master.name
    bpy.ops.wm.open_mainfile(filepath=str(root.resolve()),load_ui=False)
    s = bpy.context.scene
    original = list(bpy.data.objects)
    prefix = list(HIDE)
    tiles = (requested.split(',') if requested else DEFAULTS+(['station'] if year=='2025' else ['west']))
    if requested:
        for tile,extra in EMPTY.items():
            if tile not in tiles:
                prefix.extend(extra)
    blocks,cam_names = [],set()
    for block in tiles:
        asset = folder/'tiles'/f'{block}-{year}.blend'
        if not asset.exists() and requested:
            asset = ROOT/'tiles'/asset.name
        coll = collection(asset,block+' · '+year)
        prefix.extend(json.loads(coll.get('replace','[]')))
        prefix.extend(OLD.get(block,()))
        cam_names.update(obj.name for obj in coll.objects if obj.type=='CAMERA')
        blocks.append(coll)
    for o in original:
        if (o.type=='LIGHT' or o.name.startswith(tuple(prefix))
                or (o.type=='CAMERA' and (o.name not in RETAIN or o.name in cam_names))):
            bpy.data.objects.remove(o,do_unlink=True)
    setup(s,year)
    for coll in blocks:
        s.collection.children.link(coll)
    for label,cam in CAMERAS.items():
        if label not in s.objects:
            camera(s.collection,label,*cam)
    if 'fudi' in tiles:
        from spring_views import install
        install(s)
    if people:
        from casting import populate
        populate(s,year,folder)
    s['content'] = json.dumps(tiles,ensure_ascii=False)
    s['sourceEdition'] = 'v2.0.0'
    s.unit_settings.system = 'METRIC'
    s.unit_settings.length_unit = 'METERS'
    s.unit_settings.scale_length = 1.
    start = 'clock_west' if year=='2017' and 'west' in tiles else 'street'
    s.camera = s.objects.get(start) or s.objects['street_eye']
    # Start free to orbit. Numpad zero switches to the chosen street image.
    s['opening_eye'] = (-50.,12.,34.) if year=='2017' else (85.,-13.,34.)
    s['opening_focus'] = (28.,-28.,7.) if year=='2017' else (164.,-43.,6.)
    s.render.resolution_x=3840
    s.render.resolution_y=round(3840/s.camera['width_height_ratio'])
    if mode!='base':
        daylight(s,year,mode)
    s.world.cycles.sampling_method = 'NONE'
    bpy.data.orphans_purge(do_local_ids=True,do_linked_ids=False,do_recursive=True)
    bpy.context.view_layer.update()
    print('Saved collections:',len(blocks),'scene objects:',len(s.objects),'libraries:',len(bpy.data.libraries))
    save(s,master)


if __name__=='__main__':
    args = sys.argv[sys.argv.index('--')+1:]
    year = args[0]
    d = args[1] if len(args)>1 else str(ROOT)
    tiles = args[2] if len(args)>2 else ''
    mode = args[3] if len(args)>3 else ('rim' if year=='2025' else 'sun')
    assemble(year,d,tiles,mode,'nopeople' not in args)

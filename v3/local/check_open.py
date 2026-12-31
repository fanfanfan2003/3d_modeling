"""MCP cold open of the delivered, relocatable pair with the saved UI enabled."""
from pathlib import Path
import json
import sys

import bpy
from mathutils import Vector


def check(root,year,cam):
    path=(root/f'jiangyin-{year}.blend').resolve()
    bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=True,use_scripts=False)
    bpy.context.view_layer.update()
    scene=bpy.context.scene
    current=scene.get('targetMonth')
    assert current==('2017-12' if year=='2017' else '2025-09')
    linked=[]
    for lib in bpy.data.libraries:
        assert lib.filepath.startswith('//'),lib.name
        p=Path(bpy.path.abspath(lib.filepath,library=lib.parent)).resolve()
        assert p.is_file() and root in p.parents,p
        assert ('2025' if year=='2017' else '2017') not in p.name,p.name
        linked.append(p.relative_to(root).as_posix())
    assert not any(o.is_missing for o in bpy.data.objects)
    assert not any(i.source=='FILE' and not i.packed_file for i in bpy.data.images)
    assert ('tiles/west-2017.blend' in linked)==(year=='2017')
    assert ('tiles/station-2025.blend' in linked)==(year=='2025')
    assert scene.camera and scene.camera.name==cam
    eye=Vector(scene['opening_eye'])
    target=Vector(scene['opening_focus'])
    sp=next(a.spaces.active for a in bpy.context.screen.areas if a.type=='VIEW_3D')
    region=sp.region_3d
    front=region.view_rotation @ Vector((0,0,-1))
    delta=(target-front*region.view_distance-eye).length
    print(year,'viewport',region.view_perspective,'shading',sp.shading.type,
          sp.shading.color_type,'eye error',delta)
    assert region.view_perspective=='PERSP' and not sp.lock_camera
    assert sp.shading.type=='SOLID' and sp.shading.color_type=='VERTEX'
    assert not sp.overlay.show_overlays
    assert (region.view_location-target).length<.001 and delta<.001
    return dict(file=path.name,month=current,blender=bpy.app.version_string,
                scene_camera=cam,screen=bpy.context.screen.name,mode=region.view_perspective,
                shading=sp.shading.type,colour=sp.shading.color_type,
                eye=list(eye),target=list(target),camera_error_m=round(delta,6),
                local_libraries=sorted(linked),scene_objects=len(scene.objects))


if __name__=='__main__':
    root,out=map(Path,sys.argv[sys.argv.index('--')+1:])
    reports=[check(root.resolve(),year,cam) for year,cam in
             (('2017','clock_west'),('2025','street'))]
    out.write_text(json.dumps(reports,ensure_ascii=False,indent=1)+'\n',
                   encoding='utf8',newline='\n')

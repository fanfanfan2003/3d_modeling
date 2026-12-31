"""Read the two complete elevations and probe all shop entrances via MCP.

Usage from the root after running check_geometry.py in the source environment:
    python v3/mcp/client.py v3/research/south/readback.py old_models new_models out.json
old_models holds copies with the same comparison cameras added by comparison_rig.
"""
import json
from math import cos,sin
from pathlib import Path
import sys
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree


def entrances(s,controls):
    """Step centre heights, open leaves and centreline at five torso heights."""
    results=[]
    graph=bpy.context.evaluated_depsgraph_get()
    assert not [o.name for o in s.objects if any(o.name.startswith(c['block']) for c in controls)]
    for ctrl in controls:
        x,y,a=ctrl['position']
        across=Vector((cos(a),sin(a),0))
        inside=Vector((-sin(a),cos(a),0))
        up=Vector((0,0,1))
        left=-ctrl['length_m']/2
        for width in ctrl['bays_m']:
            mid=Vector((x,y,0))+across*(left+width/2)
            left+=width
            key=' · %02d · '%(len(results)+1)
            glass,=[o for o in s.objects if o.name.startswith('S3 · 南侧')
                    and key in o.name and '分格玻璃' in o.name]
            assert glass.matrix_world.is_identity
            tree=BVHTree.FromObject(glass,graph)
            narrow=[]
            for z in (1.14,1.6,2.15):
                widths=[]
                for j in range(-62,51):
                    p=mid+inside*(j*.01)+up*z
                    d=[tree.ray_cast(p,across*sign,1.22)[3] for sign in (-1,1)]
                    if None not in d:
                        widths.append((sum(d),j*.01))
                gap,v=min(widths)
                assert gap>1.01
                narrow.append([z,round(gap,4),round(v,3)])
            # Include surrounding assets and people in the following rays.
            levels=[]
            for v,expected in [(-1.81,.030),(-1.226,.155),(-.892,.28),(-.471,.405),
                               (.094,.405),(.365,.417),(.811,.413)]:
                hit,p,_,_,o,_=s.ray_cast(graph,mid+inside*v+up*1.5,-up,distance=1.9)
                assert hit
                # Test off-centre as well. A centreline can coincide with a
                # joint in an even number of paving slabs.
                side=[]
                for offset in (-.123,.166):
                    ok,q,_,_,obj,_=s.ray_cast(graph,mid+inside*v+across*offset+up*1.5,-up,distance=1.9)
                    assert ok
                    side.append(round(q.z,4))
                levels.append([v,round(p.z,4),expected,o.name,side])
                assert max(abs(actual-expected) for actual in (p.z,*side))<.0036,(key,v,levels[-1])
            hits=[]
            for u in (-.30,0,.30):
                for z in (.57,.815,1.22,1.65,2.259):
                    hit,p,_,_,o,_=s.ray_cast(graph,mid+across*u+up*z-inside*1.51,
                                              inside,distance=3.38)
                    if hit:hits.append([u,z,o.name])
            assert not hits,(key,hits)
            results.append(dict(object=glass.name,width_m=width,open_width_by_z_m=narrow,
                                ground_v_z_target_m=levels,centre_strip_hits=hits))
    return results


def camera_matrices(s,names):
    data={}
    for name in names:
        o=s.objects[name]
        data[name]=[list(row) for row in o.matrix_world]+[[o.data.lens,o.data.sensor_width,
                                                          o['width_height_ratio']]]
    return data


def street(s):
    """Trace layers of the dark patch in v3.1.0 at normalised raster positions."""
    cam=s.objects['street']
    s.render.resolution_x,s.render.resolution_y=3840,2400
    tr,br,bl,tl=cam.data.view_frame(scene=s)
    graph=bpy.context.evaluated_depsgraph_get()
    rows=[]
    for u,v in [(619,1322),(607,1230),(547,1325),(555,1260)]:
        d=cam.matrix_world.to_quaternion()@(tl+(u/3840)*(tr-tl)+(v/2400)*(bl-tl)).normalized()
        p=cam.matrix_world.translation.copy()
        hits=[]
        for i in range(4):
            hit,pt,_,idx,obj,_=s.ray_cast(graph,p,d,distance=250)
            if not hit: break
            p=pt+d*.001
            material=obj.material_slots[obj.data.polygons[idx].material_index].name
            hits.append([obj.name,material,*[round(x,5) for x in pt]])
        rows.append(dict(pixel=[u,v],layers=hits))
    return rows


def main(before,after,output):
    checks=json.loads(Path('work/south-check.json').read_text(encoding='utf8'))
    out=[]
    for cfg in checks:
        y=cfg['year']
        data={'year':y}
        for key,folder in [('before',before),('after',after)]:
            path=Path(folder)/('jiangyin-'+y+'.blend')
            bpy.ops.wm.open_mainfile(filepath=str(path.resolve()),load_ui=False)
            bpy.context.view_layer.update()
            s=bpy.context.scene
            names=['south_west','south_entry','south_east','south_middle','street']
            cam=camera_matrices(s,names)
            data[key+'_north']=street(s)
            if key=='before':
                old=cam
            else:
                diff=max(abs(u-v) for name in names for r,t in zip(old[name],cam[name])
                         for u,v in zip(r,t))
                print(y,'camera matrix, lens, aspect and sensor max delta',diff)
                assert diff<.00002
                data.update(cameras=cam,camera_max_abs_difference=diff,
                            doorways=entrances(s,cfg['controls']))
        out.append(data)
    Path(output).write_text(json.dumps(out,ensure_ascii=False,indent=1)+'\n',encoding='utf8',newline='\n')


if __name__=='__main__':
    main(*sys.argv[sys.argv.index('--')+1:])

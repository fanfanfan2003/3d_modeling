"""West gateway check on the loaded master. Invoke exclusively via Blender MCP."""
import csv
import json
from math import hypot,cos,sin,pi,atan2,radians
from pathlib import Path
import sys

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import numpy as np


def inspect(path):
    bpy.ops.wm.open_mainfile(filepath=str(Path(path).resolve()),load_ui=False)
    bpy.context.view_layer.update()
    graph=bpy.context.evaluated_depsgraph_get()
    scene=bpy.context.scene
    cam=scene.objects['clock_west']
    assert abs(cam.data.lens-29.167)<1e-4
    scene.render.resolution_x=1240
    scene.render.resolution_y=930
    def project(x,y,z):
        p=world_to_camera_view(scene,cam,Vector((x,y,z)))
        return [round(1240*p.x,2),round(930*(1-p.y),2)]
    west={o.name:o for o in scene.objects if o.name.startswith('W3 ·')}
    ground=[o for o in scene.objects if o.type=='MESH' and
            (o.name.startswith('D3 · 道路') or '西南侧铺装' in o.name or
             (o.library and o.library.name.startswith('paving-')))]
    assert all(o.matrix_world.is_identity for o in [*ground,*west.values()])
    trees={o.name:BVHTree.FromObject(o,graph) for o in ground}
    def surface(x,y):
        hits=[]
        for label,tree in trees.items():
            p=tree.ray_cast(Vector((x,y,.20)),Vector((0,0,-1)),.5)[0]
            if p is not None:
                hits.append((round(p.z,5),label))
        if not hits:return None,None
        return max(hits)
    def verts(keyword):
        o,=[v for k,v in west.items() if keyword in k]
        coords=np.empty(3*len(o.data.vertices),dtype='f')
        o.data.vertices.foreach_get('co',coords)
        return coords.reshape(-1,3).astype(float)
    data=dict(model=path.name,frame=[1240,930],west=sorted(west),checks=[])
    def coordinates(obj):
        pts=np.empty(len(obj.data.vertices)*3,'f')
        obj.data.vertices.foreach_get('co',pts)
        assert obj.matrix_world.is_identity
        return pts.reshape(-1,3).astype(float)
    # Separate the two brass hour and minute spear tips on the actual side
    # face using their different extrusion depths. Read angles from the mesh.
    dial,=[o for o in scene.objects if '四面罗马字钟盘' in o.name]
    raw=coordinates(dial)
    a=radians(166.435)+pi/2
    local=raw-np.array([65.23,-89.75,52.42])
    u=local@np.array([cos(a),sin(a),0])
    v=local@np.array([-sin(a),cos(a),0])+6.319
    dial_info=[]
    for layer in [-.242,-.307]:
        mask=(np.abs(np.abs(v-layer)-.0185)<.00003)&(np.abs(u)<2.14)&(np.abs(local[:,2])<2.14)
        idx=np.where(mask)[0]
        assert len(idx),layer
        j=idx[np.argmax(np.hypot(u[idx],local[idx,2]))]
        dial_info.append(dict(plane_m=layer,length_m=round(float(hypot(u[j],local[j,2])),5),
                              angle_from_top_rad=round(atan2(u[j],local[j,2]),5),
                              tip_px=project(*raw[j])))
    data['side_hands']=dial_info
    if '2025' in path.name:
        assert not west and 'west_walk' not in str([c.get('paths','') for c in bpy.data.collections])
        return data
    assert len(west)>=23 and not scene.objects.get('20 · 百乐城')
    bicycles={k:o for k,o in west.items() if k.startswith('W3 · 两轮')}
    assert len(bicycles)==6
    cycle_checks={}
    others={k:BVHTree.FromObject(o,graph) for k,o in west.items()
            if any(tag in k for tag in ('竖三色','步行街标牌','矮绿篱'))}
    others.update({o.name:BVHTree.FromObject(o,graph) for o in scene.objects
                   if o.name.startswith('T3 · 2017 · ') and '外围车流' not in o.name})
    for name,o in bicycles.items():
        pts=coordinates(o)
        low=pts[pts[:,2]<pts[:,2].min()+.001]
        # Separate the tyres from the centre stand on the longitudinal axis.
        cloud=low[:,:2]-low[:,:2].mean(axis=0)
        d=cloud@np.linalg.svd(cloud,full_matrices=False)[2][0]
        gaps=[]
        for q in [low[d<d.min()+.1],low[d>d.max()-.1]]:
            x,y,z=q[np.argmin(q[:,2])]
            top,label=surface(x,y)
            assert top is not None,name
            gaps.append(dict(point_m=[round(float(c),5) for c in (x,y,z)],
                             gap_mm=round(float(z-top)*1000,3),surface=label))
        mesh=BVHTree.FromObject(o,graph)
        overlap=[key for key,b in others.items() if mesh.overlap(b)]
        cycle_checks[name]=dict(ground=gaps,overlap=overlap)
        others[name]=mesh
    data['cycles']=cycle_checks
    block,=[o for k,o in west.items() if '保留控制地块' in k]
    roof=coordinates(block)
    data['retail_extents_m']=[round(float(q),4) for q in np.ptp(roof,axis=0)]
    display,=[o for k,o in west.items() if '电子屏框' in k]
    v=coordinates(display)-np.array([25.,-56.,0])
    a=pi-.335
    axis=np.array([cos(a),sin(a),0])
    off=np.array([-sin(a),cos(a),0])
    pixels=v[np.abs(v@off+1.263)<.00002]
    assert len(pixels)>15000
    data['electronic_display']=dict(grid_points=len(pixels),
             width_m=round(float(np.ptp(pixels@axis)),4),
             height_m=round(float(np.ptp(pixels[:,2])),4))
    # Check for unintended contact between new branches and foreground props.
    obstacles={name:BVHTree.FromObject(o,graph) for name,o in west.items()
               if any(t in name for t in ('墙板与铝窗','背侧推演','双旗锥灯','标牌','双面灯箱'))}
    collisions=[]
    link_checks=[]
    for name,o in west.items():
        if '西口冬冠' not in name:continue
        which=name.split(' · ')[2]
        tree=BVHTree.FromObject(o,graph)
        for key,other in obstacles.items():
            hits=tree.overlap(other)
            if hits:collisions.append([name,key,len(hits)])
        if '枝干' in name:
            key='square camphor' if which=='樟王' else which
            obj,=[v for v in scene.objects if v.get('plantingKey')==key and '枝干' in v.name]
            tmp=obj.evaluated_get(graph).to_mesh()
            try:
                tmp.transform(obj.matrix_world)
                original=BVHTree.FromPolygons([v.co[:] for v in tmp.vertices],
                           [p.vertices[:] for p in tmp.polygons],all_triangles=True)
                first=tree.overlap(original)
                assert first,which
                link_checks.append(dict(site=key,branch_faces_crossing_original=len(first)))
            finally:
                obj.evaluated_get(graph).to_mesh_clear()
    data.update(contacts=collisions,branch_links=link_checks)
    assert len(link_checks)==5
    print('crown collisions',collisions)
    with Path('v3/research/street/west-2017.csv').open(encoding='utf-8-sig') as fp:
        ref={r[0]:r[1:] for r in list(csv.reader(fp))[1:]}
    a,b=(17.321,-1.110),(16.535,-9.595)
    ex=(np.array(b)-np.array(a))/hypot(a[0]-b[0],a[1]-b[1])
    ey=np.array([-ex[1],ex[0]])
    body=verts('墙板与铝窗')
    base=body[body[:,2]<body[:,2].min()+.0005]
    footprint=base[:,:2]
    data['base_m']=[round(float(np.ptp(footprint@u)),4) for u in [ex,ey]]
    data['max_height_m']=round(float(np.ptp(body[:,2])),4)
    flags=verts('两盏双旗锥灯')
    fence=verts('菱格护栏')
    coords=[('宣传站西北角',*a,body),('宣传站西南角',*b,body),
            ('双旗灯杆甲',15.599,-4.141,flags),('双旗灯杆乙',5.624,-10.802,flags),
            ('护栏广告左',5.292,-5.47,fence),('护栏广告右',4.890,-8.137,fence),
            ('栏杆1',5.772,-.166,fence),('栏杆2',5.596,-2.793,fence),
            ('栏杆5',4.825,-10.922,fence),('栏杆6',4.766,-13.345,fence),
            ('双旗灯杆丙',16.16,-28.347,verts('第三盏双旗锥灯')),
            ('双面灯箱',9.697,-31.243,verts('双面灯箱')),
            ('步行街标牌',2.571,-29.786,verts('步行街标牌')),
            ('信号灯',2.964,-31.768,verts('竖三色信号灯'))]
    for name,x,y,v in coords:
        points=v[np.linalg.norm(v[:,:2]-np.array([x,y]),axis=1)<.21]
        # The tabulated upper edge refers to the box, below its small sensor.
        if name=='双面灯箱':
            points=points[points[:,2]<6.04]
        low,high=float(points[:,2].min()),float(points[:,2].max())
        z,label=surface(x,y)
        item=dict(name=name,xy_m=[x,y],base_z_m=round(low,4),top_z_m=round(high,4),
                  surface=label,gap_mm=None if z is None else round(1000*(low-z),2),
                  base_px=project(x,y,low),top_px=project(x,y,high))
        if name in ref:
            u,bot,top=[float(q) for q in ref[name][:3]]
            item.update(source=[u,bot,top],top_vertical_error_px=round(item['top_px'][1]-top,3),base_error_px=round(hypot(item['base_px'][0]-u,
                       item['base_px'][1]-bot),3),top_error_px=round(hypot(item['top_px'][0]-u,
                       item['top_px'][1]-top),3))
        data['checks'].append(item)
    print('west',data['base_m'],data['max_height_m'],[(q['name'],q['gap_mm']) for q in data['checks']])
    return data


def main(models,out):
    result=[inspect(Path(models)/f'jiangyin-{y}.blend') for y in ('2017','2025')]
    Path(out).write_text(json.dumps(result,ensure_ascii=False,indent=1)+'\n',
                         encoding='utf8',newline='\n')


if __name__=='__main__':
    main(*sys.argv[sys.argv.index('--')+1:])

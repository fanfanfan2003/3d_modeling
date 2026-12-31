"""MCP measurement of the four well mouths, west camera and east rafter ends."""
import json
from math import pi, sin, cos, tau
from pathlib import Path
import sys

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import numpy as np

CENTER = Vector((191.,-14.,0))
W_HEAD = [1518,1562,1611,1656,1704,1748,1797,1843,1888,1936,1981,2027,2073]
W_TIP = [1481,1531,1581,1632,1683,1736,1788,1839,1890,1939,1987,2031,2077]


def parts(obj):
    m = obj.data
    links = [[] for v in m.vertices]
    for e in m.edges:
        i,j = e.vertices
        links[i].append(j)
        links[j].append(i)
    seen = set()
    for i in range(len(links)):
        if i in seen:
            continue
        ids = [i]
        seen.add(i)
        for v in ids:
            for j in links[v]:
                if j not in seen:
                    seen.add(j)
                    ids.append(j)
        if len(ids) in (40,48):
            yield np.array([tuple(m.vertices[j].co - CENTER) for j in sorted(ids)])


def inspect(path):
    bpy.ops.wm.open_mainfile(filepath=str(path.resolve()),load_ui=False)
    s = bpy.context.scene
    bpy.context.view_layer.update()
    deps = bpy.context.evaluated_depsgraph_get()
    cam = s.objects['fudi_spring']
    s.render.resolution_x,s.render.resolution_y = 3568,2368
    assert abs(cam.data.lens-24)<1e-4 and abs(cam.data.sensor_width-36)<1e-4
    def project(p):
        q = world_to_camera_view(s,cam,CENTER+Vector(p))
        return [round(3568*q.x,3), round(2368*(1-q.y),3)]
    def group(token):
        o, = [o for o in s.objects if o.type=='MESH' and 'F3 · 古泉 · '+token in o.name]
        assert o.matrix_world.is_identity
        return o

    rafters = []
    for v in parts(group('折廊与照明')):
        a,b = np.split(v,2)
        p,q = a.mean(0),b.mean(0)
        if (abs(p[0]-6.025)<1e-4 and abs(p[2]-4.264)<1e-4 and
                abs(q[0]-4.675)<1e-4 and abs(q[2]-3.215)<1e-4):
            rafters.append(dict(head_px=project(p),tip_px=project(q),
                diameter_mm=round(2000*float(np.linalg.norm(a-p,axis=1).mean()),2),
                length_m=round(float(np.linalg.norm(p-q)),4)))
    rafters.sort(key=lambda r:r['head_px'][0])
    assert len(rafters)==13, len(rafters)
    errors = {}
    for k,ref in [('head',W_HEAD),('tip',W_TIP)]:
        diff = [abs(v[k+'_px'][0]-px) for v,px in zip(rafters,ref)]
        errors[k+'_abs_x_px'] = [round(float(np.mean(diff)),3), round(max(diff),3)]
    def bvh(token):
        return BVHTree.FromObject(group(token),deps)
    posts = group('廊柱与鼓础')
    coords=np.empty(len(posts.data.vertices)*3,dtype='f')
    posts.data.vertices.foreach_get('co',coords)
    coords=coords.reshape(-1,3).astype(float)-np.array(tuple(CENTER))
    columns=[]
    for tag,sign,u,v in [('left',1,735,1458),('right',-1,2826,1464)]:
        ring=coords[(abs(coords[:,2]-.541)<.00001)&(coords[:,0]>1.36)&
                    (coords[:,0]<2.65)&(sign*coords[:,1]>3.62)&(sign*coords[:,1]<4.49)]
        assert len(ring)>=32, len(ring)
        centre=ring.mean(0)
        px=project(centre)
        columns.append(dict(side=tag,base_m=np.round(centre,5).tolist(),sample_vertices=len(ring),
                            W=[u,v],px=px,fit_error_px=round(float(np.hypot(px[0]-u,px[1]-v)),3)))
    shade = bvh('灯罩钣金')
    pole = bvh('单臂灯')
    result = []
    center = CENTER+Vector((-1.236,1.009,3.11))
    for i in range(10):
        a = i*tau/10+.079
        u = Vector((sin(a),-cos(a),0))
        row = []
        for h in (.165,.176,.2165,.257,.269):
            start = center+.21*u+Vector((0,0,h))
            hits = []
            for tree in (shade,pole):
                loc,_,_,dist = tree.ray_cast(start,-u,.105)
                if loc is not None:
                    hits.append(dist)
            row.append(round(1000*(.21-min(hits)),2) if hits else None)
        result.append(row)
    wells = []
    rim = bvh('四眼石栏')
    for side,(x,y) in zip(['W','N','E','S'],[(-.9,0),(0,.9),(.9,0),(0,-.9)]):
        p = CENTER+Vector((x,y,.361))
        spans,heights = [],[]
        for i in range(64):
            t = pi*(i+.5)/64
            u = Vector((cos(t),sin(t),0))
            widths = [rim.ray_cast(p,d,.49)[3] for d in (u,-u)]
            assert None not in widths,(side,i,p,widths)
            spans.append(sum(widths))
            for d in (u,-u):
                top = rim.ray_cast(p+d*.314+Vector((0,0,.46)),Vector((0,0,-1)),.70)[0]
                if top is not None:
                    heights.append(top.z)
        hit = rim.ray_cast(p,Vector((0,0,-1)),1)[0]
        def stats(x):
            return [round(float(m(x)),4) for m in (np.min,np.median,np.max)]
        wells.append(dict(mouth=side,xy_metres=[x,y],inside_diameter_m_at_z361=stats(spans),
                          sampled_lip_z_m=stats(heights),samples=len(heights),
                          water_proxy_z_m=round(hit.z,4)))
    print(path.name,errors,'lamp',result[0], 'well W', wells[0])
    return dict(master=path.name,frame_px=[3568,2368],lens_mm=float(cam.data.lens),
                west_camera_world=[list(r) for r in cam.matrix_world],
                rafters=rafters,inner_posts=columns,mean_and_max_horizontal_error=errors,
                lamp_radius_mm_at_heights_165_176_216p5_257_269=result,well_min_median_max=wells)


def main(folder,out):
    reports = [inspect(Path(folder)/f'jiangyin-{y}.blend') for y in [2017,2025]]
    Path(out).write_text(json.dumps(reports,ensure_ascii=False,indent=1)+'\n',
                         encoding='utf8',newline='\n')


if __name__=='__main__':
    main(*sys.argv[sys.argv.index('--')+1:])

"""Instance full branches and individual foliar sprays in Blender. Lightweight GLB keeps crown proxies."""
from math import sin,cos,pi,tau
from random import Random
import bpy
import numpy as np
from mathutils import Vector

def plant_mesh(kind,idx,mat):
    rng=Random(16641+idx)
    pine=kind=='pine'
    rr=rng.uniform
    vertices=[];faces=[];colors=[]
    def polygon(points,c):
        start=len(vertices)
        vertices.extend(points)
        faces.append(range(start,start+len(points)))
        colors.extend([c]*len(points))
    def branch(a,b,r1,r2,c):
        d=(b-a).normalized()
        u=d.orthogonal().normalized()
        v=d.cross(u)
        q=[u*cos(j*tau/6)+v*sin(j*tau/6) for j in range(6)]
        for j in range(6):
            polygon((a+q[j-1]*r1,a+q[j]*r1,b+q[j]*r2,b+q[j-1]*r2),c)
    # A tree is modelled at 10 m and scaled on instancing.
    bark=(.118,.074,.044,1)
    origin=Vector((0,0,0));fork=Vector((.05,-.08,rr(2.75,3.52)))
    branch(origin,fork,.212,.147,bark)
    branch(fork,Vector((0,0,8.88)),.158,.025,bark)
    leaf_base=[(.054,.127,.025),(.112,.187,.037),(.029,.107,.044),(.163,.209,.038),(.066,.149,.054)][idx%5]
    if pine:leaf_base=(.03,.086,.048)
    L=30 if pine else 22
    for i in range(L):
        a=i*2.399+rr(-.44,.44)
        t=(i+.2)/L
        radius=(2.24*(1-t)**.66 if pine else 2.94*(1-t*t)**.49)*rr(.76,1.07)
        z=(3.6 if pine else 4.5)+t*(5.4 if pine else 4.33)
        start=Vector((.05,-.08,z-.39)) if pine else fork+Vector((0,0,t*2.9))
        radial=Vector((cos(a),sin(a),0));side=Vector((-sin(a),cos(a),0))
        elbow=start*.5+Vector((0,0,z*.53))+radial*radius*.47+side*rr(-.26,.26)
        outer=Vector((0,0,z))+radial*radius
        branch(start,elbow,.085 if not pine else .048,.055,bark)
        branch(elbow,outer,.056,.013,bark)
        for j in range(6):
            mid=elbow.lerp(outer,rr(.23,.97))
            tip=mid+side*rr(-1,1)+radial*rr(-.1,.53)+Vector((0,0,rr(.22,1.04)))
            if pine:tip.z-=.49
            branch(mid,tip,.026,.006,bark)
            for k in range(6):
                joint=mid.lerp(tip,rr(.39,.86))
                cluster=tip+Vector((rr(-.62,.62),rr(-.62,.62),rr(-.23,.48)))
                branch(joint,cluster,.011,.0025,bark)
                for m in range(16):
                    theta=tau*rng.random()
                    vec=Vector((cos(theta),sin(theta),rr(-.71,.85)))
                    pt=cluster+vec*rr(.06,.494)
                    size=rr(.078,.193)
                    across=Vector((-vec.y,vec.x,rr(-.75,.75)))*size*.52
                    v=vec*size
                    brightness=rr(.51,1.58)*(.64+pt.z*.053)
                    c=tuple(f*brightness for f in leaf_base)+(1,)
                    polygon((pt-v,pt+across,pt+v,pt-across),c)
                    if m%3==0:
                        n=vec.cross(across)
                        polygon((pt-v*1.23,pt-n,pt+v*1.02,pt+n),c)
    mesh=bpy.data.meshes.new(f'{kind}.{idx}');mesh.from_pydata(vertices,[],faces)
    attribute=mesh.color_attributes.new(name='Color',type='BYTE_COLOR',domain='POINT')
    attribute.data.foreach_set('color',np.asarray(colors,dtype='f').ravel())
    mesh.materials.append(mat);mesh.update()
    return mesh

def canopies(coords):
    proxy=bpy.data.objects.get('植被 · 交换模型树冠')
    if not proxy:return
    proxy.hide_render=True;proxy.hide_viewport=True
    col=bpy.data.collections.new('实景细化 · 树冠实例')
    bpy.context.scene.collection.children.link(col)
    mat=bpy.data.materials.new('叶片与枝干')
    mat.use_nodes=True
    n=mat.node_tree.nodes;link=mat.node_tree.links.new
    bs=n.get('Principled BSDF');color=n.new('ShaderNodeVertexColor')
    color.layer_name='Color';color.location=(-260,10)
    link(color.outputs['Color'],bs.inputs['Base Color']);bs.inputs['Roughness'].default_value=.79
    cache={}
    for i,(x,y,z,h,kind,a,seed) in enumerate(coords):
        phase=round(x*37+y*71)
        key=('pine',6) if kind=='pine' else ('broadleaf',phase%5)
        if key not in cache:cache[key]=plant_mesh(*key,mat)
        ob=bpy.data.objects.new(f'树木 {i:03d}',cache[key])
        ob.location=(x,y,z)
        ob.rotation_euler.z=a+phase*2.976
        k=h/10
        r=k*(1.13 if kind=='park' else .89 if kind=='street' else 1.)
        ob.scale=(r,r,k)
        col.objects.link(ob)

"""Blender collection instances preserve the full face, nails, skin and hair."""
import json
import bpy
from pathlib import Path
from mathutils import Vector
from look import camera


def populate(s,year,folder):
    from district_scene import collection
    sites=json.loads(Path(f'v3/data/people-{year}.json').read_text(encoding='utf-8'))
    official=Path('v3/model')
    coll=bpy.data.collections.new('人行空间 · '+year)
    s.collection.children.link(coll)
    masters={}
    n=0
    for i,site in enumerate(sites):
        key=site['person']
        actor=folder/'people'/(key+'.blend')
        if not actor.exists():
            actor=official/'people'/(key+'.blend')
        if not actor.exists() and folder!=official:
            continue
        if key not in masters:
            masters[key]=collection(actor,'行人 · '+key)
        target=masters[key]
        o=bpy.data.objects.new('步行 %03d · '%i+key+' · '+site['location'],None)
        coll.objects.link(o)
        o.instance_type='COLLECTION'
        o.instance_collection=target
        o.empty_display_size=.11
        o.location=site['position']
        o.rotation_euler.z=site['yaw']
        o['description']=target['character']
        n+=1
    bpy.context.view_layer.update()
    coll['placements']=n
    print('Street actors',len(masters),'sites',n)
    for name,point,target,lens,ratio in [
        ('street_portrait',(124.716,-41.471,1.607),(135.45,-44.44,1.333),61,1.5),
        ('street_follow',(127.292,-43.337,1.613),(140.54,-45.41,1.509),41,1.5)]:
        camera(s.collection,name,point,target,lens,ratio,True,7.1)

"""Place the same evaluated data-block at multiple georeferenced tree origins."""
import bpy
from math import tau
from random import Random
from collections import defaultdict


def populate(coll,sites):
    stock = defaultdict(list)
    heights = defaultdict(float)
    for obj in list(coll.objects):
        kind = obj.name.split(' · ')[0]
        stock[kind].append(obj)
        heights[kind] = max(heights[kind],max(p[2] for p in obj.bound_box))
    for j,(x,y,z,h,family,angle,seed) in enumerate(sites):
        rng = Random(seed)
        road = family=='street' and abs(z-.030)<.00001
        if seed=='square camphor':
            kind = '樟王'
        elif family=='pine':
            kind = '松柏'
        elif road:
            kind = '行道甲' if int(seed)%2==1 else '行道乙'
        elif family=='street' or (155<x<226 and -36<y<8):
            kind = rng.choice(['公园甲','公园乙'])
        else:
            kind = rng.choice(['公园甲','公园乙','落叶'])
        rot = angle+rng.uniform(0,tau)
        assert heights[kind]>1., (kind,heights[kind])
        ratio = h/heights[kind]
        density = .945 if family!='street' or h<10 else .839
        sx = ratio*rng.uniform(.912,1.006)*density
        sy = ratio*rng.uniform(.894,1.097)*density
        for source in stock[kind]:
            obj = bpy.data.objects.new('植株 %03d · '%j+source.name,source.data)
            coll.objects.link(obj)
            obj.location = (x,y,z)
            obj.scale = (sx,sy,ratio)
            obj.rotation_euler.z = rot
            obj['plantingKey'] = seed
            obj['height_m'] = h
    for group in stock.values():
        for source in group:
            bpy.data.objects.remove(source,do_unlink=True)
    coll['tree_count'] = len(sites)
    print(len(sites),'tree sites',len(stock),'source families')

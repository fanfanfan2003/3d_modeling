"""Keep lightweight GLB foliage and retain transforms for the Blender crown instances."""
import json,math
import trees
instances=[]
def record():
    old=trees.tree
    def tracked(g,idx,h=9,kind='street'):
        name=next(name for name,v in g.groups.items() if v[0] is g.v)
        x,y,z,c,s=g.t
        instances.append([x,y,z,h,kind,math.atan2(s,c),str(idx)])
        g.group('植被 · 交换模型树冠')
        old(g,idx,h,kind)
        g.group(name)
    trees.tree=tracked

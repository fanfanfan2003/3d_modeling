"""The Guangji bronze group, dated to the October 2016 reference frames.
Coordinates and uncertainties are documented under v3/research/sculpture.
"""
from sculpture_rig import Cast
from sculpture_cloth import garments
from sculpture_casting import locks, scene_objects
from sculpture_poses import POSES

def figures(g,h):
    for d in POSES:
        with g.at(0,0,0 if d.label=='挑夫' else h-.136):
            g.group(f'F3 · 古泉 · {d.label} · 圆雕')
            c=Cast(d)
            c.finish(g)
            garments(g,c)
            locks(g,c)
    scene_objects(g)

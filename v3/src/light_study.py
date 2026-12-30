"""Render a fixed view with unchanged geometry, lens, sampling and camera position."""
import bpy
import sys
from pathlib import Path
from daylight import daylight
from walkthrough import passes, shoot


def run(args):
    path,dest,view,width,spp,*modes=args
    bpy.ops.wm.open_mainfile(filepath=str(Path(path).resolve()),load_ui=False)
    s=bpy.context.scene
    passes(s)
    s.camera=s.objects[view]
    s.render.resolution_x=int(width)
    s.render.resolution_y=round(int(width)/s.camera['width_height_ratio'])
    s.cycles.samples=int(spp)
    world=s.world
    year=s['targetMonth'][:4]
    for mode in modes:
        s.world=world.copy()
        daylight(s,year,mode)
        shoot(s,Path(dest),view+'-'+mode)


if __name__=='__main__':
    run(sys.argv[sys.argv.index('--')+1:])

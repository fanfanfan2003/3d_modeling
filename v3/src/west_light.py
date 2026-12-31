"""Directional cloud cover for the E17 study. No scene objects are added."""
import bpy
from math import radians,cos,sin
from mathutils import Vector
from daylight import solar
from finishes import Nodes


def winter_sky(scene):
    if scene.get('targetMonth')!='2017-12':
        raise ValueError('E17 is a December 2017 reference')
    h,a=solar(12,16,13+50/60+9/3600,2017)
    sun=next(o for o in scene.objects if o.type=='LIGHT' and o.data.type=='SUN')
    elevation,bearing=radians(h),radians(a)
    axis=Vector((cos(elevation)*sin(bearing),cos(elevation)*cos(bearing),sin(elevation)))
    sun.rotation_euler=(-axis).to_track_quat('-Z','Y').to_euler()
    sun.data.energy=3.84
    sun.data.angle=.091
    sun.data.color=(1.,.859,.697)
    scene.world=bpy.data.worlds.new('人民路 · E17 冬季西口')
    scene.world.use_nodes=True
    scene.world.cycles.sampling_method='NONE'
    tree=scene.world.node_tree
    t=Nodes(tree)
    bg=tree.nodes.get('Background')
    normal=t.make('TexCoord',-2400,160).outputs['Normal']
    n=t.make('SeparateXYZ',-2220,190)
    t.link(normal,n.inputs[0])
    up=t.remap(n.outputs[2],-.045,-.596,0,1,-1970,287)
    south=t.remap(n.outputs[1],-.032,.922,0,1,-1965,-61)
    blue=t.mix(up,(1.619,1.711,1.98,1),(.238,.329,.534,1),-1617,293)
    pale=t.mix(up,(3.28,3.115,2.889,1),(.78,.885,1.269,1),-1580,81)
    mild=t.mix(south,blue,pale,-1350,216)
    shoulder=t.remap(n.outputs[1],.508,.801,0,1,-1970,-244)
    haze=t.mix(shoulder,mild,(2.82,2.61,2.252,1.),-1161,318)
    warp=t.make('VectorMath',-2035,-504,operation='MULTIPLY')
    t.link(normal,warp.inputs[0])
    warp.inputs[1].default_value=(4.63,4.94,12.67)
    density=t.noise(warp.outputs[0],1.134,-1760,-588,6.73,.167)
    coverage=t.remap(density,.502,.719,0,.915,-1460,-565)
    band=t.remap(n.outputs[2],-.218,-.556,1.,.049,-1420,-342)
    fraction=t.make('Math',-1205,-370,operation='MULTIPLY')
    t.link(coverage,fraction.inputs[0])
    t.link(band,fraction.inputs[1])
    sky=t.mix(fraction.outputs[0],haze,(3.181,2.947,2.756,1.),-1024,82)
    # The cloud gradient continues on specular reflections. Use a dimmer
    # diffuse hemisphere independent of the strength of the visible sky.
    body=t.mix(up,(1.13,1.235,1.456,1),(.492,.575,.719,1),-968,-178)
    ray=t.make('LightPath',-943,717)
    eye=t.make('Math',-681,493,operation='MAXIMUM')
    t.link(ray.outputs['Is Camera Ray'],eye.inputs[0])
    t.link(ray.outputs['Is Glossy Ray'],eye.inputs[1])
    t.link(t.mix(eye.outputs[0],body,sky,-441,211),bg.inputs[0])
    bg.inputs[1].default_value=1.067
    print('E17 solar',h,a)
    return dict(altitude=h,azimuth=a,energy=sun.data.energy,angle=sun.data.angle)

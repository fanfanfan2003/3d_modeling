"""Metric sunlight and analytic sky for matched views. Angles in geographic ENU."""
from math import radians,degrees,sin,cos,pi,tau,asin,atan2,tan
from datetime import date
from mathutils import Vector
from finishes import Nodes


def solar(month,day,hour,year):
    # NOAA fractional-year approximation. Local clock is UTC+08:00.
    jd = date(year,month,day).timetuple().tm_yday
    b = tau/365.*(jd-1.+(hour-12.)/24)
    eq = 229.18*(.000075+.001868*cos(b)-.032077*sin(b)-.014615*cos(2*b)-.040849*sin(2*b))
    decl = (.006918-.399912*cos(b)+.070257*sin(b)-.006758*cos(2*b)
            +.000907*sin(2*b)-.002697*cos(3*b)+.00148*sin(3*b))
    h = radians(15*(hour-12)+120.266511-120+eq/4.)
    lat = radians(31.9082347)
    alt = asin(sin(lat)*sin(decl)+cos(lat)*cos(decl)*cos(h))
    az = pi+atan2(sin(h),cos(h)*sin(lat)-tan(decl)*cos(lat))
    return degrees(alt),degrees(az)%360.


def daylight(s,year,mode='sun'):
    old = year=='2017'
    if old:
        altitude,azimuth = 19.22,224.76
        s['sun_reference'] = 'P05 · 2017-12 · fitted'
    else:
        moment = {'noon':13.+2/60.,'rim':9.125,'afternoon':16.2}.get(mode,14.+38/60.)
        altitude,azimuth = solar(9,17,moment,2025)
        s['sun_reference'] = f'2025-09-17 {int(moment):02}:{round(moment%1*60):02} UTC+8 · illustrative'
    h,a = radians(altitude), radians(azimuth)
    axis = Vector((cos(h)*sin(a),cos(h)*cos(a),sin(h)))
    sun = next(o for o in s.objects if o.type=='LIGHT' and o.data.type=='SUN')
    sun.rotation_euler = (-axis).to_track_quat('-Z','Y').to_euler()
    sun.data.energy = 5.38 if old else 5.46
    sun.data.color = (1., .789, .593) if old else (1., .896,.766)
    sun.data.angle = .021 if old else .026
    s['solar_elevation'] = altitude
    s['solar_azimuth'] = azimuth
    s['lightstudy'] = mode
    tree = s.world.node_tree
    bg = tree.nodes.get('Background')
    ng = Nodes(tree)
    if mode=='soft':
        sun.data.energy = 2.877
        sun.data.angle = .186
    if mode=='nishita':
        sky = ng.make('TexSky', -2419,677,sky_type='NISHITA')
        sky.sun_elevation = h
        sky.sun_rotation = -a
        sky.sun_disc = False
        sky.air_density = 1.04
        sky.dust_density = 1.94
        sky.ozone_density = 1.11
        ng.link(sky.outputs[0],bg.inputs[0])
        bg.inputs[1].default_value = .196
        s.view_settings.exposure = .148
    else:
        # Camera and reflections see a high-dynamic-range sky. Diffuse bounce
        # energy is independently scaled so shadows retain the colour of the sky.
        normal = ng.make('TexCoord',-2836,-1154).outputs['Normal']
        splitter = ng.make('SeparateXYZ',-2644,-831)
        ng.link(normal,splitter.inputs[0])
        altitude = ng.remap(splitter.outputs[2],0.,-.427,0.,1.,-2377,-731)
        atmosphere = ng.mix(altitude,(1.338,1.612,2.114,1),(.122,.363,.874,1),-2139,-732)
        scatter = ng.make('VectorMath',-2588,-1253,operation='DOT_PRODUCT')
        ng.link(normal,scatter.inputs[0])
        scatter.inputs[1].default_value = -axis
        proximity = ng.remap(scatter.outputs[1],.69,1.,0.,1.,-2274,-1244)
        # Limit the warm solar aureole to the disk neighbourhood. A linear
        # mix over most of the eastern sky obscured the low-angle gradient.
        glow = ng.make('Math',-1985,-1180,operation='POWER')
        ng.link(proximity,glow.inputs[0])
        glow.inputs[1].default_value = 4.5
        haze = ng.mix(glow.outputs[0],atmosphere,(2.79,2.42,2.088,1),-1750,-729)
        # Broader and flatter cloud layers near the horizon.
        warp = ng.make('VectorMath',-2460,-1656,operation='MULTIPLY')
        ng.link(normal,warp.inputs[0])
        warp.inputs[1].default_value = (3.85,5.43,10.27)
        density = ng.noise(warp.outputs[0],.944,-2021,-1624,7.32,.175)
        cloud = ng.remap(density,.491,.657,0.,.782,-1661,-1431)
        sky = ng.mix(cloud,haze,(2.095,2.121,2.298,1),-1417,-837)
        geom = ng.make('LightPath', -1342,-1710)
        eye = ng.make('Math',-999,-1447,operation='MAXIMUM')
        ng.link(geom.outputs['Is Camera Ray'],eye.inputs[0])
        ng.link(geom.outputs['Is Glossy Ray'],eye.inputs[1])
        # Ground aluminium and plaster receive a cool hemisphere, warm sun
        # and colour bleeding from nearby surfaces, with no extra shadow lights.
        ratio = .83 if old else (.501 if mode=='soft' else .646)
        # Overhead skylight is integrated over clouds, remaining cooler
        # than the sun. Retain a direction-dependent blue occlusion fill.
        fill = ng.mix(.61,sky,(1.041,1.125,1.204,1.),-1260,-1066)
        body = ng.mix(1.,fill,(ratio,ratio,ratio,1.),-1015,-1095,'MULTIPLY')
        rays = ng.mix(eye.outputs[0],body,sky,-687,-811)
        ng.link(rays,bg.inputs[0])
        bg.inputs[1].default_value = 1.112
        s.view_settings.exposure = .016 if mode=='sun' else .142 if mode=='soft' else -.093
    s.cycles.max_bounces=6
    s.cycles.diffuse_bounces=4
    s.cycles.glossy_bounces=3
    s.cycles.transparent_max_bounces=20
    s.cycles.sample_clamp_indirect = 3.5
    print('Daylight',mode,s['solar_elevation'],s['solar_azimuth'])

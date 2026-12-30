"""Cycles skin optics, eye membranes, fibres, woven fabric and sneaker materials."""
from pathlib import Path
import os
import bpy
from finishes import Nodes

DATA = Path(os.environ.get('JIANGYIN_PEOPLE','work/v3/people'))


def rgba(color, gain=1.):
    srgb = list(bytes.fromhex(color[1:]))
    return tuple(((v/255.+.055)/1.055)**2.4*gain for v in srgb)+(1.,)


def texture(t, path, x, y, raw=False):
    im = bpy.data.images.load(str(path.resolve()), check_existing=True)
    if raw:
        im.colorspace_settings.name = 'Non-Color'
    if not im.packed_file:
        im.pack()
    node = t.make('TexImage', x,y)
    node.image = im
    return node


def skin(t, bs, color, cfg):
    # All masks are non-colour scalar data registered to the base UV.
    masks = {}
    woman = cfg['sex']=='female'
    for i, label in enumerate(('lips','eyelids','fingernails','ears','inside-mouth')):
        tex = texture(t, DATA/'mpfb2/src/mpfb/data/textures'/('mpfb_'+label+'.jpg'),-2310,1460-302*i,True)
        masks[label] = tex.outputs[0]
    coord = t.make('TexCoord',-2440,-336).outputs['Object']
    skin = t.make('VertexColor',-2040,1721,layer_name='Skin').outputs[0]
    face = t.mix(masks['lips'], skin, rgba('#bd594f' if woman else '#94584b'),-1746,1615)
    face = t.mix(masks['eyelids'], face, rgba('#b16f5f' if woman else '#955844'),-1483,1370)
    face = t.mix(masks['fingernails'],face,rgba('#e4a79c' if woman else '#c38273'),-1280,1173)
    face = t.mix(masks['ears'],face,rgba('#c47662' if woman else '#ac6b56'),-1060,902)
    face = t.mix(masks['inside-mouth'],face,rgba('#451a1a'),-843,708)
    # Chromatic mottling and capillaries. A separate fine scale modulates roughness.
    perlin = t.noise(coord, 37., -2052,-225, 4.5,.372)
    spots = t.noise(coord, 222., -2052,-623, 3.8,.02)
    blotches = t.remap(perlin,.215,.778,.76,1.18,-1726,-210)
    specks = t.remap(spots,.284,.682,.813,1.14,-1726,-564)
    face = t.mix(.794,face,blotches,-545,531,'MULTIPLY')
    face = t.mix(.62,face,specks,-296,488,'MULTIPLY')
    t.link(face,bs.inputs['Base Color'])
    glossy = t.mix(masks['lips'],.491,.325,-1125,15)
    glossy = t.mix(masks['fingernails'],glossy,.238,-911,71)
    glossy = t.mix(.45,glossy,specks,-467,101,'MULTIPLY')
    t.link(glossy,bs.inputs['Roughness'])
    pores = t.make('TexVoronoi',-1710,-1084)
    pores.inputs['Scale'].default_value = 1760
    t.link(coord,pores.inputs[0])
    pore = t.remap(pores.outputs[0],.026,.276,.17,.84,-1430,-965)
    grain = t.noise(coord, 976., -1394,-535,2.6)
    bump = t.bump(t.mix(.35,grain,pore,-1023,-534), .083, -773,-436)
    bump = t.bump(spots,.079,-517,-329,bump)
    t.link(bump, bs.inputs['Normal'])
    bs.inputs['IOR'].default_value = 1.405
    bs.inputs['Subsurface Weight'].default_value = .166
    bs.inputs['Subsurface Radius'].default_value = (1.,.411,.23)
    bs.inputs['Subsurface Scale'].default_value = .00157
    bs.inputs['Specular IOR Level'].default_value = .399
    bs.inputs['Coat Weight'].default_value = .052
    bs.inputs['Coat Roughness'].default_value = .364


def eye(t,bs,out):
    tex = texture(t,DATA/'mh/makehuman/data/eyes/materials/brown_eye.png',-762,408)
    t.link(tex.outputs['Color'],bs.inputs['Base Color'])
    bs.inputs['Roughness'].default_value = .36
    bs.inputs['Specular IOR Level'].default_value = .23
    bs.inputs['Coat Weight'].default_value = .12
    bs.inputs['Coat Roughness'].default_value = .104
    clear = t.make('BsdfTransparent', 104,677)
    mix = t.make('MixShader',400,418)
    t.link(tex.outputs['Alpha'],mix.inputs[0])
    film = t.make('BsdfAnisotropic', -216, 831)
    film.inputs['Color'].default_value = (.968,.992,1.,1.)
    film.inputs['Roughness'].default_value = .044
    reflection = t.make('MixShader',121,887)
    reflection.inputs[0].default_value = .028
    t.link(clear.outputs[0],reflection.inputs[1])
    t.link(film.outputs[0],reflection.inputs[2])
    t.link(reflection.outputs[0],mix.inputs[1])
    t.link(bs.outputs[0],mix.inputs[2])
    t.link(mix.outputs[0],out.inputs[0])


def make_material(kind,cfg):
    mat = bpy.data.materials.new(cfg['label'][0]+' · '+kind)
    tints = {'skin':(cfg['skin'],1.), 'top':(cfg['top'],1.), 'rib':(cfg['top'],.759),
             'bottom':(cfg['bottom'],1.),'hem':(cfg['bottom'],.637),
             'stitch':('#ae977a',1.),'eye':('#4e3223',1.),'lid':('#995447',1.),
             'hair':(cfg['hairtone'],.76),'brow':(cfg['hairtone'],.88),'beard':('#53372e',1.),
             'cap':(cfg['hairtone'],.74),'sole':('#e7e1d1',1.),'tread':('#333337',1.),
             'sock':('#eee9dd',1.),'laces':('#dfd8c9',1.),'shoe':(cfg['shoe'],1.),
             'brass':('#978468',1.),'accent':(cfg['accent'],1.),
             'lens':('#d8e4eb',1.),'silver':('#879394',1.),'shade':('#28262a',1.),'silver_dark':('#4b443e',1.)}
    tint, gain = tints[kind]
    mat.diffuse_color = color = rgba(tint,gain)
    mat.use_nodes = True
    t = Nodes(mat.node_tree)
    bs, out = t.n['Principled BSDF'], t.n['Material Output']
    bs.location=(12,302)
    out.location=(674,316)
    bs.inputs['Base Color'].default_value = color
    if kind == 'skin':
        skin(t,bs,color,cfg)
    elif kind=='lens':
        clear=t.make('BsdfTransparent',-112,588)
        clear.inputs[0].default_value=(.981,.993,.995,1.)
        layer=t.make('MixShader',386,427)
        bs.inputs['Metallic'].default_value=.99
        bs.inputs['Roughness'].default_value=.044
        fres=t.make('Fresnel',-469,761)
        fres.inputs['IOR'].default_value=1.529
        t.link(t.remap(fres.outputs[0],0.,1.,.024,.282,-158,864),layer.inputs[0])
        t.link(clear.outputs[0],layer.inputs[1])
        t.link(bs.outputs[0],layer.inputs[2])
        t.link(layer.outputs[0],out.inputs[0])
    elif kind == 'eye':
        eye(t,bs,out)
    elif kind in ('hair','brow','beard'):
        info = t.make('HairInfo',-762,322)
        dye = t.mix(info.outputs['Random'],rgba(tint,.31),rgba(tint,2.14),-373,367)
        t.link(dye,bs.inputs['Base Color'])
        bs.inputs['Roughness'].default_value = .411
        bs.inputs['Specular IOR Level'].default_value = .269
        if 'Anisotropic IOR Level' in bs.inputs:
            bs.inputs['Anisotropic IOR Level'].default_value = .33
    elif kind == 'cap':
        bs.inputs['Roughness'].default_value = .648
        bs.inputs['Specular IOR Level'].default_value = .062
        bs.inputs['Sheen Weight'].default_value = .012
        pos = t.make('TexCoord', -773,-211).outputs['Object']
        fibre = t.noise(pos,516,-526,-99,2.3)
        t.link(t.bump(fibre,.428,-231,-178),bs.inputs['Normal'])
    elif kind in ('brass','silver','silver_dark'):
        bs.inputs['Metallic'].default_value = .89
        bs.inputs['Roughness'].default_value = .235
    else:
        cloth = kind in ('top','rib','bottom','hem','sock','laces','cap','stitch')
        bs.inputs['Roughness'].default_value = .65 if cloth else .444
        bs.inputs['Sheen Weight'].default_value = .183 if cloth else .029
        p = t.make('TexCoord',-1568,-28).outputs['Object']
        detail = t.noise(p,71,-1253,425,2.7)
        fleck = t.remap(detail,.248,.722,.677,1.289,-965,343)
        col = t.mix(.673,color,fleck,-716,363,'MULTIPLY')
        grain = t.noise(p,620,-1260,-108,2.8)
        if cloth:
            warp = t.make('TexWave',-940,-382)
            warp.inputs['Scale'].default_value = 199. if kind=='rib' else 386.
            warp.bands_direction = 'X' if kind=='rib' else 'DIAGONAL'
            warp.inputs['Distortion'].default_value = 1.15
            warp.inputs['Detail'].default_value = 2.5
            t.link(p,warp.inputs['Vector'])
            grain = t.mix(.322,grain,warp.outputs['Fac'],-670,-241)
            col = t.mix(.45,col,t.remap(grain,.25,.78,.534,1.433,-437,-81),-204,365,'MULTIPLY')
        t.link(col,bs.inputs['Base Color'])
        t.link(t.bump(grain,.18 if cloth else .116,-207,-271),bs.inputs['Normal'])
    return mat

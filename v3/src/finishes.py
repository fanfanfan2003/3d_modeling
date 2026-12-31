"""Blender 4.3 stone, wood, glass, paint and metal recipes. All frequencies per metre."""
import bpy
import numpy as np


# roughness, metalness, coarsest pattern, aggregate scale, tint range, bump amplitude (mm)
RECIPES = {
    'stone':    (.69, 0, 1.7, 95, .32, .96),
    'granite':  (.56, 0, 3.4, 223, .31, .77),
    'marble':   (.26, 0, 1.2, 121, .18, .23),
    'tile':     (.46, 0, 5, 140, .22, .36),
    'plaster':  (.83, 0, .95, 151, .25, 1.2),
    'brick':    (.85, 0, 6.2, 80, .42, 1.54),
    'wood':     (.44, 0, 4, 43, .51, .53),
    'bronze':   (.37, .74, 19, 222, .3, .24),
    'bronze_polished': (.19, .82, 19, 200, .22, .12),
    'steel':    (.275, .8, 19, 300, .12, .072),
    'metal':    (.38, .51, 17, 200, .13, .12),
    'mirror':   (.073, .96, 12, 135, .03, .006),
    'paper':    (.78, 0, 38, 593, .15, .09),
    'ceramic':  (.21, 0, 3, 131, .11, .15),
    'plastic':  (.36, 0, 7, 435, .07, .056),
    'fabric':   (.75, 0, 57, 722, .27, .25),
    'leather':  (.51, 0, 47, 345, .33, .37),
    'soil':     (.88, 0, 7, 121, .67, 2.5),
    'leaf':     (.494, 0, 46, 613, .48, .16),
    'bark':     (.87, 0, 2.3, 16, .76, 4),
    'water':    (.109, .12, 1, 3.8, .17, 9.2),
    'asphalt':  (.81, 0, 1.2, 173, .47, 1.7),
    'paint':    (.52, .03, 1, 213, .174, .123),
    'concrete': (.77, 0, 1.7, 119, .37, 1.09),
    'auto':     (.205,.38,14,320,.08,.021),
    'rubber':   (.79, 0, 39, 291, .16, .187)
}


class Nodes:
    def __init__(self, tree):
        self.tree = tree
        self.n = tree.nodes
        self.link = tree.links.new

    def make(self, node, x, y, **options):
        n = self.n.new('ShaderNode'+node)
        n.location = (x, y)
        for k, v in options.items():
            setattr(n, k, v)
        return n

    def connect(self, source, socket):
        if hasattr(source, 'is_output'):
            self.link(source, socket)
        else:
            if socket.type == 'RGBA' and isinstance(source,(float,int)):
                source = (source,source,source,1.)
            socket.default_value = source

    def remap(self, source, lo, hi, a, b, x, y):
        n = self.make('MapRange', x, y)
        for i, v in enumerate((source, lo, hi, a, b)):
            self.connect(v, n.inputs[i])
        return n.outputs[0]

    def mix(self, fac, a, b, x, y, mode='MIX'):
        n = self.make('MixRGB', x, y, blend_type=mode)
        for i, v in enumerate((fac, a, b)):
            self.connect(v, n.inputs[i])
        return n.outputs[0]

    def noise(self, v, scale, x, y, detail=3, distortion=0.):
        n = self.make('TexNoise', x, y)
        self.link(v, n.inputs['Vector'])
        for k, a in [('Scale', scale), ('Detail', detail), ('Distortion', distortion)]:
            n.inputs[k].default_value = a
        return n.outputs['Fac']

    def bump(self, height, mm, x, y, normal=None):
        n = self.make('Bump', x, y)
        self.link(height, n.inputs['Height'])
        n.inputs['Strength'].default_value = .67
        n.inputs['Distance'].default_value = mm/1000.
        if normal is not None:
            self.link(normal, n.inputs['Normal'])
        return n.outputs['Normal']


def mineral_stone(t, bs, tint, polished=True):
    """Feldspar grains, mica inclusions, broken quartz and a warmer matrix.

    Object-space frequencies, so the polished kerb and upright face have
    comparable grain size even though there is no common UV projection.
    """
    pos = t.make('TexCoord',-2538,23).outputs['Object']
    macro = t.noise(pos,2.19,-2198,749,4.6,.74)
    size = 162 if polished else 118
    shards = t.make('TexVoronoi', -2201,193, feature='F1')
    t.link(pos,shards.inputs['Vector'])
    shards.inputs['Scale'].default_value = size
    rand = t.make('SeparateColor', -1911,263)
    t.link(shards.outputs['Color'],rand.inputs[0])
    crackle = t.noise(pos,size*1.73,-2196,-517,3.25,.41)
    micro = t.noise(pos,619,-2195,-956,2.67,.12)
    spread = t.mix(.54,rand.outputs[0],crackle,-1520,-63)
    mica = t.remap(spread,.17,.44,.125,1.,-1256,-71)
    quartz = t.remap(spread,.581,.788,1.,1.984,-1255,-355)
    chips = t.mix(1.,mica,quartz,-974,-116,'MULTIPLY')
    salt = t.remap(micro,.327,.646,.613,1.479,-1041,-829)
    grain = t.mix(.69,chips,salt,-710,-42,'MULTIPLY')
    body = t.mix(t.remap(macro,.228,.69,0.,1.,-1864,727),
                 (.933,.94,.966,1.),(1.232,1.376,1.423,1.),-1537,772)
    stone = t.mix(1.,body,tint,-1130,625,'MULTIPLY')
    reflectance = t.mix(1. if polished else .788,stone,grain,-412,432,'MULTIPLY')
    t.link(reflectance,bs.inputs['Base Color'])
    t.link(t.remap(spread,.226,.746,.606 if polished else .824,.358 if polished else .497,
                   -368,67),bs.inputs['Roughness'])
    n = t.bump(crackle,.168 if polished else .679,-671,-494)
    n = t.bump(micro,.063 if polished else .251,-381,-406,n)
    t.link(n,bs.inputs['Normal'])
    bs.inputs['IOR'].default_value = 1.538


def finish(kind):
    label = '澄 · '+kind
    existing = bpy.data.materials.get(label)
    if existing and not existing.library:
        return existing
    mat = bpy.data.materials.new(label)
    mat.use_nodes = True
    t = Nodes(mat.node_tree)
    bs = t.n['Principled BSDF']
    out = t.n['Material Output']
    out.location = (695, 310)
    bs.location = (70, 320)
    color = t.make('VertexColor', -970, 520, layer_name='Tint').outputs['Color']
    t.link(color, bs.inputs['Base Color'])
    if kind in ('spring_granite','bush_hammered'):
        mineral_stone(t, bs, color, kind=='spring_granite')
        return mat
    if kind=='outdoor_led':
        # Recessed diode array in a black grille, with a matte front face.
        t.link(t.mix(.058,(.002,.002,.002,1),color,-376,551),bs.inputs['Base Color'])
        bs.inputs['Specular IOR Level'].default_value=.048
        bs.inputs['Emission Strength'].default_value=.914
        bs.inputs['Roughness'].default_value=.397
        t.link(color,bs.inputs['Emission Color'])
        if hasattr(mat,'cycles'):
            mat.cycles.emission_sampling='NONE'
        return mat
    if kind in ('screen', 'light', 'opal', 'backlit'):
        bs.inputs['Emission Strength'].default_value = {
            'screen':1.67,'light':5.8,'opal':2.28,'backlit':.244}[kind]
        bs.inputs['Roughness'].default_value = .21
        t.link(color, bs.inputs['Emission Color'])
        if hasattr(mat, 'cycles'):
            mat.cycles.emission_sampling = 'NONE'
        return mat
    if kind in ('glass', 'smoked', 'estate_glass'):
        # Thin paired panes. Preserve transmitted shadows through multiple glazed doors.
        v = t.make('NewGeometry', -1320, -200).outputs['Position']
        smudge = t.noise(v, 7.1, -1050, -200, 3)
        t.link(t.remap(smudge, .33, .72, .022, .126, -650, -340), bs.inputs['Roughness'])
        privacy = kind=='estate_glass'
        tint = t.mix(.892 if privacy else .065 if kind == 'glass' else .29, (1,1,1,1), color, -620, 620)
        clear = t.make('BsdfTransparent', 70, 590)
        t.link(tint, clear.inputs[0])
        # Non-refracting parallel sheet. A dielectric Fresnel node would see
        # the second surface from inside the pane at the *unbent* angle, causing
        # spurious total internal reflection. Use the same front/back cosine.
        geom = t.make('NewGeometry', -1890,-698)
        dot = t.make('VectorMath', -1612,-617, operation='DOT_PRODUCT')
        t.link(geom.outputs['True Normal'],dot.inputs[0])
        t.link(geom.outputs['Incoming'],dot.inputs[1])
        mu = t.make('Math', -1394,-661, operation='ABSOLUTE',use_clamp=True)
        t.link(dot.outputs['Value'],mu.inputs[0])
        oblique = t.make('Math', -1158,-630, operation='SUBTRACT')
        oblique.inputs[0].default_value = 1.
        t.link(mu.outputs[0],oblique.inputs[1])
        power = t.make('Math', -952,-605, operation='POWER')
        power.inputs[1].default_value = 5.
        t.link(oblique.outputs[0],power.inputs[0])
        ratio = t.remap(power.outputs[0],0,1,.046 if privacy else .03746 if kind=='glass' else .092,1.,-371,232)
        bs.inputs['Metallic'].default_value = .966
        t.link(t.mix(.533 if privacy else .084,(1.,1.,1.,1.),color,-359,507),bs.inputs['Base Color'])
        mix = t.make('MixShader', 440, 380)
        t.link(ratio, mix.inputs[0])
        t.link(clear.outputs[0], mix.inputs[1])
        t.link(bs.outputs[0], mix.inputs[2])
        t.link(mix.outputs[0], out.inputs[0])
        return mat
    spec = 'wood' if kind.startswith('wood') else kind
    if spec not in RECIPES:
        print('Unknown finish', kind)
        spec = 'stone'
    rough, metal, large, fine, blend, mm = RECIPES[spec]
    bs.inputs['Metallic'].default_value = metal
    if kind=='auto':
        bs.inputs['Coat Weight'].default_value = .35
        bs.inputs['Coat Roughness'].default_value = .112
    pos = t.make('TexCoord', -1870, -60).outputs['Object']
    if kind in ('wood_s','wood_t'):
        wave = t.make('VectorRotate',-2253,-22,rotation_type='Z_AXIS')
        wave.inputs['Angle'].default_value = .322 if kind=='wood_s' else .322-1.570796327
        t.link(pos,wave.inputs['Vector'])
        pos = wave.outputs[0]
    if spec in ('wood', 'bark', 'steel'):
        stretch = t.make('VectorMath', -1630, -40, operation='MULTIPLY')
        stretch.inputs[1].default_value = {
            'wood_z': (8, 9, .56), 'wood_y': (8, .56, 9), 'bark': (10, 10, 1.4),
            'steel': (.72, 5.8, 7.3)}.get(kind, (.56, 9, 9))
        t.link(pos, stretch.inputs[0])
        pos = stretch.outputs[0]
    dirt = t.noise(pos, large, -1370, 200, 4.5, .58 if spec in ('wood', 'marble') else .14)
    grain = t.noise(pos, fine, -1370, -195, 2.2)
    stain = t.remap(dirt, .225, .74, 1-blend, 1+blend*.67, -1090, 220)
    col = t.mix(1., color, stain, -691, 390, 'MULTIPLY')
    if spec in ('granite', 'asphalt', 'stone', 'concrete', 'bark', 'wood'):
        contrast = .72 if spec in ('granite', 'asphalt') else .31
        salt = t.remap(grain, .339, .668, 1-contrast, 1+contrast, -954, -54)
        col = t.mix(.88, col, salt, -437, 356, 'MULTIPLY')
    t.link(col, bs.inputs['Base Color'])
    t.link(t.remap(dirt, .292, .741, min(1., rough+.093), max(.02, rough-.042),
                   -396, -7), bs.inputs['Roughness'])
    normal = t.bump(grain, mm, -416, -311)
    if spec in ('bark', 'stone', 'wood', 'plaster', 'asphalt', 'soil'):
        normal = t.bump(dirt, mm*(2.4 if spec == 'bark' else .63), -192, -273, normal)
    t.link(normal, bs.inputs['Normal'])
    if spec == 'leaf':
        veil = t.make('BsdfTranslucent', 66, 545)
        t.link(col, veil.inputs[0])
        mix = t.make('MixShader', 428, 297)
        mix.inputs[0].default_value = .31
        t.link(bs.outputs[0], mix.inputs[1])
        t.link(veil.outputs[0], mix.inputs[2])
        t.link(mix.outputs[0], out.inputs[0])
    if spec == 'fabric':
        bs.inputs['Sheen Weight'].default_value = .19
    return mat


def add_geometry(coll, name, v, f, rgb, matnums, kinds):
    mesh = bpy.data.meshes.new(name)
    obj = bpy.data.objects.new(name, mesh)
    coll.objects.link(obj)
    mesh.vertices.add(len(v))
    mesh.vertices.foreach_set('co', np.asarray(v, dtype='f').ravel())
    mesh.loops.add(f.size)
    mesh.loops.foreach_set('vertex_index', np.asarray(f, dtype='i').ravel())
    mesh.polygons.add(len(f))
    mesh.polygons.foreach_set('loop_start', np.arange(0, f.size, 3, dtype='i'))
    for kind in kinds:
        mesh.materials.append(finish(kind))
    mesh.polygons.foreach_set('material_index', matnums.astype('i'))
    # In Blender 4.3 a newly allocated mesh has no sharp_face attribute.
    # Define it explicitly. Otherwise slab tops inherit their side-wall normals.
    if not name.endswith((' · 圆雕', ' · 光顺')):
        attr = mesh.attributes.get('sharp_face') or mesh.attributes.new('sharp_face','BOOLEAN','FACE')
        attr.data.foreach_set('value', np.ones(len(f),dtype=bool))
    else:
        mesh.polygons.foreach_set('use_smooth', np.ones(len(f),dtype=bool))
    mesh.update(calc_edges=True)
    attr = mesh.color_attributes.new(name='Tint', type='BYTE_COLOR', domain='POINT')
    data = np.ones((len(rgb), 4), 'f')
    data[:, :3] = rgb.astype('f')/255
    attr.data.foreach_set('color_srgb', data.ravel())
    mesh.color_attributes.active_color = attr
    mesh.update()
    return obj

"""PBR materials for the Votan studio renders (Principled BSDF, Blender 5)."""
import bpy

from .textures import ensure_carbon

# brand palette, linear RGB
ORANGE = (0.888, 0.133, 0.011)        # #F2661C
GRAPHITE = (0.045, 0.049, 0.055)
WHITE_PAINT = (0.78, 0.785, 0.79)


def _set(node, name, val):
    try:
        node.inputs[name].default_value = val
    except Exception:
        pass


def principled(name, base, rough=0.4, metal=0.0, coat=0.0, coat_rough=0.05, spec=0.5,
               ior=1.5, extra=None):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    n = m.node_tree.nodes['Principled BSDF']
    _set(n, 'Base Color', (*base, 1))
    _set(n, 'Roughness', rough)
    _set(n, 'Metallic', metal)
    _set(n, 'Coat Weight', coat)
    _set(n, 'Coat Roughness', coat_rough)
    _set(n, 'Specular IOR Level', spec)
    _set(n, 'IOR', ior)
    for k, v in (extra or {}).items():
        _set(n, k, v)
    m['votan'] = dict(base=list(base), rough=rough, metal=metal, coat=coat)
    return m


def _broad_variation(m, amount=0.05, scale=6.0):
    """Low-frequency roughness drift (handling marks, cure variation) on top of the fine noise."""
    nt = m.node_tree
    N, L = nt.nodes, nt.links
    b = N['Principled BSDF']
    src = b.inputs['Roughness'].links[0].from_socket if b.inputs['Roughness'].links else None
    tc = N.new('ShaderNodeTexCoord')
    nz = N.new('ShaderNodeTexNoise')
    nz.inputs['Scale'].default_value = scale
    nz.inputs['Detail'].default_value = 3.0
    L.new(tc.outputs['Object'], nz.inputs['Vector'])
    mr = N.new('ShaderNodeMapRange')
    mr.inputs['To Min'].default_value = -amount
    mr.inputs['To Max'].default_value = amount
    L.new(nz.outputs['Fac'], mr.inputs['Value'])
    add = N.new('ShaderNodeMath')
    add.operation = 'ADD'
    add.use_clamp = True
    if src is not None:
        L.new(src, add.inputs[0])
    else:
        add.inputs[0].default_value = b.inputs['Roughness'].default_value
    L.new(mr.outputs['Result'], add.inputs[1])
    L.new(add.outputs[0], b.inputs['Roughness'])
    return m


def _rough_noise(m, amount=0.06, scale=180.0):
    """Micro roughness variation so large painted panels do not look CG-perfect."""
    nt = m.node_tree
    N, L = nt.nodes, nt.links
    b = N['Principled BSDF']
    r0 = b.inputs['Roughness'].default_value
    tc = N.new('ShaderNodeTexCoord')
    nz = N.new('ShaderNodeTexNoise')
    nz.inputs['Scale'].default_value = scale
    nz.inputs['Detail'].default_value = 6.0
    L.new(tc.outputs['Object'], nz.inputs['Vector'])
    mr = N.new('ShaderNodeMapRange')
    mr.inputs['To Min'].default_value = r0 - amount
    mr.inputs['To Max'].default_value = r0 + amount
    L.new(nz.outputs['Fac'], mr.inputs['Value'])
    L.new(mr.outputs['Result'], b.inputs['Roughness'])
    # orange-peel: very low bump on the clear coat only
    bp = N.new('ShaderNodeBump')
    bp.inputs['Strength'].default_value = 0.015
    bp.inputs['Distance'].default_value = 0.0005
    L.new(nz.outputs['Fac'], bp.inputs['Height'])
    L.new(bp.outputs['Normal'], b.inputs['Coat Normal'])
    return m


def paint(name, base, rough=0.36, coat=0.65, coat_rough=0.07):
    return _rough_noise(principled(name, base, rough=rough, coat=coat, coat_rough=coat_rough))


def matte(name, base, rough=0.55):
    return _rough_noise(principled(name, base, rough=rough, coat=0.15, coat_rough=0.35), 0.05)


def composite_black(name, base=(0.017, 0.018, 0.020), rough=0.50):
    """Matte black painted composite: no clear coat, fine + broad roughness variation."""
    m = _rough_noise(principled(name, base, rough=rough, spec=0.45), 0.06, 260.0)
    return _broad_variation(m, 0.06, 5.0)


def add_seams(m, stations, axis=0, width=0.0016, darken=0.35, depth=0.6):
    """Panel seams as grooves at given coordinates along an object axis (0=X,1=Y,2=Z).
    Uses object space, so place seams on objects whose origin is the world origin."""
    nt = m.node_tree
    N, L = nt.nodes, nt.links
    b = N['Principled BSDF']
    tc = N.new('ShaderNodeTexCoord')
    sep = N.new('ShaderNodeSeparateXYZ')
    L.new(tc.outputs['Object'], sep.inputs['Vector'])
    comp = sep.outputs[axis]
    acc = None
    for s in stations:
        sub = N.new('ShaderNodeMath')
        sub.operation = 'SUBTRACT'
        sub.inputs[1].default_value = s
        L.new(comp, sub.inputs[0])
        ab = N.new('ShaderNodeMath')
        ab.operation = 'ABSOLUTE'
        L.new(sub.outputs[0], ab.inputs[0])
        if acc is None:
            acc = ab
        else:
            mn = N.new('ShaderNodeMath')
            mn.operation = 'MINIMUM'
            L.new(acc.outputs[0], mn.inputs[0])
            L.new(ab.outputs[0], mn.inputs[1])
            acc = mn
    groove = N.new('ShaderNodeMapRange')  # 0 at seam centre -> 1 away
    groove.inputs['From Min'].default_value = 0.0
    groove.inputs['From Max'].default_value = width
    groove.interpolation_type = 'SMOOTHSTEP'
    L.new(acc.outputs[0], groove.inputs['Value'])
    base_in = b.inputs['Base Color']
    col = N.new('ShaderNodeMix')
    col.data_type = 'RGBA'
    col.inputs['A'].default_value = tuple(c * darken for c in base_in.default_value[:3]) + (1,)
    col.inputs['B'].default_value = base_in.default_value
    L.new(groove.outputs['Result'], col.inputs['Factor'])
    L.new(col.outputs['Result'], base_in)
    bp = N.new('ShaderNodeBump')
    bp.inputs['Strength'].default_value = depth
    bp.inputs['Distance'].default_value = 0.0008
    L.new(groove.outputs['Result'], bp.inputs['Height'])
    L.new(bp.outputs['Normal'], b.inputs['Normal'])
    return m


def carbon(name='carbon', scale=40.0, coat=0.10):
    """Carbon twill with box projection in object space (no UVs needed)."""
    alb, hgt, rgh, _ = ensure_carbon()
    m = principled(name, (0.03, 0.03, 0.033), rough=0.35, coat=coat, coat_rough=0.22, spec=0.35)
    nt = m.node_tree
    N, L = nt.nodes, nt.links
    b = N['Principled BSDF']
    tc = N.new('ShaderNodeTexCoord')
    mp = N.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (scale, scale, scale)
    L.new(tc.outputs['Object'], mp.inputs['Vector'])

    def tex(path, noncolor):
        t = N.new('ShaderNodeTexImage')
        t.image = bpy.data.images.load(path, check_existing=True)
        if noncolor:
            t.image.colorspace_settings.name = 'Non-Color'
        t.projection = 'BOX'
        t.projection_blend = 0.25
        L.new(mp.outputs['Vector'], t.inputs['Vector'])
        return t

    ta, th, tr = tex(alb, False), tex(hgt, True), tex(rgh, True)
    dark = N.new('ShaderNodeMix')  # real CF plate reads near-black; the map alone is too light
    dark.data_type = 'RGBA'
    dark.blend_type = 'MULTIPLY'
    dark.inputs['Factor'].default_value = 1.0
    dark.inputs['B'].default_value = (0.42, 0.42, 0.44, 1)
    L.new(ta.outputs['Color'], dark.inputs['A'])
    L.new(dark.outputs['Result'], b.inputs['Base Color'])
    radd = N.new('ShaderNodeMath')
    radd.operation = 'ADD'
    radd.inputs[1].default_value = 0.10  # sanded/matte-finish plates, not glossy show carbon
    L.new(tr.outputs['Color'], radd.inputs[0])
    L.new(radd.outputs[0], b.inputs['Roughness'])
    bp = N.new('ShaderNodeBump')
    bp.inputs['Strength'].default_value = 0.25
    bp.inputs['Distance'].default_value = 0.0003
    L.new(th.outputs['Color'], bp.inputs['Height'])
    L.new(bp.outputs['Normal'], b.inputs['Normal'])
    m['votan'] = dict(kind='carbon')
    return m


def glass_dark(name='glass', tint=(0.01, 0.014, 0.02)):
    return principled(name, tint, rough=0.02, coat=1.0, coat_rough=0.0, spec=1.0)


def glass_clear(name='glass_clear', tint=(0.80, 0.84, 0.86), rough=0.01):
    """Optical window: real transmission, IOR 1.52 (BK7/polycarbonate range), slight tint."""
    return principled(name, tint, rough=rough, ior=1.52,
                      extra={'Transmission Weight': 1.0})


def nylon(name='nylon_gf', base=(0.022, 0.023, 0.026), rough=0.5):
    """Glass-filled nylon (props, printed mounts): satin, no clear coat."""
    return _rough_noise(principled(name, base, rough=rough, spec=0.4), 0.06, 400.0)


def lens(name='lens'):
    return principled(name, (0.0, 0.0, 0.0), rough=0.03, coat=1.0, coat_rough=0.0,
                      extra={'Emission Color': (0.03, 0.07, 0.16, 1), 'Emission Strength': 0.35,
                             'Thin Film Thickness': 380.0, 'Thin Film IOR': 1.38})


def metal(name='metal', base=(0.62, 0.63, 0.65), rough=0.28):
    return principled(name, base, rough=rough, metal=1.0)


def anodized(name, base, rough=0.32):
    return principled(name, base, rough=rough, metal=1.0, coat=0.3, coat_rough=0.2)


def rubber(name='rubber'):
    return principled(name, (0.012, 0.012, 0.013), rough=0.75, spec=0.3)


def palette():
    """Default set used by every generator."""
    return dict(
        white=paint('paint_white', WHITE_PAINT),
        graphite=matte('paint_graphite', GRAPHITE, rough=0.48),
        graphite_gloss=paint('paint_graphite_gloss', GRAPHITE, rough=0.40, coat=0.55),
        orange=paint('paint_orange', ORANGE, rough=0.34, coat=0.5),
        carbon=carbon(),
        black=principled('plastic_black', (0.014, 0.014, 0.016), rough=0.5),
        rubber=rubber(),
        metal=metal(),
        steel_dark=metal('steel_dark', (0.22, 0.225, 0.23), 0.35),
        glass=glass_dark(),
        lens=lens(),
    )

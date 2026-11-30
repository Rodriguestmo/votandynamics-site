"""Product studio: procedural softbox environment + area softboxes + shadow catcher.
The camera never sees the environment (film is transparent and composited on white),
so the world only exists to give reflections and soft fill."""
import bmesh
import bpy
from mathutils import Vector

from .scene import link


def _world(strength=0.6):
    w = bpy.data.worlds.new('studio_world')
    w.use_nodes = True
    N = w.node_tree.nodes
    L = w.node_tree.links
    for n in list(N):
        N.remove(n)
    out = N.new('ShaderNodeOutputWorld')
    tc = N.new('ShaderNodeTexCoord')
    sep = N.new('ShaderNodeSeparateXYZ')
    L.new(tc.outputs['Generated'], sep.inputs['Vector'])
    # vertical gradient: dark floor bounce -> light ceiling (gives volume to dark carbon)
    ramp = N.new('ShaderNodeValToRGB')
    el = ramp.color_ramp.elements
    el[0].position = 0.42
    el[0].color = (0.035, 0.036, 0.04, 1)
    el[1].position = 0.70
    el[1].color = (0.85, 0.86, 0.88, 1)
    L.new(sep.outputs['Z'], ramp.inputs['Fac'])
    bg = N.new('ShaderNodeBackground')
    bg.inputs['Strength'].default_value = strength
    L.new(ramp.outputs['Color'], bg.inputs['Color'])
    # diffuse/shadow rays see only a dim uniform world: shadows on the catcher then come
    # from the softboxes alone (clean, no far-field noise); glossy rays get the gradient
    dim = N.new('ShaderNodeBackground')
    dim.inputs['Color'].default_value = (1, 1, 1, 1)
    dim.inputs['Strength'].default_value = strength * 0.9
    lp = N.new('ShaderNodeLightPath')
    mx = N.new('ShaderNodeMixShader')
    L.new(lp.outputs['Is Glossy Ray'], mx.inputs['Fac'])
    L.new(dim.outputs['Background'], mx.inputs[1])
    L.new(bg.outputs['Background'], mx.inputs[2])
    L.new(mx.outputs['Shader'], out.inputs['Surface'])
    bpy.context.scene.world = w
    return w


def area(name, loc, target, size=(2.0, 1.4), energy=200.0, color=(1, 1, 1), spread=180.0):
    ld = bpy.data.lights.new(name, 'AREA')
    ld.shape = 'RECTANGLE'
    ld.size, ld.size_y = size
    ld.energy = energy
    ld.color = color
    try:
        ld.spread = spread * 3.14159265 / 180.0
    except Exception:
        pass
    lo = bpy.data.objects.new(name, ld)
    link(lo)
    lo.location = Vector(target) + Vector(loc)
    d = Vector(target) - lo.location
    lo.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    return lo


def studio(floor_z, focus=(0, 0, 0), scale=1.0, power=1.0, world=0.45, floor_size=60.0,
           subject=None, soft=1.0):
    """scale: approx size of the subject in meters (lights move with it).
    subject: collection with the model; side lights are light-linked to it so only
    the overhead softbox draws a shadow on the catcher (soft, centered, Anduril-like)."""
    _world(world)
    s = scale
    f = Vector(focus)
    k = power * s * s * 0.45
    # large overhead softbox: soft shadow + long top reflection
    # overhead softbox: kept small in angle (~0.35 rad) so the cast shadow on the card is a
    # short, crisp contact shadow instead of a wide blur; the world dome gives the soft fill
    area('sb_top', (0.15 * s, 0.0, 4.2 * s), f, (1.5 * s * soft, 1.0 * s * soft), 520 * k * 1.7)
    # key softbox high on the left side (out of the camera's mirror angle)
    key = area('sb_key', (0.9 * s, 3.0 * s, 2.6 * s), f, (2.6 * s, 0.9 * s), 420 * k)
    # rim from behind-right to separate the silhouette from the white card
    rim = area('sb_rim', (-2.8 * s, -2.0 * s, 1.5 * s), f, (2.2 * s, 0.6 * s), 300 * k, (1.0, 0.97, 0.94))
    # low front fill so undersides are not crushed
    fill = area('sb_fill', (3.0 * s, 0.4 * s, 0.5 * s), f, (3.0 * s, 1.6 * s), 230 * k, (0.93, 0.96, 1.0))
    if subject is not None:
        for lo in (key, rim, fill):
            try:
                lo.light_linking.receiver_collection = subject
            except Exception as e:
                print('[studio] light linking unavailable:', e)
    # the shadow catcher still picks up shadows from linked lights in Cycles: rim and fill
    # must not cast any (they only shape the subject), or long side shadows smear the card
    import os
    for nm in os.environ.get('STUDIO_OFF', '').split(','):
        if nm and bpy.data.objects.get(nm):
            bpy.data.objects[nm].data.energy = 0.0
    for lo in (rim, fill):
        lo.data.use_shadow = False
        lo.visible_shadow = False
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=floor_size * s / 2)
    me = bpy.data.meshes.new('floor')
    bm.to_mesh(me)
    bm.free()
    fl = bpy.data.objects.new('floor', me)
    link(fl)
    fl.location = (f.x, f.y, floor_z)
    fl.is_shadow_catcher = True
    return fl

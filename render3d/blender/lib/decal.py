"""Logo decal: a subdivided plane carrying the official logo PNG (alpha),
conformed to the target surface with a Shrinkwrap modifier (project along its normal)."""
import os

import bmesh
import bpy
from mathutils import Matrix, Vector

from .scene import link

ASSETS = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', 'assets'))
LOGO_LIGHT = os.path.join(ASSETS, 'logo_claro.png')   # white letters, for dark surfaces
LOGO_DARK = os.path.join(ASSETS, 'logo_escuro.png')   # #14171B letters, for light surfaces
LOGO_ASPECT = 680 / 2640


def decal(name, png, center, axes, width, target, offset=0.0004, subdiv=(64, 18), rough=0.6,
          aspect=None):
    """axes: (U, V, N) world vectors: U = logo reading direction, V = logo up,
    N = outward surface normal. width in meters."""
    U, V, Nn = (Vector(v).normalized() for v in axes)
    h = width * (LOGO_ASPECT if aspect is None else aspect)
    bm = bmesh.new()
    gx, gy = subdiv
    grid = [[bm.verts.new((width * (i / gx - 0.5), h * (j / gy - 0.5), 0.0)) for j in range(gy + 1)]
            for i in range(gx + 1)]
    uvl = bm.loops.layers.uv.new('UVMap')
    for i in range(gx):
        for j in range(gy):
            f = bm.faces.new((grid[i][j], grid[i + 1][j], grid[i + 1][j + 1], grid[i][j + 1]))
            for lp in f.loops:
                lp[uvl].uv = (lp.vert.co.x / width + 0.5, lp.vert.co.y / h + 0.5)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    link(ob)
    M = Matrix(((U.x, V.x, Nn.x, 0), (U.y, V.y, Nn.y, 0), (U.z, V.z, Nn.z, 0), (0, 0, 0, 1)))
    # start a few mm outside the surface and project inward only: thin parts (wings) and
    # neighbours (nacelles) can then never capture vertices on the wrong face
    ob.matrix_world = Matrix.Translation(Vector(center) + Nn * 0.004) @ M
    m = bpy.data.materials.new(name + '_mat')
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    tex = nt.nodes.new('ShaderNodeTexImage')
    tex.image = bpy.data.images.load(png, check_existing=True)
    tex.image.alpha_mode = 'STRAIGHT'
    tex.extension = 'CLIP'
    tex.interpolation = 'Cubic'
    nt.links.new(tex.outputs['Color'], b.inputs['Base Color'])
    nt.links.new(tex.outputs['Alpha'], b.inputs['Alpha'])
    b.inputs['Roughness'].default_value = rough
    # matte vinyl: a glossy coat mirrors the bright sky at grazing angles and washes the logo out
    b.inputs['Coat Weight'].default_value = 0.0
    b.inputs['Specular IOR Level'].default_value = 0.25
    try:
        m.surface_render_method = 'BLENDED'
    except Exception:
        pass
    me.materials.append(m)
    sw = ob.modifiers.new('conform', 'SHRINKWRAP')
    sw.target = target
    sw.wrap_method = 'PROJECT'
    sw.use_project_z = True
    sw.use_negative_direction = True
    sw.use_positive_direction = False
    sw.offset = offset
    sw.wrap_mode = 'ON_SURFACE'
    for p in me.polygons:
        p.use_smooth = True
    ob['decal'] = True
    ob.visible_shadow = False
    return ob


def panel_png(w_m, h_m, radius_m=0.004, line_m=0.0006, ppm=4000, screws=(), screw_r=0.0,
              name='panel'):
    """Rounded-rectangle access-panel outline (alpha PNG, black ink) sized in meters.
    screws: list of (u, v) in meters from the panel center for fastener counterbores."""
    import numpy as np
    W, H = max(8, int(w_m * ppm)), max(8, int(h_m * ppm))
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    px = (x + 0.5) / ppm - w_m / 2
    py = (y + 0.5) / ppm - h_m / 2
    r = radius_m
    qx = np.abs(px) - (w_m / 2 - r - line_m)
    qy = np.abs(py) - (h_m / 2 - r - line_m)
    d = np.sqrt(np.maximum(qx, 0) ** 2 + np.maximum(qy, 0) ** 2) + np.minimum(np.maximum(qx, qy), 0) - r
    a = np.clip(1.0 - np.abs(d) / (line_m / 2), 0, 1)
    path = os.path.join(ASSETS, f'{name}.png')
    img = bpy.data.images.new(os.path.basename(path), W, H, alpha=True)
    rgba = np.zeros((H, W, 4), np.float32)
    rgba[..., 3] = a
    img.pixels.foreach_set(rgba.ravel())
    img.filepath_raw = path
    img.file_format = 'PNG'
    img.save()
    bpy.data.images.remove(img)
    return path


def panel_line(name, center, axes, w, h, target, radius=0.004, line=0.0006, opacity=0.75):
    """Access-panel / partition seam drawn as a conformed decal (dark groove line)."""
    png = panel_png(w, h, radius, line, name=f'panel_{name}')
    ob = decal(name, png, center, axes, w, target, subdiv=(48, 48), rough=0.7, aspect=h / w)
    m = ob.data.materials[0]
    b = m.node_tree.nodes['Principled BSDF']
    tex = [n for n in m.node_tree.nodes if n.type == 'TEX_IMAGE'][0]
    mul = m.node_tree.nodes.new('ShaderNodeMath')
    mul.operation = 'MULTIPLY'
    mul.inputs[1].default_value = opacity
    m.node_tree.links.new(tex.outputs['Alpha'], mul.inputs[0])
    m.node_tree.links.new(mul.outputs[0], b.inputs['Alpha'])
    m.node_tree.links.remove(b.inputs['Base Color'].links[0])
    b.inputs['Base Color'].default_value = (0.004, 0.004, 0.005, 1)
    return ob

"""Factory-marking version of the official logo: VOTAN mark (cream letters, orange accent)
with a letter-spaced DYNAMICS line underneath, rasterized to an alpha PNG with numpy.
The DYNAMICS glyphs come from a Blender text object (Arial Bold) triangulated and filled,
so no imaging library is needed."""
import os

import bmesh
import bpy
import numpy as np

from .decal import ASSETS, LOGO_LIGHT

CREAM = (0.925, 0.900, 0.835)       # sRGB, off-white marking ink
FONT = '/System/Library/Fonts/Supplemental/Arial Bold.ttf'
LOGO_DYN = os.path.join(ASSETS, 'logo_dynamics.png')


def _load(path):
    img = bpy.data.images.load(path, check_existing=False)
    w, h = img.size
    a = np.empty(w * h * 4, np.float32)
    img.pixels.foreach_get(a)
    bpy.data.images.remove(img)
    return a.reshape(h, w, 4)  # row 0 = bottom


def _text_tris(text, spacing=1.45):
    cu = bpy.data.curves.new('tmp_txt', 'FONT')
    cu.body = text
    cu.space_character = spacing
    try:
        cu.font = bpy.data.fonts.load(FONT, check_existing=True)
    except Exception:
        pass
    ob = bpy.data.objects.new('tmp_txt', cu)
    bpy.context.scene.collection.objects.link(ob)
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.triangulate(bm, faces=bm.faces)
    tris = np.array([[(v.co.x, v.co.y) for v in f.verts] for f in bm.faces], np.float32)
    bm.free()
    bpy.data.objects.remove(ob, do_unlink=True)
    bpy.data.curves.remove(cu)
    bpy.data.meshes.remove(me)
    return tris


def _raster(tris, W, H, x0, y0, scale, ss=3):
    """Fill triangles (text units) into an HxW coverage map; (x0, y0) = pixel of text origin."""
    cov = np.zeros((H * ss, W * ss), np.float32)
    for t in tris:
        p = np.stack([x0 * ss + t[:, 0] * scale * ss, y0 * ss + t[:, 1] * scale * ss], 1)
        lo = np.floor(p.min(0)).astype(int)
        hi = np.ceil(p.max(0)).astype(int) + 1
        lo = np.maximum(lo, 0)
        hi = np.minimum(hi, (W * ss, H * ss))
        if (hi <= lo).any():
            continue
        yy, xx = np.mgrid[lo[1]:hi[1], lo[0]:hi[0]].astype(np.float32) + 0.5
        (ax, ay), (bx, by), (cx, cy) = p
        d = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
        if abs(d) < 1e-9:
            continue
        l1 = ((by - cy) * (xx - cx) + (cx - bx) * (yy - cy)) / d
        l2 = ((cy - ay) * (xx - cx) + (ax - cx) * (yy - cy)) / d
        inside = (l1 >= 0) & (l2 >= 0) & (l1 + l2 <= 1)
        cov[lo[1]:hi[1], lo[0]:hi[0]] = np.maximum(cov[lo[1]:hi[1], lo[0]:hi[0]], inside)
    return cov.reshape(H, ss, W, ss).mean((1, 3))


def ensure_logo_dynamics():
    if os.path.exists(LOGO_DYN):
        return LOGO_DYN
    src = _load(LOGO_LIGHT)                    # 680 x 2640, white + orange
    h0, w0 = src.shape[:2]
    band = 250
    H, W = h0 + band, w0
    out = np.zeros((H, W, 4), np.float32)
    out[band:] = src
    white = (src[..., 0] > 0.8) & (src[..., 2] > 0.8)
    out[band:][white, 0:3] = CREAM
    # DYNAMICS: right-aligned under the letters, cap height ~ 0.24 of the mark height
    tris = _text_tris('DYNAMICS')
    tw = tris[..., 0].max() - tris[..., 0].min()
    th = tris[..., 1].max() - tris[..., 1].min()
    scale = 118.0 / th
    x0 = W - 128 - tw * scale - tris[..., 0].min() * scale
    y0 = 70 - tris[..., 1].min() * scale
    cov = _raster(tris, W, H, x0, y0, scale)
    for k in range(3):
        out[..., k] = np.where(cov > 0, CREAM[k], out[..., k])
    out[..., 3] = np.maximum(out[..., 3], cov)
    img = bpy.data.images.new('logo_dynamics', W, H, alpha=True)
    img.colorspace_settings.name = 'sRGB'
    img.pixels.foreach_set(out.ravel())
    img.filepath_raw = LOGO_DYN
    img.file_format = 'PNG'
    img.save()
    bpy.data.images.remove(img)
    return LOGO_DYN


LOGO_DYN_ASPECT = 930 / 2640


def marking(name, center, axes, width, target, offset=0.0004):
    """Cream VOTAN DYNAMICS factory marking conformed to `target`."""
    from .decal import decal
    return decal(name, ensure_logo_dynamics(), center, axes, width, target, offset=offset,
                 subdiv=(64, 24), rough=0.55, aspect=LOGO_DYN_ASPECT)

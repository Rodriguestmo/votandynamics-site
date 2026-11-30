"""Render, composite over pure white, check views, contact sheet and GLB export."""
import os
import time

import bpy
import numpy as np

from .camera import camera, frame, remove_cameras, _points
from .scene import mesh_objects


def _load_rgba(path):
    img = bpy.data.images.load(path, check_existing=False)
    w, h = img.size
    a = np.empty(w * h * 4, np.float32)
    img.pixels.foreach_get(a)
    bpy.data.images.remove(img)
    return a.reshape(h, w, 4), w, h


def _save_rgb(path, rgb):
    h, w = rgb.shape[:2]
    img = bpy.data.images.new(os.path.basename(path), w, h, alpha=True)
    img.colorspace_settings.name = 'Non-Color'  # values are already display-encoded
    a = np.ones((h, w, 4), np.float32)
    a[..., :3] = np.clip(rgb, 0, 1)
    img.pixels.foreach_set(a.ravel())
    img.filepath_raw = path
    img.file_format = 'PNG'
    img.save()
    bpy.data.images.remove(img)


def backdrop(w, h, top=0.885, bottom=0.800, tint=(0.995, 1.0, 1.008), vignette=0.07):
    """Light-grey studio sweep (display values): brighter far wall, darker near floor,
    gentle radial falloff. Row 0 is the bottom of the image (Blender pixel order)."""
    v = np.linspace(0.0, 1.0, h, dtype=np.float32)[:, None]
    u = np.linspace(-1.0, 1.0, w, dtype=np.float32)[None, :]
    g = bottom + (top - bottom) * v ** 0.8
    r2 = u ** 2 * 0.6 + ((v - 0.55) * 1.6) ** 2 * 0.4
    g = g * (1.0 - vignette * r2)
    return np.clip(g[..., None] * np.array(tint, np.float32)[None, None, :], 0, 1)


def composite_white(src, dst, shadow_floor=0.006, mask=None, shadow=1.0):
    """Straight-alpha RGBA (display space) over pure white.
    mask: object-only alpha (no shadow catcher); lets the shadow be scaled by `shadow`.
    Tiny catcher alpha is zeroed so the card stays #FFFFFF outside the shadow."""
    px, w, h = _load_rgba(src)
    A = px[..., 3:4]
    if mask is None:
        o = A
        s = np.zeros_like(A)
    else:
        o = np.minimum(mask, A)
        s = np.clip((A - o) / np.maximum(1.0 - o, 1e-4), 0.0, 1.0)
    s = np.where(s < shadow_floor, 0.0, s) * shadow
    rgb = px[..., :3] * A + (1.0 - o) * (1.0 - s) * backdrop(w, h)
    _save_rgb(dst, rgb)
    return dst


def object_mask(path, samples=16):
    """Fast alpha-only render with the shadow catcher hidden (emission override, no bounces)."""
    sc = bpy.context.scene
    vl = bpy.context.view_layer
    floor = bpy.data.objects.get('floor')
    keep = (sc.cycles.samples, sc.cycles.use_denoising, sc.cycles.max_bounces, sc.cycles.use_adaptive_sampling)
    ov = bpy.data.materials.get('mask_override') or bpy.data.materials.new('mask_override')
    ov.use_nodes = True
    vl.material_override = ov
    floor.hide_render = True
    sc.cycles.samples, sc.cycles.use_denoising, sc.cycles.max_bounces = samples, False, 0
    sc.cycles.use_adaptive_sampling = False
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)
    vl.material_override = None
    floor.hide_render = False
    sc.cycles.samples, sc.cycles.use_denoising, sc.cycles.max_bounces, sc.cycles.use_adaptive_sampling = keep
    m, _, _ = _load_rgba(path)
    os.remove(path)
    return m[..., 3:4]


def render_still(path, samples=128, percent=100, white=True, shadow=1.0):
    sc = bpy.context.scene
    sc.cycles.samples = samples
    sc.render.resolution_percentage = percent
    st = sc.render.image_settings
    st.file_format = 'PNG'
    st.color_mode = 'RGBA'
    tmp = path[:-4] + '_rgba.png'
    sc.render.filepath = tmp
    t0 = time.time()
    bpy.ops.render.render(write_still=True)
    dt = time.time() - t0
    if white:
        mask = object_mask(path[:-4] + '_mask.png') if shadow != 1.0 else None
        composite_white(tmp, path, mask=mask, shadow=shadow)
        os.remove(tmp)
    else:
        os.replace(tmp, path)
    print(f'[render] {os.path.basename(path)} {sc.render.resolution_x}x{sc.render.resolution_y}'
          f'@{percent}% {samples}spp {dt:.1f}s', flush=True)
    return dt


def hero(path, az, el, res, samples, percent, fill, lens=100, center=(0, 0, 0), shadow=1.0):
    remove_cameras()
    cam = camera(az=az, el=el, lens=lens, res=res, center=center, dist=12)
    objs = mesh_objects()
    frame(cam, objs, fill=fill)
    return render_still(path, samples, percent, shadow=shadow)


VIEWS = {  # name: (az, el)
    'frente': (0, 0.01),
    'lado': (90, 0.01),
    'traseira': (180, 0.01),
    'topo': (0, 89.9),
}


def check_views(outdir, samples=24, res=(1000, 750), center=(0, 0, 0), shadow=1.0):
    objs = mesh_objects()
    pts = _points(objs)
    paths = []
    for name, (az, el) in VIEWS.items():
        remove_cameras()
        cam = camera(az=az, el=el, res=res, center=center, dist=20, ortho=1.0)
        frame(cam, objs, fill=(0.88, 0.84), pts=pts)
        p = os.path.join(outdir, f'vista_{name}.png')
        render_still(p, samples, 100, shadow=shadow)
        paths.append(p)
    return paths


def wireframe_view(outdir, az, el, res=(1000, 750), thickness=0.0006, center=(0, 0, 0)):
    """Workbench render with a Wireframe modifier on every mesh (destructive: run last)."""
    sc = bpy.context.scene
    objs = mesh_objects()
    pts = _points(objs)
    wire = bpy.data.materials.new('wire')
    wire.diffuse_color = (0.02, 0.02, 0.025, 1)
    for o in objs:
        for m in o.data.materials:
            if m:
                m.diffuse_color = (0.93, 0.93, 0.94, 1)
        o.data.materials.append(wire)
        wf = o.modifiers.new('wire', 'WIREFRAME')
        wf.thickness = thickness
        wf.use_replace = False
        wf.use_even_offset = False
        wf.material_offset = len(o.data.materials) - 1
    sc.render.engine = 'BLENDER_WORKBENCH'
    sc.display.shading.light = 'STUDIO'
    sc.display.shading.color_type = 'MATERIAL'
    sc.display.shading.show_shadows = False
    sc.view_settings.view_transform = 'Standard'
    sc.view_settings.look = 'None'
    sc.render.film_transparent = True
    bpy.data.objects['floor'].hide_render = True  # the catcher is a plain plane in Workbench
    remove_cameras()
    cam = camera(az=az, el=el, res=res, center=center, dist=12, lens=85)
    frame(cam, objs, fill=(0.88, 0.84), pts=pts)
    p = os.path.join(outdir, 'vista_wireframe.png')
    sc.render.filepath = p[:-4] + '_rgba.png'
    sc.render.image_settings.color_mode = 'RGBA'
    bpy.ops.render.render(write_still=True)
    composite_white(sc.render.filepath, p, 0.0, mask=None, shadow=0.0)
    os.remove(sc.render.filepath)
    return p


def contact_sheet(paths, dst, cols=3, cell=(1000, 750)):
    rows = (len(paths) + cols - 1) // cols
    W, H = cell
    sheet = np.full((rows * H, cols * W, 3), 0.84, np.float32)
    for k, p in enumerate(paths):
        img = bpy.data.images.load(p, check_existing=False)
        iw, ih = img.size
        f = min(W / iw, H / ih)  # letterbox: keep the aspect ratio of each render
        sw, sh = max(1, int(iw * f)), max(1, int(ih * f))
        img.scale(sw, sh)
        a = np.empty(sw * sh * 4, np.float32)
        img.pixels.foreach_get(a)
        bpy.data.images.remove(img)
        a = a.reshape(sh, sw, 4)[..., :3]
        r, c = k // cols, k % cols
        # numpy row 0 is the bottom of the image in Blender's pixel order
        rr = rows - 1 - r
        oy, ox = rr * H + (H - sh) // 2, c * W + (W - sw) // 2
        sheet[oy:oy + sh, ox:ox + sw] = a
        sheet[rr * H:(rr + 1) * H, c * W:c * W + 2] = 0.8
        sheet[rr * H:rr * H + 2, c * W:(c + 1) * W] = 0.8
    _save_rgb(dst, sheet)
    return dst


def export_glb(path):
    objs = mesh_objects()
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', use_selection=True,
                              export_apply=True, export_yup=True, export_cameras=False,
                              export_lights=False)
    print(f'[glb] {path} {os.path.getsize(path) / 1e6:.2f} MB', flush=True)
    return path

"""Procedural carbon-fiber twill textures generated with numpy.
Written to render3d/assets/ so the Three.js generators use the same maps."""
import os

import numpy as np

ASSETS = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', 'assets'))


def _twill(size=1024, tows=8, seed=7):
    rng = np.random.default_rng(seed)
    y, x = np.mgrid[0:size, 0:size].astype(np.float32)
    cell = size / tows
    i = np.floor(x / cell).astype(int)
    j = np.floor(y / cell).astype(int)
    u = (x % cell) / cell
    v = (y % cell) / cell
    warp = ((i + j) % 4) < 2  # 2x2 twill: diagonal steps
    # across-tow coordinate (profile) and along-tow coordinate (fiber streaks)
    across = np.where(warp, v, u)
    across_px = np.where(warp, y, x)
    profile = np.sin(np.pi * across) ** 0.6
    # fiber streaks: 1D noise along the tow, constant along fibres
    fib = rng.random(size).astype(np.float32)
    streak = 0.65 + 0.35 * fib[across_px.astype(int) % size]
    # tow ends dip where it goes under the crossing tow
    endfade = np.sin(np.pi * np.where(warp, u, v)) ** 0.25
    height = profile * endfade
    shade = np.where(warp, 1.0, 0.72) * (0.55 + 0.45 * profile) * streak
    return height.astype(np.float32), shade.astype(np.float32), warp


def ensure_carbon(size=1024):
    """Returns paths (albedo, height, roughness, normal). Creates them if missing."""
    os.makedirs(ASSETS, exist_ok=True)
    names = ['carbon_albedo.png', 'carbon_height.png', 'carbon_rough.png', 'carbon_normal.png']
    paths = [os.path.join(ASSETS, n) for n in names]
    if all(os.path.exists(p) for p in paths):
        return paths
    import bpy
    h, shade, warp = _twill(size)
    alb = 0.018 + 0.07 * shade  # linear-ish dark grey; stored as sRGB below
    rough = np.where(warp, 0.30, 0.40) - 0.10 * h
    # normal map from height (tangent space, OpenGL +Y)
    gy, gx = np.gradient(h * 6.0)
    nx, ny, nz = -gx, gy, np.ones_like(h)
    ln = np.sqrt(nx * nx + ny * ny + nz * nz)
    nrm = np.stack([nx / ln, ny / ln, nz / ln], -1) * 0.5 + 0.5

    def save(path, rgb, srgb):
        img = bpy.data.images.new(os.path.basename(path), size, size, alpha=False)
        img.colorspace_settings.name = 'sRGB' if srgb else 'Non-Color'
        a = np.ones((size, size, 4), np.float32)
        a[..., :3] = rgb if rgb.ndim == 3 else rgb[..., None]
        if srgb:
            a[..., :3] = np.where(a[..., :3] <= 0.0031308, a[..., :3] * 12.92,
                                  1.055 * np.power(np.clip(a[..., :3], 0, 1), 1 / 2.4) - 0.055)
        img.pixels.foreach_set(np.flipud(a).ravel())
        img.filepath_raw = path
        img.file_format = 'PNG'
        img.save()
        bpy.data.images.remove(img)

    save(paths[0], alb, True)
    save(paths[1], h, False)
    save(paths[2], np.clip(rough, 0, 1), False)
    save(paths[3], nrm.astype(np.float32), False)
    return paths

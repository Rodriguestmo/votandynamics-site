"""Common entry point for every drone generator.

Usage (from the repo root):
  Blender -b -P render3d/blender/<drone>.py -- [--mode quick|hero|views|glb|all]
          [--samples N] [--pct P] [--out DIR]
"""
import argparse
import json
import os
import sys
import time
from math import radians

import bpy
from mathutils import Vector

from .camera import _points
from .materials import palette
from .render import check_views, contact_sheet, export_glb, hero, wireframe_view
from .scene import mesh_objects, reset
from .studio import studio

OUT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', 'out'))


def _args():
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument('--mode', default='quick')
    ap.add_argument('--samples', type=int, default=0)
    ap.add_argument('--pct', type=int, default=0)
    ap.add_argument('--out', default='')
    return ap.parse_args(argv)


def bounds():
    pts = _points(mesh_objects())
    lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    return lo, hi


def run(name, build):
    a = _args()
    out = a.out or os.path.join(OUT_ROOT, name)
    os.makedirs(out, exist_ok=True)
    t0 = time.time()
    reset(**build.__dict__.get('reset_kw', {}))
    P = palette()
    cfg = build(P)
    lo, hi = bounds()
    size = max((hi - lo).x, (hi - lo).y, (hi - lo).z)
    center = (lo + hi) / 2
    floor_z = lo.z - cfg.get('floor_gap', 0.35) * size
    subject = bpy.data.collections.new('subject')
    bpy.context.scene.collection.children.link(subject)
    for o in mesh_objects():
        subject.objects.link(o)
    floor = studio(floor_z, focus=center, scale=size, power=cfg.get('power', 1.0),
                   world=cfg.get('world', 0.45), subject=subject,
                   soft=cfg.get('soft', 0.8))
    root = bpy.data.objects.new('pose_root', None)
    bpy.context.scene.collection.objects.link(root)
    root.location = center
    bpy.context.view_layer.update()
    for o in mesh_objects():
        if o.parent is None:
            o.parent = root
            o.matrix_parent_inverse = root.matrix_world.inverted()

    def set_pose(rot_deg):
        root.rotation_euler = tuple(radians(v) for v in rot_deg)
        plo, _ = bounds()
        # resting products touch the card (gap 0): short, crisp contact shadow
        floor.location.z = plo.z - cfg.get('floor_gap', 0.35) * size - 0.0002

    shadow = cfg.get('shadow', 0.45)
    print(f'[build] {name} size={size:.3f} m bbox={tuple(round(v, 3) for v in (hi - lo))} '
          f'{time.time() - t0:.1f}s', flush=True)
    log = {}
    heroes = cfg['hero']
    mode = a.mode
    quick = mode == 'quick'
    if mode in ('quick', 'hero', 'all'):
        for key, h in heroes.items():
            if quick and key != '4x5':
                continue
            res = (1600, 2000) if key == '4x5' else (2000, 1250)
            set_pose(h.get('pose', cfg.get('pose', (0, 0, 0))))
            fn = f'blender_{key}.png' if not quick else f'preview_{key}.png'
            log[fn] = hero(os.path.join(out, fn), h['az'], h['el'], res,
                           a.samples or (24 if quick else 160), a.pct or (40 if quick else 100),
                           h.get('fill', (0.86, 0.62) if key == '4x5' else (0.80, 0.80)),
                           lens=h.get('lens', 100), center=center, shadow=shadow)
    set_pose((0, 0, 0))
    if mode in ('quick', 'views', 'all'):
        views = check_views(out, samples=16 if quick else 32, center=center, shadow=0.3)
    for o in mesh_objects():  # bake the (identity) pose before export / wireframe
        mw = o.matrix_world.copy()
        o.parent = None
        o.matrix_world = mw
    if mode in ('glb', 'all'):
        export_glb(os.path.join(out, 'modelo.glb'))
    if mode in ('quick', 'views', 'all'):
        h4 = heroes['4x5']
        root.rotation_euler = (0, 0, 0)
        bpy.context.view_layer.update()
        for o in mesh_objects():
            o.parent = root
            o.matrix_parent_inverse = root.matrix_world.inverted()
        root.rotation_euler = tuple(radians(v) for v in h4.get('pose', cfg.get('pose', (0, 0, 0))))
        wf = wireframe_view(out, h4['az'], h4['el'], thickness=cfg.get('wire', 0.0004) * size,
                            center=center)
        first = os.path.join(out, 'preview_4x5.png' if quick else 'blender_4x5.png')
        sheet = [p for p in [first] if os.path.exists(p)] + views + [wf]
        contact_sheet(sheet, os.path.join(out, 'conferencia.png'))
    log['total_s'] = round(time.time() - t0, 1)
    with open(os.path.join(out, f'tempos_{mode}.json'), 'w') as f:
        json.dump(log, f, indent=1)
    print(f'[done] {name} {mode} {log}', flush=True)
    bpy.ops.wm.quit_blender()

"""Cameras: perspective hero camera with automatic framing, orthographic check views."""
from math import cos, radians, sin

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

from .scene import link


def _points(objs):
    bpy.context.view_layer.update()
    pts = []
    dg = bpy.context.evaluated_depsgraph_get()
    for o in objs:
        ev = o.evaluated_get(dg)
        me = ev.to_mesh()
        mw = o.matrix_world
        n = len(me.vertices)
        step = max(1, n // 400)
        pts += [mw @ me.vertices[i].co for i in range(0, n, step)]
        ev.to_mesh_clear()
    return pts


def camera(az=-35, el=16, lens=100, res=(1600, 2000), center=(0, 0, 0), dist=8.0, ortho=None):
    sc = bpy.context.scene
    cd = bpy.data.cameras.new('cam')
    cd.lens = lens
    cd.sensor_width = 36
    cd.sensor_fit = 'AUTO'
    cd.clip_start = 0.01
    cd.clip_end = 200
    if ortho:
        cd.type = 'ORTHO'
        cd.ortho_scale = ortho
    co = bpy.data.objects.new('cam', cd)
    link(co)
    sc.camera = co
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.resolution_percentage = 100
    a, e = radians(az), radians(el)
    co.location = Vector(center) + dist * Vector((cos(e) * cos(a), cos(e) * sin(a), sin(e)))
    d = Vector(center) - co.location
    up = 'Y' if abs(el) < 89 else 'X'
    co.rotation_euler = d.to_track_quat('-Z', up).to_euler()
    return co


def frame(cam, objs, fill=(0.86, 0.80), iters=16, pts=None):
    """Moves the camera along its view axis and shifts the lens so the projected
    bounding points fill `fill` of the frame (centered)."""
    sc = bpy.context.scene
    resx, resy = sc.render.resolution_x, sc.render.resolution_y
    mx = max(resx, resy)
    pts = pts or _points(objs)
    cen = sum(pts, Vector()) / len(pts)
    cam.data.shift_x = cam.data.shift_y = 0.0
    for _ in range(iters):
        bpy.context.view_layer.update()
        q = [world_to_camera_view(sc, cam, p) for p in pts]
        us, vs = [p.x for p in q], [p.y for p in q]
        w, h = max(us) - min(us), max(vs) - min(vs)
        uc, vc = (max(us) + min(us)) / 2, (max(vs) + min(vs)) / 2
        f = max(w / fill[0], h / fill[1])
        if cam.data.type == 'ORTHO':
            cam.data.ortho_scale *= f
        else:
            cam.location = cen + (cam.location - cen) * (0.5 + 0.5 * f)
        bpy.context.view_layer.update()
        cam.data.shift_x += (uc - 0.5) * resx / mx
        cam.data.shift_y += (vc - 0.5) * resy / mx
    return cam


def remove_cameras():
    for o in [o for o in bpy.data.objects if o.type == 'CAMERA']:
        bpy.data.objects.remove(o, do_unlink=True)

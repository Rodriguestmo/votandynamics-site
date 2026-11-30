"""Procedural geometry: lofts (fuselage, NACA wing), revolve, tubes, plates, propellers."""
import math
from math import cos, pi, radians, sin, sqrt

import bmesh
import bpy
from mathutils import Euler, Matrix, Vector

from .scene import link


# ------------------------------------------------------------------ helpers
def _select_only(ob):
    bpy.ops.object.select_all(action='DESELECT')
    bpy.context.view_layer.objects.active = ob
    ob.select_set(True)


def smooth(ob, angle=40):
    _select_only(ob)
    try:
        bpy.ops.object.shade_smooth_by_angle(angle=radians(angle))
    except Exception:
        for p in ob.data.polygons:
            p.use_smooth = True
    return ob


def bevel(ob, width=0.002, segments=3, angle=35, harden=True):
    """Bevel by angle + weighted normals: the standard hard-surface recipe so
    edges catch a highlight instead of looking razor sharp."""
    bv = ob.modifiers.new('bevel', 'BEVEL')
    bv.width = width
    bv.segments = segments
    bv.limit_method = 'ANGLE'
    bv.angle_limit = radians(angle)
    bv.harden_normals = harden
    bv.miter_outer = 'MITER_ARC'
    wn = ob.modifiers.new('wnormal', 'WEIGHTED_NORMAL')
    wn.keep_sharp = True
    wn.mode = 'FACE_AREA'
    return ob


def apply_transform(ob, loc=False, rot=True, scale=True):
    bpy.context.view_layer.update()
    _select_only(ob)
    bpy.ops.object.transform_apply(location=loc, rotation=rot, scale=scale)
    return ob


def mesh_obj(name, bm, mat=None):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    link(ob)
    if mat is not None:
        me.materials.append(mat)
    return ob


def join(objs, name):
    objs = [o for o in objs if o is not None]
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.join()
    objs[0].name = name
    return objs[0]


def duplicate(ob, name=None):
    n = ob.copy()
    n.data = ob.data.copy()
    if name:
        n.name = name
    link(n)
    return n


def mirror_y(ob, name=None):
    """Copy of ob mirrored across the XZ plane (Y -> -Y), transforms baked."""
    n = duplicate(ob, name or ob.name + '_m')
    n.matrix_world = Matrix.Scale(-1, 4, (0, 1, 0)) @ ob.matrix_world
    apply_transform(n, loc=True, rot=True, scale=True)
    n.data.flip_normals()
    return n


# ------------------------------------------------------------------ loft
def loft(name, rings, mat=None, caps=(True, True), angle=40, uv=True):
    bm = bmesh.new()
    vr = [[bm.verts.new(p) for p in ring] for ring in rings]
    n = len(rings[0])
    uvl = bm.loops.layers.uv.new('UVMap') if uv else None
    faces = []
    for i in range(len(vr) - 1):
        for j in range(n):
            a, b = vr[i][j], vr[i][(j + 1) % n]
            c, d = vr[i + 1][(j + 1) % n], vr[i + 1][j]
            try:
                f = bm.faces.new((a, b, c, d))
            except ValueError:
                continue
            if uvl:
                uvs = [(j / n, i / (len(vr) - 1)), ((j + 1) / n, i / (len(vr) - 1)),
                       ((j + 1) / n, (i + 1) / (len(vr) - 1)), (j / n, (i + 1) / (len(vr) - 1))]
                for lp, t in zip(f.loops, uvs):
                    lp[uvl].uv = t
            faces.append(f)
    if caps[0]:
        try:
            bm.faces.new(vr[0])
        except ValueError:
            pass
    if caps[1]:
        try:
            bm.faces.new(vr[-1][::-1])
        except ValueError:
            pass
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    ob = mesh_obj(name, bm, mat)
    smooth(ob, angle)
    return ob


def catmull(pts, samples):
    n = len(pts)
    out = []
    P = [pts[0]] + list(pts) + [pts[-1]]
    for s in range(samples):
        u = s / (samples - 1) * (n - 1)
        i = min(int(u), n - 2)
        t = u - i
        p0, p1, p2, p3 = P[i], P[i + 1], P[i + 2], P[i + 3]
        out.append(tuple(0.5 * ((2 * b) + (-a + c) * t + (2 * a - 5 * b + 4 * c - d) * t * t +
                                (-a + 3 * b - 3 * c + d) * t ** 3)
                         for a, b, c, d in zip(p0, p1, p2, p3)))
    return out


def superellipse(w, h, zc, n, N=48, yc=0.0, hb=None):
    """hb: optional different half-height for the lower half (flat-bottom bodies)."""
    pts = []
    for k in range(N):
        a = 2 * pi * k / N
        ca, sa = cos(a), sin(a)
        y = w * math.copysign(abs(ca) ** (2 / n), ca)
        hh = h if (sa >= 0 or hb is None) else hb
        z = hh * math.copysign(abs(sa) ** (2 / n), sa)
        pts.append((y + yc, z + zc))
    return pts


def fuselage(name, ctrl, mat, samples=80, N=56, angle=50):
    """ctrl: list of (x, half_width, half_height, z_center, exponent[, half_height_bottom])."""
    ctrl = [tuple(c) + ((c[2],) if len(c) == 5 else ()) for c in ctrl]
    secs = catmull(ctrl, samples)
    rings = []
    for (x, w, h, zc, n, hb) in secs:
        rings.append([Vector((x, y, z)) for (y, z) in
                      superellipse(max(w, 1e-4), max(h, 1e-4), zc, max(n, 2.0), N, hb=max(hb, 1e-4))])
    return loft(name, rings, mat, angle=angle)


def revolve_x(name, prof, mat, N=64, angle=60, caps=(True, True)):
    """Solid of revolution about +X. prof = [(x, r), ...]."""
    rings = [[Vector((x, max(r, 1e-5) * cos(2 * pi * k / N), max(r, 1e-5) * sin(2 * pi * k / N)))
              for k in range(N)] for (x, r) in prof]
    return loft(name, rings, mat, angle=angle, caps=caps)


def airfoil(t=0.12, N=24, camber=0.0):
    xs = [0.5 * (1 - cos(pi * i / (N - 1))) for i in range(N)]
    up, lo = [], []
    for x in xs:
        yt = 5 * t * (0.2969 * sqrt(x) - 0.1260 * x - 0.3516 * x ** 2 + 0.2843 * x ** 3 - 0.1036 * x ** 4)
        yc = camber * 4 * x * (1 - x)
        up.append((x, yc + yt))
        lo.append((x, yc - yt))
    return [p for p in reversed(up)] + lo[1:-1]


def wing(name, stations, mat, t=0.12, camber=0.0, angle=50, N=26):
    """stations ordered along span: dict(y, chord, le (x of leading edge), z, twist, t, camber).
    Produces a lofted lifting surface with closed tip caps."""
    rings = []
    for s in stations:
        loop = airfoil(s.get('t', t), N, s.get('camber', camber))
        tw = radians(s.get('twist', 0.0))
        c = s['chord']
        ring = []
        for (xc, zc) in loop:
            lx = (xc - 0.25) * c
            lz = zc * c
            rx = lx * cos(tw) + lz * sin(tw)
            rz = -lx * sin(tw) + lz * cos(tw)
            ring.append(Vector((s['le'] - 0.25 * c - rx, s['y'], s['z'] + rz)))
        rings.append(ring)
    return loft(name, rings, mat, angle=angle)


def tube(name, p0, p1, r, mat, N=32, r1=None, bevel_w=0.0):
    p0, p1 = Vector(p0), Vector(p1)
    d = p1 - p0
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=N,
                          radius1=r, radius2=(r if r1 is None else r1), depth=d.length)
    ob = mesh_obj(name, bm, mat)
    ob.rotation_mode = 'QUATERNION'
    ob.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d.normalized())
    ob.location = (p0 + p1) / 2
    apply_transform(ob, loc=True)
    smooth(ob, 45)
    if bevel_w > 0:
        bevel(ob, bevel_w, 2, 60)
    return ob


def box(name, c, size, mat, bev=0.003, rot=(0, 0, 0), segs=3):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    ob = mesh_obj(name, bm, mat)
    ob.scale = size
    ob.rotation_euler = Euler(rot)
    ob.location = c
    apply_transform(ob, loc=True)
    smooth(ob, 30)
    if bev > 0:
        bevel(ob, bev, segs, 30)
    return ob


def sphere(name, c, r, mat, scale=(1, 1, 1), seg=64):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=seg // 2, radius=r)
    ob = mesh_obj(name, bm, mat)
    ob.location = c
    ob.scale = scale
    apply_transform(ob, loc=True)
    for p in ob.data.polygons:
        p.use_smooth = True
    return ob


def rounded_poly(pts, radius, segs=6):
    """2D polygon with rounded corners. pts CCW list of (x, y); radius float or list."""
    n = len(pts)
    rs = radius if isinstance(radius, (list, tuple)) else [radius] * n
    out = []
    for i in range(n):
        p0, p1, p2 = Vector(pts[i - 1]), Vector(pts[i]), Vector(pts[(i + 1) % n])
        r = rs[i]
        if r <= 0:
            out.append(tuple(p1))
            continue
        a = (p0 - p1).normalized()
        b = (p2 - p1).normalized()
        ang = a.angle(b)
        dist = r / math.tan(ang / 2)
        dist = min(dist, (p0 - p1).length * 0.49, (p2 - p1).length * 0.49)
        r = dist * math.tan(ang / 2)
        s, e = p1 + a * dist, p1 + b * dist
        bis = (a + b).normalized()
        cen = p1 + bis * (r / math.sin(ang / 2))
        a0 = math.atan2(s.y - cen.y, s.x - cen.x)
        a1 = math.atan2(e.y - cen.y, e.x - cen.x)
        da = (a1 - a0 + pi) % (2 * pi) - pi
        for k in range(segs + 1):
            t = a0 + da * k / segs
            out.append((cen.x + r * cos(t), cen.y + r * sin(t)))
    return out


def circle2d(cx, cy, r, N=32):
    return [(cx + r * cos(2 * pi * k / N), cy + r * sin(2 * pi * k / N)) for k in range(N)]


def plate(name, outline, thick, mat, z=0.0, bev=0.0008, holes=()):
    """Extruded 2D outline in the XY plane (bottom at z). holes: list of 2D outlines."""
    bm = bmesh.new()
    vs = [bm.verts.new((x, y, z)) for (x, y) in outline]
    f = bm.faces.new(vs)
    bmesh.ops.recalc_face_normals(bm, faces=[f])
    if f.normal.z < 0:
        f.normal_flip()
    ex = bmesh.ops.extrude_face_region(bm, geom=[f])
    top = [e for e in ex['geom'] if isinstance(e, bmesh.types.BMVert)]
    bmesh.ops.translate(bm, vec=(0, 0, thick), verts=top)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    ob = mesh_obj(name, bm, mat)
    for i, h in enumerate(holes):
        cut = plate(f'{name}_hole{i}', h, thick + 0.01, None, z - 0.005, bev=0)
        bo = ob.modifiers.new(f'hole{i}', 'BOOLEAN')
        bo.operation = 'DIFFERENCE'
        bo.solver = 'EXACT'
        bo.object = cut
        cut.hide_render = True
        cut.hide_viewport = True
        cut['cutter'] = True
    if holes:
        _select_only(ob)
        for md in list(ob.modifiers):
            bpy.ops.object.modifier_apply(modifier=md.name)
        for o in [o for o in bpy.data.objects if o.get('cutter')]:
            bpy.data.objects.remove(o, do_unlink=True)
    smooth(ob, 30)
    if bev > 0:
        bevel(ob, bev, 2, 30)
    return ob


def place(ob, loc=(0, 0, 0), rot=(0, 0, 0)):
    ob.location = loc
    ob.rotation_euler = Euler(rot)
    return ob


def align(ob, direction, loc, roll=0.0):
    """Points the object's local +Z along `direction` and moves it to loc."""
    q = Vector((0, 0, 1)).rotation_difference(Vector(direction).normalized())
    ob.rotation_mode = 'QUATERNION'
    ob.rotation_quaternion = q @ Euler((0, 0, roll)).to_quaternion()
    ob.location = loc
    return ob


# ------------------------------------------------------------------ propeller
def blade_chord(u, root, tip):
    """Planform: narrow root, max chord ~30% span, elliptic-ish rounded tip."""
    base = root + (tip - root) * u
    bulge = 1 + 0.45 * sin(pi * min(u / 0.6, 1.0)) * (1 - u) ** 0.3
    tipr = sqrt(max(0.0, 1 - ((u - 0.82) / 0.18) ** 2)) if u > 0.82 else 1.0
    return base * bulge * max(tipr, 0.18)


def propeller(name, R, n_blades=2, hub_r=0.012, chord_root=0.05, chord_tip=0.025,
              pitch_root=36, pitch_tip=12, mat=None, hub_mat=None, t=0.08, h=0.02,
              camber=0.04, stations=18, ccw=False, spinner=True):
    """Propeller in the XY plane, axis +Z. Returns one joined object at origin."""
    parts = []
    sgn = -1 if ccw else 1
    for b in range(n_blades):
        rings = []
        for i in range(stations):
            u = i / (stations - 1)
            r = hub_r * 0.7 + (R - hub_r * 0.7) * u
            ch = blade_chord(u, chord_root, chord_tip)
            tw = radians(pitch_root + (pitch_tip - pitch_root) * u ** 0.8)
            th = t * (1.6 - 0.8 * u)  # thicker root
            ring = []
            for (xc, zc) in airfoil(th, 18, camber):
                lx = (xc - 0.35) * ch * sgn
                lz = zc * ch
                ring.append(Vector((r, lx * cos(tw) - lz * sin(tw) * sgn,
                                    lx * sin(tw) * sgn + lz * cos(tw))))
            rings.append(ring)
        bl = loft(f'{name}_b{b}', rings, mat, angle=70)
        bl.rotation_euler = (0, 0, 2 * pi * b / n_blades)
        apply_transform(bl)
        parts.append(bl)
    if spinner:
        prof = [(-h / 2, hub_r), (h / 2, hub_r), (h / 2 + hub_r * 0.5, hub_r * 0.55), (h / 2 + hub_r * 0.62, 0.0)]
    else:  # flat hub face: a washer + nut clamps it (FPV style)
        prof = [(-h / 2, hub_r * 0.92), (-h / 2 + 0.0006, hub_r), (h / 2 - 0.0006, hub_r), (h / 2, hub_r * 0.92),
                (h / 2, 0.0)]
    hub = revolve_z(f'{name}_hub', prof, hub_mat or mat)
    parts.append(hub)
    return join(parts, name)


def revolve_z(name, prof, mat, N=48, angle=60):
    """Solid of revolution about +Z. prof = [(z, r), ...]."""
    rings = [[Vector((max(r, 1e-5) * cos(2 * pi * k / N), max(r, 1e-5) * sin(2 * pi * k / N), z))
              for k in range(N)] for (z, r) in prof]
    return loft(name, rings, mat, angle=angle)


def motor(name, c, axis, r, hgt, bell_mat, base_mat, accent_mat=None, N=48, shaft_mat=None):
    """Outrunner motor: base + finned bell + cap. Returns list of objects aligned to `axis`."""
    base = revolve_z(f'{name}_base', [(0.0, r * 0.55), (0.0, r * 0.92), (hgt * 0.30, r * 0.95), (hgt * 0.30, r * 0.5)], base_mat, N)
    bell = revolve_z(f'{name}_bell', [(hgt * 0.30, r * 0.99), (hgt * 0.92, r), (hgt, r * 0.86), (hgt * 1.02, r * 0.35),
                                      (hgt * 1.02, 0.0)], bell_mat, N)
    objs = [base, bell]
    if accent_mat is not None:
        objs.append(revolve_z(f'{name}_ring', [(hgt * 0.30, r * 1.005), (hgt * 0.42, r * 1.005)], accent_mat, N))
    shaft = revolve_z(f'{name}_shaft', [(hgt, r * 0.12), (hgt * 1.25, r * 0.12), (hgt * 1.26, 0.0)], shaft_mat or base_mat, 16)
    objs.append(shaft)
    for o in objs:
        align(o, axis, c)
        apply_transform(o, loc=True)
    return objs


# ------------------------------------------------------------------ hardware details
def _bvh(target):
    from mathutils.bvhtree import BVHTree
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    ev = target.evaluated_get(dg)
    me = ev.to_mesh()
    mw = target.matrix_world
    verts = [mw @ v.co for v in me.vertices]
    polys = [tuple(p.vertices) for p in me.polygons]
    ev.to_mesh_clear()
    return BVHTree.FromPolygons(verts, polys)


_BVH_CACHE = {}


def surface_hit(target, origin, direction):
    """World-space ray cast against the evaluated mesh. Returns (point, normal) or None."""
    key = target.name
    if key not in _BVH_CACHE:
        _BVH_CACHE[key] = _bvh(target)
    loc, nrm, _, _ = _BVH_CACHE[key].ray_cast(Vector(origin), Vector(direction).normalized())
    if loc is None:
        return None
    if nrm.dot(Vector(direction)) > 0:
        nrm = -nrm
    return loc, nrm


def fastener(name, loc, normal, head_mat, socket_mat, r=0.0016, h=0.0005, kind='socket'):
    """Low button-head screw seated on a surface: domed head + hex socket (or Phillips-free
    torx-like round socket). Built along +Z then aligned to the surface normal."""
    head = revolve_z(f'{name}_h', [(-0.0002, r), (h * 0.35, r), (h * 0.8, r * 0.82), (h, r * 0.45),
                                   (h, 0.0)], head_mat, N=24, angle=70)
    sock = revolve_z(f'{name}_s', [(h * 0.4, r * 0.42), (h * 1.02, r * 0.42), (h * 1.02, 0.0)],
                     socket_mat, N=6 if kind == 'socket' else 16, angle=10)
    o = join([head, sock], name)
    align(o, normal, loc)
    apply_transform(o, loc=True)
    return o


def screws_on(target, rays, head_mat, socket_mat, r=0.0016, name='screw'):
    """rays: list of (origin, direction). Places one fastener where each ray hits target."""
    out = []
    for k, (org, d) in enumerate(rays):
        hit = surface_hit(target, org, d)
        if hit:
            out.append(fastener(f'{name}{k}', hit[0], hit[1], head_mat, socket_mat, r=r))
    return out


def cut(ob, cutters, solver='EXACT'):
    """Boolean difference of each cutter object from ob (modifiers applied, cutters removed)."""
    for i, c in enumerate(cutters):
        bo = ob.modifiers.new(f'cut{i}', 'BOOLEAN')
        bo.operation = 'DIFFERENCE'
        bo.solver = solver
        bo.object = c
    _select_only(ob)
    for md in list(ob.modifiers):
        if md.type == 'BOOLEAN':
            bpy.ops.object.modifier_apply(modifier=md.name)
    for c in cutters:
        bpy.data.objects.remove(c, do_unlink=True)
    return ob


def slot_cutter(p0, p1, width, zlo, zhi, name='slot'):
    """Thin vertical slab between 2D points p0, p1 (XY), used to cut hinge gaps."""
    a, b = Vector(p0), Vector(p1)
    d = (b - a).normalized()
    n = Vector((-d.y, d.x)) * (width / 2)
    a2, b2 = a - d * 0.0005, b + d * 0.0005
    pts = [tuple(a2 - n), tuple(b2 - n), tuple(b2 + n), tuple(a2 + n)]
    return plate(name, pts, zhi - zlo, None, z=zlo, bev=0)


def control_surface(ob, hinge, inner, outer, width=0.0012, zr=(-0.2, 0.2)):
    """Cuts a hinge gap along `hinge` (two XY points) plus two chordwise end gaps
    (inner/outer: pairs of XY points from hinge to past the trailing edge)."""
    cs = [slot_cutter(hinge[0], hinge[1], width, *zr, name='hinge_cut'),
          slot_cutter(inner[0], inner[1], width, *zr, name='end_cut0'),
          slot_cutter(outer[0], outer[1], width, *zr, name='end_cut1')]
    cut(ob, cs)
    return ob

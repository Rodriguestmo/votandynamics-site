"""Votan C-UAS interceptor (original design, class of vertical bullet-body quad interceptors).
Ogive body on the thrust axis with a forward-looking camera window at the tip, four short
swept wings in X carrying the motor nacelles at their tips, props at the base pushing along
the body axis, four tail legs that form the vertical-launch stand. Matte black composite.
External appearance only. Dimensions: specs/cuas.md."""
import os
import sys
from math import cos, radians, sin, sqrt

from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *  # noqa: E402,F403

R_POD = 0.150        # rotor axis distance from body axis
PROP_R = 0.080       # 6.3 inch
WINGS = (45, 135, 225, 315)
LEGS = (0, 90, 180, 270)
X_TAIL, X_CYL0, X_CYL1, X_TIP = -0.205, -0.120, 0.070, 0.300
R_BODY = 0.056


def roll_about_x(ob, deg):
    ob.rotation_euler = (radians(deg), 0, 0)
    apply_transform(ob)
    return ob


def radial(rl):
    return Vector((0, cos(radians(rl)), sin(radians(rl))))


def body_profile():
    """(x, r) from tail to tip: boat-tail, cylinder, tangent ogive (blunted for the window)."""
    pts = [(X_TAIL, 0.026), (X_TAIL + 0.004, 0.031), (-0.192, 0.0345), (-0.160, 0.0465), (-0.135, 0.0530),
           (X_CYL0, R_BODY)]
    L = X_TIP - X_CYL1
    rho = (R_BODY ** 2 + L ** 2) / (2 * R_BODY)
    for k in range(1, 25):
        x = X_CYL1 + (L * 0.80) * k / 24
        dx = x - X_CYL1
        r = sqrt(max(rho ** 2 - dx ** 2, 0)) + R_BODY - rho
        pts.append((x, r))
    return pts


def build(P):
    blk = composite_black('cuas_body')
    blk_w = composite_black('cuas_wing', rough=0.46)
    body_mat = add_seams(composite_black('cuas_shell'), [0.070, -0.020, -0.120], axis=0, width=0.0009,
                         darken=0.2, depth=0.4)
    black = P['black']
    bell = anodized('cuas_bell', (0.025, 0.026, 0.028), 0.35)
    copper = metal('copper_winding', (0.75, 0.38, 0.20), 0.45)
    screw_mat = metal('cuas_screw', (0.30, 0.31, 0.32), 0.38)
    sock = principled('cuas_socket', (0.008, 0.008, 0.009), rough=0.6)
    prop_mat = P['carbon']

    # ---- body (one loft; the three section joints are seams in the shell material)
    prof = body_profile()
    body = revolve_x('body', [(X_TAIL - 0.0005, 0.0)] + prof, body_mat, N=96, caps=(False, True))
    tip_x, tip_r = prof[-1]
    # forward-looking camera: bezel, flat window (IOR 1.52, 2 mm), lens behind it
    revolve_x('cam_bezel', [(tip_x - 0.002, tip_r + 0.0004), (tip_x + 0.0035, tip_r - 0.0012),
                            (tip_x + 0.0035, tip_r - 0.0040), (tip_x + 0.0010, tip_r - 0.0040)],
              metal('cuas_bezel', (0.42, 0.43, 0.45), 0.3), N=64, caps=(False, False))
    rw = tip_r - 0.0038  # domed window (spherical cap), 1.5 mm wall
    dome = [(tip_x + 0.0010 + rw * 0.55 * sin(radians(90 * k / 12)), rw * cos(radians(90 * k / 12)))
            for k in range(13)]
    inner = [(x - 0.0015, max(r - 0.0015, 0.0)) for (x, r) in reversed(dome)]
    revolve_x('cam_window', [(tip_x + 0.0010, rw - 0.0015)] + dome + inner[1:], glass_clear('cuas_window'),
              N=64, caps=(False, False))
    revolve_x('cam_lens', [(tip_x - 0.006, 0.0), (tip_x - 0.006, 0.0075), (tip_x - 0.0005, 0.0068),
                           (tip_x + 0.0002, 0.0045), (tip_x + 0.0004, 0.0)], P['lens'], N=48)

    # ---- swept wings + nacelles + motors + props
    for i, rl in enumerate(WINGS):
        st = []
        for y in (0.040, 0.080, 0.120, R_POD - 0.012):
            u = (y - 0.040) / (R_POD - 0.052)
            # LE swept back 52 deg; root chord 150 mm -> tip 62 mm
            st.append(dict(y=y, chord=0.150 - 0.088 * u, le=-0.020 - 0.070 * u, z=0.0, t=0.075 - 0.015 * u))
        wg = roll_about_x(wing(f'wing{i}', st, blk_w, N=28), rl)
        bevel(wg, 0.0006, 2, 40)
        # nacelle: cylinder with a pointed cone nose, motor at the base
        nac = revolve_x(f'nacelle{i}', [(-0.192, 0.0), (-0.192, 0.0200), (-0.186, 0.0215), (-0.090, 0.0215),
                                       (-0.060, 0.0185), (-0.035, 0.0120), (-0.018, 0.0050), (-0.014, 0.0)],
                        blk, N=48)
        nac.location = (0, R_POD, 0)
        apply_transform(nac, loc=True)
        roll_about_x(nac, rl)
        c = (-0.192, R_POD * cos(radians(rl)), R_POD * sin(radians(rl)))
        motor(f'motor{i}', c, (-1, 0, 0), 0.0150, 0.017, bell, P['steel_dark'], accent_mat=copper,
              shaft_mat=P['metal'])
        p = propeller(f'prop{i}', PROP_R, 2, hub_r=0.0075, chord_root=0.016, chord_tip=0.010,
                      pitch_root=34, pitch_tip=14, mat=prop_mat, hub_mat=prop_mat, t=0.06, h=0.007,
                      camber=0.05, ccw=(i % 2 == 1), spinner=False)
        align(p, (-1, 0, 0), (c[0] - 0.0215, c[1], c[2]), roll=radians(rl + 90 + 25 * (i % 2)))
        apply_transform(p, loc=True)
        tube(f'washer{i}', (c[0] - 0.0250, c[1], c[2]), (c[0] - 0.0260, c[1], c[2]), 0.0055, P['metal'], N=32)
        tube(f'prop_nut{i}', (c[0] - 0.0260, c[1], c[2]), (c[0] - 0.0305, c[1], c[2]), 0.0045,
             P['steel_dark'], N=6)
        # nacelle access seam + 2 screws, wing root fairing screws
        r = radial(rl)
        n = Vector((0, -r.z, r.y))
        for dx in (-0.160, -0.105):
            org = Vector((dx, 0, 0)) + r * R_POD + n * 0.08
            screws_on(nac, [(tuple(org), tuple(-n))], screw_mat, sock, r=0.0013, name=f'nac_screw{i}_')
        for dx in (-0.150, -0.110, -0.070):
            org = Vector((dx, 0, 0)) + r * 0.050 + n * 0.08
            screws_on(wg, [(tuple(org), tuple(-n))], screw_mat, sock, r=0.0012, name=f'wing_screw{i}_')
        # factory marking on the visible face of each wing, reading outboard
        V = Vector((1, 0, 0))
        mid = Vector((-0.112, 0, 0)) + r * 0.090
        for sg in (1, -1):  # both faces, so every 3/4 view shows markings
            hit = surface_hit(wg, tuple(mid + sg * n * 0.05), tuple(-sg * n))
            if hit:
                Nn = hit[1]
                U = V.cross(Nn)
                marking(f'mark_wing{i}_{sg}', tuple(hit[0]), (tuple(U), tuple(V), tuple(Nn)), 0.052, wg)

    # ---- tail legs (launch stand): swept fin + rubber foot
    for i, rl in enumerate(LEGS):
        st = []
        for y in (0.020, 0.045, 0.068):
            u = (y - 0.020) / 0.048
            st.append(dict(y=y, chord=0.085 - 0.050 * u, le=-0.150 - 0.085 * u, z=0.0, t=0.08))
        leg = roll_about_x(wing(f'leg{i}', st, blk, N=24), rl)
        bevel(leg, 0.0005, 2, 40)
        foot = tube(f'foot{i}', (-0.2560, 0.0675, 0.0), (-0.2680, 0.0675, 0.0), 0.0055, P['rubber'], N=24,
                    bevel_w=0.0015)
        roll_about_x(foot, rl)

    # ---- section joints: 6 radial screws per seam, staggered off the wings and legs
    rays = []
    for xs in (0.070, -0.020, -0.120):
        for rl in (22.5, 67.5, 112.5, 157.5, 202.5, 247.5, 292.5, 337.5):
            d = radial(rl)
            rays.append(((xs - 0.0045, 0.3 * d.y, 0.3 * d.z), (0, -d.y, -d.z)))
    screws_on(body, rays, screw_mat, sock, r=0.0015, name='body_screw')
    # battery hatch (between the forward joints) + charge port, datalink stubs
    rl = 90
    panel_line('hatch', (0.025, 0.0, R_BODY + 0.0002), ((1, 0, 0), (0, 1, 0), (0, 0, 1)), 0.070, 0.044, body,
               radius=0.005, opacity=0.6)
    rays = [((x, y, 0.3), (0, 0, -1)) for x in (-0.002, 0.052) for y in (-0.016, 0.016)]
    screws_on(body, rays, screw_mat, sock, r=0.0013, name='hatch_screw')
    panel_line('port', (0.025, 0.0, -R_BODY - 0.0002), ((1, 0, 0), (0, -1, 0), (0, 0, -1)), 0.026, 0.016, body,
               radius=0.003, opacity=0.6)
    for s in (-1, 1):
        tube(f'ant_base{s}', (-0.060, 0.0, s * (R_BODY - 0.002)), (-0.060, 0.0, s * (R_BODY + 0.004)), 0.0042,
             P['steel_dark'], N=24, bevel_w=0.0006)
        tube(f'ant{s}', (-0.060, 0.0, s * (R_BODY + 0.004)), (-0.010, 0.0, s * (R_BODY + 0.007)), 0.0028,
             black, N=16, r1=0.0024)
    # factory marking on the body, reading from tail to nose (vertical in the stand pose)
    for k, rl in enumerate((0, 180)):
        d = radial(rl)
        Nn = Vector((0, d.y, d.z))
        U = Vector((1, 0, 0))
        V = Nn.cross(U)
        marking(f'mark_body{k}', (-0.070, (R_BODY + 0.0003) * d.y, (R_BODY + 0.0003) * d.z),
                (tuple(U), tuple(V), tuple(Nn)), 0.088, body)

    return dict(
        # stands on its tail legs (the vertical-launch stand): real contact shadow
        floor_gap=0.0,
        wire=0.0010,
        shadow=0.65,
        soft=0.85,
        hero={'4x5': dict(az=90, el=16, pose=(0, -90, 0), fill=(0.70, 0.84), lens=110),
              '16x10': dict(az=62, el=22, pose=(0, -90, 0), fill=(0.70, 0.84), lens=110)},
    )


run('cuas', build)

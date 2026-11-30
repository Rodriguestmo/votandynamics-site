"""Votan OWA, tube-launched (original design, class of tube-launched loitering UAS).
Cylindrical body sized for a launch tube, one-piece swing wing on a dorsal pivot (stowed along
the body in the tube, swung 90 deg after launch), four folding tail fins in X with hinge
knuckles, folding 2-blade pusher prop, chin EO window. Matte black composite.
External appearance only. Dimensions: specs/owa.md."""
import os
import sys
from math import cos, radians, sin, sqrt

from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *  # noqa: E402,F403

R_BODY = 0.060                  # 120 mm body, fits a ~130 mm launch tube
X_NOSE, X_CYL, X_BT, X_TAIL = 0.310, 0.170, -0.235, -0.300
SPAN_H = 0.480                  # 0.96 m span (half span < body length: stows along the body)
X_PIVOT = 0.025
FINS = (45, 135, 225, 315)


def radial(rl):
    return Vector((0, cos(radians(rl)), sin(radians(rl))))


def body_profile():
    pts = [(X_TAIL, 0.030), (X_TAIL + 0.004, 0.034), (-0.280, 0.043), (-0.260, 0.052), (X_BT, 0.0585),
           (X_BT + 0.020, R_BODY)]
    L = X_NOSE - X_CYL
    rho = (R_BODY ** 2 + L ** 2) / (2 * R_BODY)
    for k in range(0, 25):
        x = X_CYL + L * 0.97 * k / 24
        dx = x - X_CYL
        pts.append((x, sqrt(max(rho ** 2 - dx ** 2, 0)) + R_BODY - rho))
    return pts


def build(P):
    shell = add_seams(composite_black('owa_shell'), [0.170, 0.060, -0.120, -0.235], axis=0, width=0.0009,
                      darken=0.2, depth=0.4)
    blk = composite_black('owa_parts')
    wing_mat = composite_black('owa_wing', rough=0.46)
    black = P['black']
    bell = anodized('owa_bell', (0.025, 0.026, 0.028), 0.35)
    screw_mat = metal('owa_screw', (0.30, 0.31, 0.32), 0.38)
    sock = principled('owa_socket', (0.008, 0.008, 0.009), rough=0.6)

    prof = body_profile()
    body = revolve_x('body', [(X_TAIL - 0.0005, 0.0)] + prof + [(prof[-1][0] + 0.0004, 0.0)], shell, N=96,
                     caps=(False, False))

    # ---- chin EO window: flat glass in a bezel on the lower nose, sensor behind it
    xw, rl_w = 0.235, 270
    hit = surface_hit(body, (xw, 0, -0.3), (0, 0, 1))
    n = hit[1]
    bz = revolve_z('eo_bezel', [(-0.002, 0.0170), (0.0012, 0.0170), (0.0016, 0.0140), (0.0004, 0.0130),
                                (0.0004, 0.0)], P['steel_dark'], N=48)
    align(bz, n, hit[0])
    apply_transform(bz, loc=True)
    gw = revolve_z('eo_window', [(0.0, 0.0131), (0.0008, 0.0131), (0.0009, 0.0)], glass_clear('owa_window'), N=48)
    align(gw, n, hit[0] + n * 0.0004)
    apply_transform(gw, loc=True)
    ln = sphere('eo_lens', (0, 0, 0), 0.0075, P['lens'], scale=(1, 1, 0.45))
    align(ln, n, hit[0] - n * 0.002)
    apply_transform(ln, loc=True)

    # ---- dorsal pivot + one-piece swing wing (deployed), ailerons with hinge gaps
    zt = R_BODY - 0.003
    pv = revolve_z('pivot_base', [(zt - 0.004, 0.030), (zt + 0.006, 0.029), (zt + 0.008, 0.026)], blk, N=64)
    pv.location = (X_PIVOT, 0, 0)
    apply_transform(pv, loc=True)
    zw = zt + 0.008 + 0.0055   # wing chord line (wing sits on the pivot)
    st = []
    for y in (-SPAN_H, -0.44, -0.30, -0.12, 0.0, 0.12, 0.30, 0.44, SPAN_H):
        u = abs(y) / SPAN_H
        c = 0.088 - 0.022 * u
        if abs(y) > 0.44:
            c *= 0.80
        st.append(dict(y=y, chord=c, le=X_PIVOT + 0.040 - 0.010 * u, z=zw, t=0.10, camber=0.02))
    wg = wing('wing', st, wing_mat, N=28)
    for sg in (-1, 1):
        y0, y1 = 0.20, 0.42

        def le(y):
            return X_PIVOT + 0.040 - 0.010 * y / SPAN_H

        def ch(y):
            return 0.088 - 0.022 * y / SPAN_H
        h0 = (le(y0) - 0.72 * ch(y0), sg * y0)
        h1 = (le(y1) - 0.72 * ch(y1), sg * y1)
        control_surface(wg, (h0, h1), (h0, (le(y0) - 1.1 * ch(y0), sg * y0)),
                        (h1, (le(y1) - 1.1 * ch(y1), sg * y1)), width=0.0012, zr=(zw - 0.03, zw + 0.03))
    bevel(wg, 0.0006, 2, 50)
    tube('pivot_bolt', (X_PIVOT, 0, zw + 0.004), (X_PIVOT, 0, zw + 0.008), 0.010, P['steel_dark'], N=6,
         bevel_w=0.0006)

    # ---- folding tail fins (X): hinge knuckle on the body, fin, root fairing
    for i, rl in enumerate(FINS):
        r = radial(rl)
        stt = []
        for y in (R_BODY - 0.004, R_BODY + 0.035, R_BODY + 0.070):
            u = (y - R_BODY) / 0.070
            stt.append(dict(y=y, chord=0.070 - 0.022 * u, le=-0.165 - 0.045 * u, z=0.0, t=0.08))
        fn = wing(f'fin{i}', stt, blk, N=22)
        fn.rotation_euler = (radians(rl), 0, 0)
        apply_transform(fn)
        bevel(fn, 0.0005, 2, 50)
        for xk in (-0.172, -0.212):
            k = tube(f'knuckle{i}', (xk, 0, 0), (xk - 0.016, 0, 0), 0.0042, P['steel_dark'], N=20, bevel_w=0.0006)
            k.location = r * (R_BODY + 0.002)
            apply_transform(k, loc=True)

    # ---- pusher motor + folding 2-blade prop (yoke with hinge pins), parked horizontal
    motor('motor', (X_TAIL, 0, 0), (-1, 0, 0), 0.022, 0.020, bell, P['steel_dark'], shaft_mat=P['metal'])
    xh = X_TAIL - 0.020 - 0.012
    revolve_x('prop_yoke', [(xh + 0.010, 0.0), (xh + 0.010, 0.016), (xh - 0.010, 0.016), (xh - 0.018, 0.009),
                            (xh - 0.021, 0.0)], blk, N=48)
    for s_ in (-1, 1):
        tube('hinge_pin', (xh, s_ * 0.020, -0.010), (xh, s_ * 0.020, 0.010), 0.0028, P['metal'], N=16)
    p = propeller('prop', 0.100, 2, hub_r=0.016, chord_root=0.020, chord_tip=0.014, pitch_root=34, pitch_tip=14,
                  mat=P['carbon'], hub_mat=P['carbon'], t=0.07, h=0.010, spinner=False)
    align(p, (-1, 0, 0), (xh, 0, 0), roll=radians(90))
    apply_transform(p, loc=True)

    # ---- details: blade antenna, section screws, umbilical/charge cover, pitot-free nose
    ant = wing('antenna', [dict(y=R_BODY - 0.004, chord=0.032, le=-0.075, z=0.0, t=0.16),
                           dict(y=R_BODY + 0.030, chord=0.016, le=-0.095, z=0.0, t=0.14)], black, N=20)
    ant.rotation_euler = (radians(90), 0, 0)
    apply_transform(ant)
    rays = []
    for xs in (0.170, 0.060, -0.120):
        for rl in (0, 60, 120, 180, 240, 300):
            d = radial(rl + 30)
            rays.append(((xs - 0.0045, 0.3 * d.y, 0.3 * d.z), (0, -d.y, -d.z)))
    screws_on(body, rays, screw_mat, sock, r=0.0015, name='body_screw')
    panel_line('umbilical', (-0.050, 0.0, -R_BODY - 0.0002), ((1, 0, 0), (0, -1, 0), (0, 0, -1)), 0.050, 0.030,
               body, radius=0.004, opacity=0.6)
    rays = [((x, y, -0.3), (0, 0, 1)) for x in (-0.068, -0.032) for y in (-0.010, 0.010)]
    screws_on(body, rays, screw_mat, sock, r=0.0012, name='umb_screw')

    # ---- factory markings: body flanks + wing tops
    for sg in (-1, 1):
        hit = surface_hit(body, (0.115, sg * 0.3, -0.004), (0, -sg, 0))
        U = Vector((1, 0, 0)) if sg < 0 else Vector((-1, 0, 0))
        marking(f'mark_body{sg}', tuple(hit[0]), (tuple(U), (0, 0, 1), tuple(hit[1])), 0.090, body)
        yl = sg * 0.30
        hit = surface_hit(wg, (X_PIVOT + 0.040 - 0.45 * 0.078, yl, 0.3), (0, 0, -1))
        if hit:
            marking(f'mark_wing{sg}', tuple(hit[0]), ((0, -1, 0), (1, 0, 0), tuple(hit[1])), 0.105, wg)

    return dict(
        # rests on the two lower tail fins and the nose, nose slightly down
        floor_gap=0.0,
        wire=0.0006,
        shadow=0.65,
        soft=0.85,
        pose=(0, 2.4, 0),
        hero={'4x5': dict(az=-38, el=30, pose=(0, 2.4, 0), fill=(0.90, 0.66), lens=100),
              '16x10': dict(az=-30, el=24, pose=(0, 2.4, 0), fill=(0.84, 0.80), lens=100)},
    )


run('owa', build)

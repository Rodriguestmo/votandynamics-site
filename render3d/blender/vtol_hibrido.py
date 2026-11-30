"""Votan VTOL hybrid (original design, class of quadplane mapping/ISR VTOL UAS).
High straight tapered wing on a pod fuselage, two carbon booms carrying four lift rotors,
inverted-V tail joining the boom ends, pusher cruise propeller at the fuselage tail,
stabilized EO/IR ball under the nose, four landing legs. Matte black composite.
Dimensions: specs/vtol_hibrido.md."""
import os
import sys
from math import atan2, degrees, radians, sqrt

from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *  # noqa: E402,F403

SPAN_H = 1.20                 # half span (2.40 m)
Y_BOOM, Z_BOOM, R_BOOM = 0.42, 0.080, 0.0125
X_BOOM0, X_BOOM1 = 0.62, -1.02
X_ROT_F, X_ROT_R = 0.60, -0.62
PROP_R = 0.1905               # 15 inch lift props
PUSH_R = 0.165                # 13 inch pusher
Z_WING = 0.112                # wing chord-line height at the root
Z_GROUND = -0.172
TAIL_H = 0.26                 # apex height above the booms


def wing_le(y):
    return 0.205 - 0.020 * abs(y) / SPAN_H


def wing_chord(y):
    return 0.290 - 0.105 * abs(y) / SPAN_H


def wing_z(y):
    return Z_WING + abs(y) * 0.035  # 2 deg dihedral


def build(P):
    shell = add_seams(composite_black('vtol_shell'), [0.30, -0.20], axis=0, width=0.0011, darken=0.2, depth=0.4)
    wing_mat = add_seams(composite_black('vtol_wing', rough=0.46), [0.50, -0.50], axis=1, width=0.0011,
                         darken=0.2, depth=0.4)
    blk = composite_black('vtol_parts')
    carbon, black = P['carbon'], P['black']
    bell = anodized('vtol_bell', (0.025, 0.026, 0.028), 0.35)
    copper = metal('copper_winding', (0.75, 0.38, 0.20), 0.45)
    screw_mat = metal('vtol_screw', (0.30, 0.31, 0.32), 0.38)
    sock = principled('vtol_socket', (0.008, 0.008, 0.009), rough=0.6)

    # ---- pod fuselage (tail -> nose), flat-ish bottom
    body = fuselage('body', [
        (-0.500, 0.026, 0.026, 0.022, 2.0),
        (-0.440, 0.040, 0.044, 0.020, 2.2),
        (-0.260, 0.068, 0.074, 0.016, 2.5, 0.064),
        (0.000, 0.085, 0.094, 0.010, 2.7, 0.080),
        (0.200, 0.085, 0.092, 0.006, 2.7, 0.080),
        (0.380, 0.072, 0.076, -0.004, 2.5, 0.068),
        (0.500, 0.047, 0.050, -0.012, 2.2, 0.046),
        (0.555, 0.016, 0.018, -0.016, 2.0),
        (0.566, 0.003, 0.003, -0.016, 2.0),
    ], shell, samples=90, N=64)

    # ---- high wing, one piece tip to tip, ailerons cut with real hinge gaps
    ys = [0.0, 0.10, 0.25, 0.42, 0.50, 0.62, 0.80, 0.95, 1.06, 1.14, SPAN_H]
    st = []
    for y in [-v for v in reversed(ys[1:])] + ys:
        u = abs(y) / SPAN_H
        st.append(dict(y=y, chord=wing_chord(y), le=wing_le(y), z=wing_z(y), twist=-1.5 * u,
                       t=0.135 - 0.025 * u, camber=0.035))
    wg = wing('wing', st, wing_mat, N=34)
    for sg in (-1, 1):
        y0, y1 = 0.64, 1.10
        h0 = (wing_le(y0) - 0.74 * wing_chord(y0), sg * y0)
        h1 = (wing_le(y1) - 0.74 * wing_chord(y1), sg * y1)
        e0 = (wing_le(y0) - 1.05 * wing_chord(y0), sg * y0)
        e1 = (wing_le(y1) - 1.05 * wing_chord(y1), sg * y1)
        control_surface(wg, (h0, h1), (h0, e0), (h1, e1), width=0.0014, zr=(0.0, 0.25))
    bevel(wg, 0.0008, 2, 50)
    # rounded wing tip fairings
    for sg in (-1, 1):
        y = sg * SPAN_H
        cap = fuselage('tip_cap', [(wing_le(y) + 0.002, 0.004, 0.006, 0, 2.0),
                                   (wing_le(y) - 0.04, 0.010, 0.016, 0, 2.0),
                                   (wing_le(y) - 0.15, 0.008, 0.010, 0, 2.0),
                                   (wing_le(y) - wing_chord(y) + 0.004, 0.002, 0.002, 0, 2.0)], blk,
                       samples=24, N=32)
        cap.location = (0, y, wing_z(y))
        apply_transform(cap, loc=True)
    # wing-fuselage saddle fairing
    fuselage('saddle', [(0.24, 0.010, 0.010, Z_WING - 0.012, 2.0), (0.18, 0.090, 0.022, Z_WING - 0.010, 3.0),
                        (-0.04, 0.092, 0.024, Z_WING - 0.010, 3.0), (-0.12, 0.020, 0.010, Z_WING - 0.012, 2.0)],
             blk, samples=30, N=48)

    # ---- booms, pylons, lift rotors, legs
    for sg in (-1, 1):
        y = sg * Y_BOOM
        tube('boom', (X_BOOM0, y, Z_BOOM), (X_BOOM1, y, Z_BOOM), R_BOOM, carbon, N=40, bevel_w=0.0008)
        for xe in (X_BOOM0, X_BOOM1):
            tube('boom_cap', (xe, y, Z_BOOM), (xe + (0.006 if xe > 0 else -0.006), y, Z_BOOM), R_BOOM * 0.92, blk,
                 N=40, bevel_w=0.0015)
        # pylon fairing boom -> wing underside
        pyl = fuselage('pylon', [(0.26, 0.004, 0.006, Z_BOOM + 0.012, 2.0), (0.19, 0.018, 0.024, Z_BOOM + 0.014, 2.4),
                                 (-0.05, 0.018, 0.024, Z_BOOM + 0.014, 2.4), (-0.13, 0.004, 0.006, Z_BOOM + 0.010, 2.0)],
                       blk, samples=24, N=40)
        pyl.location = (0, y, 0)
        apply_transform(pyl, loc=True)
        for x in (0.20, -0.02):
            fastener('pylon_bolt', (x, y + sg * 0.0185, Z_BOOM + 0.014), (0, sg, 0), screw_mat, sock, r=0.0024)
        for xr in (X_ROT_F, X_ROT_R):
            # clamp block around the boom + vertical motor pod
            box('clamp', (xr, y, Z_BOOM), (0.050, 0.034, 0.030), blk, bev=0.004)
            for dx in (-0.016, 0.016):
                fastener('clamp_bolt', (xr + dx, y + sg * 0.017, Z_BOOM - 0.006), (0, sg, 0), screw_mat, sock,
                         r=0.0022)
            pod = revolve_z('motor_pod', [(Z_BOOM + 0.012, 0.022), (Z_BOOM + 0.040, 0.024), (Z_BOOM + 0.046, 0.022)],
                            blk, N=40)
            pod.location = (xr, y, 0)
            apply_transform(pod, loc=True)
            zm = Z_BOOM + 0.046
            motor('lift_motor', (xr, y, zm), (0, 0, 1), 0.0245, 0.030, bell, P['steel_dark'], accent_mat=copper,
                  shaft_mat=P['metal'])
            front = xr > 0
            p = propeller('lift_prop', PROP_R, 2, hub_r=0.016, chord_root=0.034, chord_tip=0.020,
                          pitch_root=28, pitch_tip=10, mat=carbon, hub_mat=carbon, t=0.065, h=0.014,
                          ccw=(sg > 0) == front, spinner=False)
            # parked fore-aft along the boom (cruise, low drag)
            p.location = (xr, y, zm + 0.030 + 0.009)
            apply_transform(p, loc=True)
            hz = zm + 0.030 + 0.016
            tube('prop_nut', (xr, y, hz), (xr, y, hz + 0.008), 0.0065, P['steel_dark'], N=6)
        # landing legs: carbon tube from the boom to a rubber foot, slight outward splay
        for xl in (0.40, -0.40):
            top = (xl, y, Z_BOOM - R_BOOM * 0.6)
            bot = (xl, y, Z_GROUND + 0.012)
            box('leg_mount', (xl, y, Z_BOOM - 0.004), (0.036, 0.030, 0.026), blk, bev=0.004)
            tube('leg', top, bot, 0.0105, carbon, N=24)
            tube('foot', (bot[0], bot[1], Z_GROUND + 0.016), (bot[0], bot[1], Z_GROUND), 0.014, P['rubber'], N=32,
                 bevel_w=0.004)

    # ---- inverted-V tail joining the boom ends: fixed stabilizer + ruddervator with a gap
    ang = atan2(TAIL_H, Y_BOOM)
    L = sqrt(TAIL_H ** 2 + Y_BOOM ** 2)
    for sg in (-1, 1):
        for part in ('stab', 'rudvat'):
            stt = []
            for k, s_ in enumerate((0.012, L * 0.5, L - 0.014)):
                u = s_ / L
                ch = 0.185 - 0.035 * u
                le = -0.850 - 0.020 * u
                if part == 'stab':
                    stt.append(dict(y=s_, chord=ch * 0.70, le=le, z=0.0, t=0.105))
                else:
                    inset = 0.014 if k == 0 else (-0.014 if k == 2 else 0.0)
                    stt.append(dict(y=s_ + inset, chord=ch * 0.30 - 0.003, le=le - ch * 0.70 - 0.003, z=0.0,
                                    t=0.12))
            surf = wing(f'tail_{part}', stt, blk, N=24)
            th = (180 - degrees(ang)) if sg > 0 else degrees(ang)
            surf.rotation_euler = (radians(th), 0, 0)
            surf.location = (0, sg * Y_BOOM, Z_BOOM)
            apply_transform(surf, loc=True)
        box('tail_root', (-0.94, sg * Y_BOOM, Z_BOOM + 0.008), (0.16, 0.026, 0.020), blk, bev=0.005)
    box('tail_apex', (-0.94, 0.0, Z_BOOM + TAIL_H - 0.004), (0.15, 0.030, 0.016), blk, bev=0.005)

    # ---- pusher motor + cruise propeller (parked horizontal)
    pm = revolve_x('pusher_mount', [(-0.496, 0.0), (-0.496, 0.026), (-0.515, 0.026), (-0.515, 0.0)], blk, N=40)
    pm.location = (0, 0, 0.022)
    apply_transform(pm, loc=True)
    motor('push_motor', (-0.515, 0, 0.022), (-1, 0, 0), 0.024, 0.026, bell, P['steel_dark'], accent_mat=copper,
          shaft_mat=P['metal'])
    pp = propeller('push_prop', PUSH_R, 2, hub_r=0.014, chord_root=0.030, chord_tip=0.018, pitch_root=38,
                   pitch_tip=16, mat=carbon, hub_mat=carbon, t=0.065, h=0.012, spinner=True)
    align(pp, (-1, 0, 0), (-0.515 - 0.026 - 0.010, 0, 0.022), roll=radians(90))
    apply_transform(pp, loc=True)

    # ---- EO/IR ball under the nose: mount, yoke, ball, window
    xg, zb = 0.400, -0.062
    gm = revolve_z('gimbal_mount', [(zb + 0.006, 0.034), (zb - 0.010, 0.032), (zb - 0.014, 0.028)], blk, N=48)
    gm.location = (xg, 0, 0)
    apply_transform(gm, loc=True)
    for s_ in (-1, 1):
        box('yoke', (xg, s_ * 0.040, zb - 0.034), (0.028, 0.008, 0.050), blk, bev=0.003)
    zc = zb - 0.052
    sphere('gimbal_ball', (xg, 0, zc), 0.034, blk)
    tube('gimbal_axle', (xg, -0.044, zc), (xg, 0.044, zc), 0.009, P['steel_dark'], N=24)
    d = Vector((0.94, 0, -0.34)).normalized()
    gw = revolve_z('gimbal_window', [(0.0, 0.0165), (0.004, 0.0155), (0.005, 0.0)], P['glass'], N=48)
    align(gw, d, Vector((xg, 0, zc)) + d * 0.0305)
    apply_transform(gw, loc=True)
    gl = sphere('gimbal_lens', (0, 0, 0), 0.010, P['lens'], scale=(1, 1, 0.45))
    align(gl, d, Vector((xg, 0, zc)) + d * 0.0325)
    apply_transform(gl, loc=True)

    # ---- top details: GNSS puck, two datalink whips, hatch, nose cooling inlets, pitot
    hit = surface_hit(wg, (0.03, 0, 0.5), (0, 0, -1))
    zg = hit[0].z if hit else wing_z(0) + 0.02
    tube('gnss', (0.03, 0, zg - 0.004), (0.03, 0, zg + 0.012), 0.036, blk, N=48, bevel_w=0.004)
    for s_ in (-1, 1):
        tube('whip_base', (-0.22, s_ * 0.035, 0.080), (-0.22, s_ * 0.035, 0.096), 0.005, P['steel_dark'], N=24)
        tube('whip', (-0.22, s_ * 0.035, 0.096), (-0.24, s_ * 0.040, 0.190), 0.0030, black, N=16, r1=0.0024)
    panel_line('hatch', (0.36, 0.0, 0.077), ((1, 0, 0), (0, 1, 0), (0, 0, 1)), 0.15, 0.10, body, radius=0.012,
               opacity=0.6)
    rays = [((x, yy, 0.4), (0, 0, -1)) for x in (0.300, 0.420) for yy in (-0.038, 0.038)]
    screws_on(body, rays, screw_mat, sock, r=0.0026, name='hatch_screw')
    for s_ in (-1, 1):
        hit = surface_hit(body, (0.44, s_ * 0.3, 0.012), (0, -s_, 0))
        if hit:
            n = hit[1]
            U = Vector((1, 0, 0)) if s_ < 0 else Vector((-1, 0, 0))
            panel_line(f'inlet_pl{s_}', tuple(hit[0]), (tuple(U), (0, 0, 1), tuple(n)), 0.060, 0.022, body,
                       radius=0.004, opacity=0.7)
            for k in range(4):
                box(f'inlet{s_}_{k}', (0.420 + k * 0.012, hit[0].y - n.y * 0.002, 0.012), (0.006, 0.006, 0.014),
                    black, bev=0.0012)
    tube('pitot', (wing_le(-0.85) + 0.07, -0.85, wing_z(-0.85)), (wing_le(-0.85) - 0.03, -0.85, wing_z(-0.85)),
         0.0035, P['metal'], N=16)

    # ---- factory markings: both wing tops near the tips, both fuselage flanks
    for sg in (-1, 1):
        yl = sg * 0.86
        c = (wing_le(yl) - 0.50 * wing_chord(yl), yl, wing_z(yl) + 0.05)
        hit = surface_hit(wg, c, (0, 0, -1))
        if hit:  # reads along the span, letters toward the leading edge
            marking(f'mark_wing{sg}', tuple(hit[0]), ((0, 1, 0), (-1, 0, 0), tuple(hit[1])), 0.21, wg)
        hit = surface_hit(body, (0.18, sg * 0.3, -0.010), (0, -sg, 0))
        if hit:
            U = Vector((1, 0, 0)) if sg < 0 else Vector((-1, 0, 0))
            marking(f'mark_body{sg}', tuple(hit[0]), (tuple(U), (0, 0, 1), tuple(hit[1])), 0.12, body)

    return dict(
        floor_gap=0.0,
        wire=0.0004,
        shadow=0.50,
        soft=1.0,
        hero={'4x5': dict(az=-40, el=30, fill=(0.92, 0.70), lens=100),
              '16x10': dict(az=-36, el=27, fill=(0.88, 0.82), lens=100)},
    )


run('vtol_hibrido', build)

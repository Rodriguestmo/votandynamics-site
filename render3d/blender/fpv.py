"""Votan FPV: 7-inch class tactical FPV quad (original design).
True-X carbon frame (6 mm arms, 3 mm bottom / 2 mm top plate), 2807-class motors,
7x3.5x3 props, 19 mm camera in a TPU mount between carbon side plates, 6S pack on top
with strap, VTX and receiver antennas in printed mounts. Dimensions: specs/fpv.md."""
import os
import sys
from math import cos, pi, radians, sin

import bpy
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *  # noqa: E402,F403

R_MOTOR = 0.1575         # center -> motor axis (315 mm wheelbase)
ARM_ANG = [40, -40, 140, -140]
ARM_T = 0.006            # 6 mm carbon arms
BOT_T = 0.003            # bottom plate
TOP_T = 0.002            # top plate
STACK_H = 0.030          # standoff length
PROP_R = 0.0889          # 7 inch
MOTOR_R, MOTOR_H = 0.0168, 0.0205   # 2807 bell ~33.5 mm, can height


def arm_outline(L, w0, rp):
    pts = [(0.018, -w0 / 2)]
    for k in range(25):
        a = radians(-118 + 236 * k / 24)
        pts.append((L + rp * cos(a), rp * sin(a)))
    pts.append((0.018, w0 / 2))
    return rounded_poly(pts, [0.003] + [0] * 25 + [0.003], 4)


def rot2(pts, ang):
    c, s = cos(ang), sin(ang)
    return [(x * c - y * s, x * s + y * c) for (x, y) in pts]


def build(P):
    carbon, orange, black = P['carbon'], P['orange'], P['black']
    bell = anodized('motor_bell', (0.10, 0.105, 0.115), 0.3)
    stator = metal('motor_base', (0.30, 0.31, 0.32), 0.4)
    alu = metal('alu_bare', (0.70, 0.71, 0.72), 0.3)
    prop_mat = nylon('prop_nylon')
    tpu = nylon('tpu_black', (0.018, 0.018, 0.02), rough=0.62)
    screw_mat = metal('screw_steel', (0.50, 0.51, 0.53), 0.32)
    sock = principled('socket', (0.01, 0.01, 0.011), rough=0.6)
    pcb = principled('pcb', (0.012, 0.03, 0.02), rough=0.35, coat=0.5)
    wire = principled('wire_sleeve', (0.02, 0.02, 0.022), rough=0.55)
    red = principled('wire_red', (0.55, 0.03, 0.02), rough=0.45)
    yellow = principled('wire_yellow', (0.75, 0.55, 0.04), rough=0.45)
    copper = metal('copper_winding', (0.75, 0.38, 0.20), 0.45)
    blk_alu = anodized('alu_black', (0.02, 0.021, 0.023), 0.4)
    z0 = BOT_T                       # arms sit on the bottom plate
    zt = z0 + ARM_T                  # top of the arms
    ztop = zt + STACK_H              # underside of top plate

    # ---- arms: tapered, lightening slot, motor pad with 16x16 M3 pattern + shaft hole
    for i, ang in enumerate(ARM_ANG):
        a = radians(ang)
        out = rot2(arm_outline(R_MOTOR, 0.024, 0.0170), a)
        slot = rot2(rounded_poly([(0.058, -0.0040), (0.090, -0.0034), (0.090, 0.0034), (0.058, 0.0040)],
                                 0.0028, 4), a)
        holes = [slot] + [rot2(circle2d(R_MOTOR + 0.0113 * cos(b), 0.0113 * sin(b), 0.0016, 12), a)
                          for b in (pi / 4, 3 * pi / 4, 5 * pi / 4, 7 * pi / 4)]
        holes.append(rot2(circle2d(R_MOTOR, 0, 0.0040, 16), a))
        plate(f'arm{i}', out, ARM_T, carbon, z=z0, bev=0.0006, holes=holes)
        # motor wires in a braided sleeve along the arm top, into the body
        side = Vector((-sin(a), cos(a), 0)) * 0.0085
        p0 = (R_MOTOR * 0.86 * cos(a) + side.x, R_MOTOR * 0.86 * sin(a) + side.y, zt + 0.0022)
        p1 = (0.030 * cos(a) + side.x, 0.030 * sin(a) + side.y, zt + 0.0022)
        tube(f'sleeve{i}', p0, p1, 0.0021, wire, N=12)
        zc_ = Vector((0.075 * cos(a), 0.075 * sin(a), 0)) + side
        tube(f'zip{i}', (zc_.x, zc_.y, zt), (zc_.x, zc_.y, zt + 0.0046), 0.0026, black, N=12)

    # ---- body plates
    body = rounded_poly([(-0.068, -0.024), (0.074, -0.021), (0.074, 0.021), (-0.068, 0.024)], 0.009, 6)
    bottom = plate('plate_bottom', body, BOT_T, carbon, z=0.0, bev=0.0005)
    top = rounded_poly([(-0.064, -0.022), (0.050, -0.020), (0.050, 0.020), (-0.064, 0.022)], 0.008, 6)
    topp = plate('plate_top', top, TOP_T, carbon, z=ztop, bev=0.0005,
                 holes=[rounded_poly([(-0.040, -0.006), (0.030, -0.006), (0.030, 0.006), (-0.040, 0.006)],
                                     0.003, 4)])
    # 20 mm standoffs (aluminium, black anodized) + M3 button heads top and bottom
    posts = [(0.042, 0.016), (0.042, -0.016), (-0.056, 0.017), (-0.056, -0.017)]
    for (x, y) in posts:
        tube('standoff', (x, y, zt), (x, y, ztop), 0.0027, blk_alu, N=6)
        fastener('sb_top', (x, y, ztop + TOP_T), (0, 0, 1), screw_mat, sock, r=0.0026)
        fastener('sb_bot', (x, y, 0.0), (0, 0, -1), screw_mat, sock, r=0.0026)
    # electronics stack 30.5 mm (ESC + FC) on soft mounts
    for k, z in enumerate((zt + 0.005, zt + 0.015)):
        box(f'pcb{k}', (-0.006, 0, z), (0.036, 0.036, 0.0016), pcb, bev=0.0004)
    box('esc_fets', (-0.006, 0, zt + 0.0075), (0.026, 0.026, 0.0028), black, bev=0.0006)
    for (x, y) in [(-0.0213, 0.0153), (-0.0213, -0.0153), (0.0093, 0.0153), (0.0093, -0.0153)]:
        tube('grommet', (x, y, zt), (x, y, zt + 0.018), 0.0022, P['rubber'], N=12)
    tube('cap', (-0.044, 0.012, zt + 0.003), (-0.044, 0.012, zt + 0.024), 0.005, black, N=24)
    tube('cap_top', (-0.044, 0.012, zt + 0.024), (-0.044, 0.012, zt + 0.0245), 0.0048, alu, N=24)

    # ---- camera: carbon side plates + 19 mm micro camera tilted up 25 deg + TPU bumpers
    zc = zt + 0.016
    for s in (-1, 1):
        sp = rounded_poly([(0.046, 0.0), (0.084, 0.0), (0.080, 0.030), (0.050, 0.032)], 0.004, 4)
        ob = plate('cam_plate', sp, 0.002, carbon, z=0.0, bev=0.0004)
        ob.rotation_euler = (radians(90), 0, 0)
        ob.location = (0, s * 0.0118 + (0.002 if s < 0 else 0), zt)
        apply_transform(ob, loc=True)
        fastener('cam_screw', (0.068, s * 0.0138, zc), (0, s, 0), screw_mat, sock, r=0.0019)
    cam_body = box('fpv_cam', (0, 0, 0), (0.019, 0.019, 0.019), P['graphite'], bev=0.0012)
    lensb = tube('fpv_lens', (0.0095, 0, 0), (0.0175, 0, 0), 0.0072, black, N=40, r1=0.0066)
    glass = sphere('fpv_glass', (0.0172, 0, 0), 0.0055, P['lens'], scale=(0.35, 1, 1))
    ring = tube('fpv_ring', (0.0160, 0, 0), (0.0178, 0, 0), 0.0074, alu, N=40)
    for o in (cam_body, lensb, glass, ring):
        o.rotation_euler = (0, radians(-25), 0)
        o.location = (0.066, 0, zc)
        apply_transform(o, loc=True)
    for s in (-1, 1):  # TPU nose bumpers protect the side plates in a crash
        box('bumper', (0.083, s * 0.0130, zt + 0.006), (0.010, 0.006, 0.012), tpu, bev=0.0015)

    # ---- motors (2807) + props 7x3.5x3 + M5 nylock
    for i, ang in enumerate(ARM_ANG):
        a = radians(ang)
        c = (R_MOTOR * cos(a), R_MOTOR * sin(a), zt)
        motor(f'motor{i}', c, (0, 0, 1), MOTOR_R, MOTOR_H, bell, stator, accent_mat=copper, shaft_mat=alu)
        # factory marking on the arm, reading outboard, between sleeve clip and motor
        arm = bpy.data.objects[f'arm{i}']
        mc = (0.1125 * cos(a), 0.1125 * sin(a), zt + 0.0002)
        U = Vector((cos(a), sin(a), 0)) if cos(a) > 0 else Vector((-cos(a), -sin(a), 0))
        Nn = Vector((0, 0, 1))
        marking(f'mark_arm{i}', mc, (tuple(U), tuple(Nn.cross(U)), tuple(Nn)), 0.030, arm)
        # bell top: dark vented ring + 4 retention screws
        revolve_z(f'bell_vent{i}', [(MOTOR_H * 1.021, MOTOR_R * 0.80), (MOTOR_H * 1.021, MOTOR_R * 0.45)],
                  black, N=48).location = c
        for k in range(4):
            b = 2 * pi * k / 4 + pi / 4
            fastener(f'bell_screw{i}_{k}', (c[0] + 0.0066 * cos(b), c[1] + 0.0066 * sin(b), zt + MOTOR_H * 1.02),
                     (0, 0, 1), screw_mat, sock, r=0.0011)
        # motor mount screws under the arm
        for b in (pi / 4, 3 * pi / 4, 5 * pi / 4, 7 * pi / 4):
            q = rot2([(R_MOTOR + 0.0113 * cos(b), 0.0113 * sin(b))], a)[0]
            fastener(f'mm_screw{i}', (q[0], q[1], z0), (0, 0, -1), screw_mat, sock, r=0.0024)
        ccw = (i in (1, 2))
        p = propeller(f'prop{i}', PROP_R, 3, hub_r=0.0075, chord_root=0.0145, chord_tip=0.0100,
                      pitch_root=30, pitch_tip=11, mat=prop_mat, hub_mat=prop_mat, t=0.055, h=0.0075,
                      camber=0.05, ccw=ccw, spinner=False)
        p.rotation_euler = (0, 0, a + radians(12 + 37 * i))
        p.location = (c[0], c[1], zt + MOTOR_H + 0.0062)
        apply_transform(p, loc=True)
        hz = zt + MOTOR_H + 0.0062 + 0.00375
        tube(f'washer{i}', (c[0], c[1], hz), (c[0], c[1], hz + 0.0012), 0.0058, alu, N=32)
        tube(f'prop_nut{i}', (c[0], c[1], hz + 0.0012), (c[0], c[1], hz + 0.0062), 0.0047, alu, N=6)
        tube(f'nut_insert{i}', (c[0], c[1], hz + 0.0062), (c[0], c[1], hz + 0.0072), 0.0038, black, N=24)
        # rubber landing pad under the motor pad
        tube(f'foot{i}', (c[0] * 0.86, c[1] * 0.86, -0.0035), (c[0] * 0.86, c[1] * 0.86, z0 + 0.0001),
             0.0060, P['rubber'], N=24, bevel_w=0.0012)

    # ---- 6S pack on the top plate: rubber pad, wrap, strap with buckle, XT60 + lead
    bz = ztop + TOP_T
    bl, bw, bh = 0.078, 0.037, 0.042
    box('bat_pad', (-0.006, 0, bz + 0.0008), (0.070, 0.034, 0.0016), P['rubber'], bev=0.0005)
    bz += 0.0016
    bat = box('battery', (-0.006, 0, bz + bh / 2), (bl, bw, bh), P['graphite'], bev=0.0045, segs=4)
    box('strap', (0.022, 0, bz + bh / 2 - 0.001), (0.020, bw + 0.003, bh + 0.0052), black, bev=0.0012)
    box('strap_buckle', (0.022, 0, bz + bh + 0.0028), (0.022, 0.016, 0.0022), alu, bev=0.0006)
    xt = principled('xt60', (0.85, 0.62, 0.08), 0.42)
    box('xt60_bat', (-0.053, 0.0, bz + 0.010), (0.016, 0.0085, 0.0155), xt, bev=0.0009)
    box('xt60_quad', (-0.069, 0.0, bz + 0.010), (0.016, 0.0085, 0.0155), xt, bev=0.0009)
    # 12 AWG leads: pack -> XT60 pair -> down the rear to the ESC (red + black), balance lead
    for dy, m in ((0.0022, red), (-0.0022, wire)):
        tube('lead_bat', (-0.045, dy, bz + 0.010), (-0.061, dy, bz + 0.010), 0.0021, m, N=12)
        tube('lead_esc', (-0.077, dy, bz + 0.010), (-0.081, dy, bz + 0.002), 0.0021, m, N=12)
        tube('lead_esc2', (-0.081, dy, bz + 0.002), (-0.074, dy * 3, zt + 0.006), 0.0021, m, N=12)
        tube('lead_esc3', (-0.074, dy * 3, zt + 0.006), (-0.030, dy * 3, zt + 0.006), 0.0021, m, N=12)
    for k, m in enumerate((wire, red, red, red, red, red, red)):
        tube(f'bal{k}', (-0.045, -0.012 + k * 0.0011, bz + 0.030), (-0.052, -0.012 + k * 0.0011, bz + 0.026),
             0.00055, m, N=8)
    box('bal_plug', (-0.054, -0.0087, bz + 0.0255), (0.006, 0.0095, 0.004), principled('jst', (0.85, 0.84, 0.80), 0.5),
        bev=0.0004)
    # ESC power leads visible between the plates (red/black) + yellow signal pair to the camera
    tube('cam_sig', (0.010, 0.010, zt + 0.0135), (0.052, 0.009, zc - 0.004), 0.0009, yellow, N=8)
    tube('cam_pwr', (0.010, 0.012, zt + 0.0135), (0.052, 0.011, zc - 0.004), 0.0009, red, N=8)
    for sg in (1, -1):
        marking(f'mark_bat{sg}', (-0.012, sg * (bw / 2 + 0.0002), bz + bh * 0.48),
                ((-sg, 0, 0), (0, 0, 1), (0, sg, 0)), 0.046, bat)
    marking('mark_bat_top', (-0.016, 0.0, bz + bh + 0.0002), ((0, 1, 0), (-1, 0, 0), (0, 0, 1)), 0.030, bat)

    # ---- antennas: VTX (rear, in a TPU mount on the bottom plate) + 2 receiver T-antennas
    va = radians(35)
    base = (-0.066, 0.0, zt + 0.004)
    tube('vtx_mount', (-0.060, 0.0, zt), base, 0.0055, tpu, N=24)
    tip = (base[0] - 0.050 * cos(va), 0, base[2] + 0.050 * sin(va))
    tube('vtx_ant', base, tip, 0.0026, black, N=16)
    sphere('vtx_cap', tip, 0.0080, black, scale=(1, 1, 0.70))
    for s in (-1, 1):
        rb = (-0.064, s * 0.016, zt + 0.004)
        rt = (-0.092, s * 0.042, zt + 0.042)
        tube('rx_tube', rb, (rb[0] - 0.008, rb[1] + s * 0.007, rb[2] + 0.011), 0.0022, tpu, N=12)
        tube('rx_ant', rb, rt, 0.0011, black, N=10)
        tube('rx_tip', rt, (rt[0] - 0.006, rt[1] + s * 0.0055, rt[2] + 0.0065), 0.0009, P['white'], N=10)

    return dict(
        floor_gap=0.0,
        shadow=0.65,
        soft=0.85,
        wire=0.0010,
        hero={'4x5': dict(az=-34, el=27, fill=(0.88, 0.70), lens=100),
              '16x10': dict(az=-38, el=29, fill=(0.80, 0.80), lens=100)},
    )


run('fpv', build)

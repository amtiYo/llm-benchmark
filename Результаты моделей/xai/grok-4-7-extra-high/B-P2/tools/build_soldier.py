"""Build a modern infantry soldier, first-person arms, and locomotion clips.

Original geometry only. Exports Ashen Coast ACMESH / ACANIM via tools/acmesh.py.
Run with Blender 5.2 in background mode.
"""

from __future__ import annotations

import math
import os
import sys
import traceback
from pathlib import Path

import bpy
from mathutils import Matrix, Quaternion, Vector

ROOT = Path("/Users/amti/bench-runs/xai-grok-4-7-extra-high-B-P2-20261216-183015/game")
OUT = ROOT / "AshenCoast" / "Content" / "Raw" / "Meshes"
PREVIEW = ROOT / "tools" / "previews"
sys.path.append(str(ROOT / "tools"))
import acmesh  # noqa: E402

# Material slot order. Names must match the game sections exactly.
MAT_NAMES = ["Cloth", "Gear", "Skin", "Rubber", "Metal", "Glass"]
MAT_INDEX = {n: i for i, n in enumerate(MAT_NAMES)}
MAT_COLOR = {
    "Cloth": (0.22, 0.24, 0.16, 1.0),   # olive combat uniform
    "Gear": (0.30, 0.22, 0.14, 1.0),    # coyote plate carrier / helmet
    "Skin": (0.55, 0.36, 0.28, 1.0),
    "Rubber": (0.015, 0.015, 0.016, 1.0),
    "Metal": (0.40, 0.41, 0.43, 1.0),
    "Glass": (0.035, 0.05, 0.055, 1.0), # smoked visor
}

# Standing pelvis is the belt / iliac center. Crouch drops it to ~1.05 m.
STAND_PELVIS_Z = 1.14
CROUCH_PELVIS_Z = 1.05
ANKLE_Z = 0.098


def clamp(v, a, b):
    return max(a, min(b, v))


def lerp(a, b, t):
    return a + (b - a) * t


def vlerp(a, b, t):
    return Vector(a) + (Vector(b) - Vector(a)) * t


def smoothstep(t):
    t = clamp(t, 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def smoother(t):
    t = clamp(t, 0.0, 1.0)
    return t * t * t * (t * (t * 6.0 - 15.0) + 10.0)


# ---------------------------------------------------------------------------
# Skeleton joints (rest A-pose). Character faces +Y, feet on Z=0, height 1.82.
# ---------------------------------------------------------------------------

def _arm_chain(side):
    """side: -1 left (+X is the character's right). Upper arm ~35 deg below horizontal."""
    sign = float(side)
    shoulder = Vector((sign * -0.235 if False else sign * 0.235, 0.010, 1.485))
    # Recast: +X is character right, so right shoulder is +X. `side` is +1 for right.
    ang = math.radians(35.0)
    upper = Vector((sign * math.cos(ang), 0.03, -math.sin(ang))).normalized()
    # Small elbow bend so the pit faces forward (+Y) and the arm is not a rod.
    forearm = (upper + Vector((0.0, 0.20, 0.02))).normalized()
    hand = (forearm + Vector((0.0, 0.06, -0.04))).normalized()
    elbow = shoulder + upper * 0.305
    wrist = elbow + forearm * 0.265
    tip = wrist + hand * 0.092
    return shoulder, elbow, wrist, tip


def build_joint_table():
    P = {}
    P["pelvis"] = Vector((0.0, 0.0, STAND_PELVIS_Z))
    P["spine_01"] = Vector((0.0, 0.008, 1.255))
    P["spine_02"] = Vector((0.0, 0.018, 1.375))
    P["spine_03"] = Vector((0.0, 0.012, 1.485))
    P["neck"] = Vector((0.0, 0.006, 1.565))
    P["head"] = Vector((0.0, 0.012, 1.655))
    P["head_end"] = Vector((0.0, 0.0, 1.805))

    P["clavicle_l"] = Vector((-0.045, 0.014, 1.500))
    P["clavicle_r"] = Vector((0.045, 0.014, 1.500))
    sl, el, wl, hl = _arm_chain(-1)
    sr, er, wr, hr = _arm_chain(+1)
    P["shoulder_l"], P["elbow_l"], P["wrist_l"], P["hand_l"] = sl, el, wl, hl
    P["shoulder_r"], P["elbow_r"], P["wrist_r"], P["hand_r"] = sr, er, wr, hr

    # Knees sit forward of the hip so the chain is longer than the vertical
    # drop. That gives a visible bend once the pelvis lowers to crouch height.
    P["hip_l"] = Vector((-0.108, 0.000, 1.020))
    P["hip_r"] = Vector((0.108, 0.000, 1.020))
    P["knee_l"] = Vector((-0.114, 0.175, 0.520))
    P["knee_r"] = Vector((0.114, 0.175, 0.520))
    P["ankle_l"] = Vector((-0.110, 0.000, ANKLE_Z))
    P["ankle_r"] = Vector((0.110, 0.000, ANKLE_Z))
    P["toe_l"] = Vector((-0.110, 0.200, 0.040))
    P["toe_r"] = Vector((0.110, 0.200, 0.040))
    return P


def bone_specs(P):
    """Parents first. z-hint is the edit-bone local +Z (align_roll)."""
    Z_FWD = Vector((0.0, 1.0, 0.0))
    Z_UP = Vector((0.0, 0.0, 1.0))
    return [
        ("root", Vector((0.0, 0.0, 0.0)), Vector((0.0, 0.18, 0.0)), None, Z_UP),
        ("pelvis", P["pelvis"], P["spine_01"], "root", Z_FWD),
        ("spine_01", P["spine_01"], P["spine_02"], "pelvis", Z_FWD),
        ("spine_02", P["spine_02"], P["spine_03"], "spine_01", Z_FWD),
        ("spine_03", P["spine_03"], P["neck"], "spine_02", Z_FWD),
        ("neck", P["neck"], P["head"], "spine_03", Z_FWD),
        ("head", P["head"], P["head_end"], "neck", Z_FWD),
        ("clavicle_l", P["clavicle_l"], P["shoulder_l"], "spine_03", Z_UP),
        ("upperarm_l", P["shoulder_l"], P["elbow_l"], "clavicle_l", Z_FWD),
        ("lowerarm_l", P["elbow_l"], P["wrist_l"], "upperarm_l", Z_FWD),
        ("hand_l", P["wrist_l"], P["hand_l"], "lowerarm_l", Z_FWD),
        ("clavicle_r", P["clavicle_r"], P["shoulder_r"], "spine_03", Z_UP),
        ("upperarm_r", P["shoulder_r"], P["elbow_r"], "clavicle_r", Z_FWD),
        ("lowerarm_r", P["elbow_r"], P["wrist_r"], "upperarm_r", Z_FWD),
        ("hand_r", P["wrist_r"], P["hand_r"], "lowerarm_r", Z_FWD),
        ("thigh_l", P["hip_l"], P["knee_l"], "pelvis", Z_FWD),
        ("calf_l", P["knee_l"], P["ankle_l"], "thigh_l", Z_FWD),
        ("foot_l", P["ankle_l"], P["toe_l"], "calf_l", Z_UP),
        ("thigh_r", P["hip_r"], P["knee_r"], "pelvis", Z_FWD),
        ("calf_r", P["knee_r"], P["ankle_r"], "thigh_r", Z_FWD),
        ("foot_r", P["ankle_r"], P["toe_r"], "calf_r", Z_UP),
    ]


# ---------------------------------------------------------------------------
# Mesh helpers
# ---------------------------------------------------------------------------

def _tag_faces(bm, before, mat):
    bm.faces.ensure_lookup_table()
    for f in bm.faces[before:]:
        f.material_index = mat
        f.smooth = True


def add_cube(bm, center, size, mat, rot=None, bevel=0.0):
    before = len(bm.faces)
    scale = Vector(size)
    if rot is None:
        rot = Quaternion((1.0, 0.0, 0.0, 0.0))
    M = Matrix.LocRotScale(Vector(center), rot, scale)
    bmesh_cube = bmesh_ops_cube(bm, M)
    _tag_faces(bm, before, mat)
    if bevel > 0.0 and bmesh_cube:
        edges = []
        seen = set()
        for v in bmesh_cube:
            for e in v.link_edges:
                if e.index not in seen:
                    seen.add(e.index)
                    edges.append(e)
        try:
            out = bmesh.ops.bevel(
                bm,
                geom=edges,
                offset=bevel,
                offset_type="OFFSET",
                segments=1,
                profile=0.5,
                affect="EDGES",
                clamp_overlap=True,
                loop_slide=True,
            )
            for f in out.get("faces", []):
                f.material_index = mat
                f.smooth = True
        except Exception:
            pass
    return before


def bmesh_ops_cube(bm, matrix):
    out = bmesh.ops.create_cube(bm, size=1.0, matrix=matrix, calc_uvs=False)
    return out["verts"]


def add_sphere(bm, center, radius, mat, scale=(1, 1, 1), u=20, v=12):
    before = len(bm.faces)
    M = Matrix.LocRotScale(Vector(center), Quaternion((1, 0, 0, 0)), Vector(scale) * radius)
    bmesh.ops.create_uvsphere(bm, u_segments=u, v_segments=v, radius=1.0, matrix=M, calc_uvs=False)
    _tag_faces(bm, before, mat)
    return before


def _frame_axes(direction, hint):
    y = Vector(direction)
    if y.length < 1e-8:
        y = Vector((0, 0, 1))
    y.normalize()
    h = Vector(hint)
    z = h - y * y.dot(h)
    if z.length < 1e-6:
        h = Vector((1, 0, 0)) if abs(y.z) < 0.9 else Vector((0, 1, 0))
        z = h - y * y.dot(h)
    z.normalize()
    x = y.cross(z).normalized()
    z = x.cross(y).normalized()
    return x, y, z


def _parallel_frames(points, hint):
    frames = []
    prev_x = None
    hint = Vector(hint)
    for i, p in enumerate(points):
        if i < len(points) - 1:
            y = points[i + 1] - p
        else:
            y = p - points[i - 1]
        if y.length < 1e-8:
            y = Vector((0, 0, 1))
        y.normalize()
        if prev_x is None:
            x, y, z = _frame_axes(y, hint)
        else:
            x = prev_x - y * prev_x.dot(y)
            if x.length < 1e-6:
                x, y, z = _frame_axes(y, hint)
            else:
                x.normalize()
                z = x.cross(y).normalized()
                x = y.cross(z).normalized()
        prev_x = x
        frames.append((x, y, z))
    return frames


def loft(bm, points, radii, sides, mat, hint, cap=True):
    """Loft an elliptical tube. radii are (lateral, depth) pairs."""
    import bmesh  # local so the name exists for callers that import later

    points = [Vector(p) for p in points]
    frames = _parallel_frames(points, hint)
    rings = []
    for p, (rx, rz), (x, y, z) in zip(points, radii, frames):
        ring = []
        for i in range(sides):
            a = 2.0 * math.pi * i / sides
            co = p + x * (math.cos(a) * rx) + z * (math.sin(a) * rz)
            ring.append(bm.verts.new(co))
        rings.append(ring)
    for r0, r1 in zip(rings, rings[1:]):
        for i in range(sides):
            j = (i + 1) % sides
            f = bm.faces.new((r0[i], r0[j], r1[j], r1[i]))
            f.material_index = mat
            f.smooth = True
    if cap and len(rings) >= 2:
        c0 = bm.verts.new(points[0] - frames[0][1] * 0.001)
        c1 = bm.verts.new(points[-1] + frames[-1][1] * 0.001)
        for i in range(sides):
            j = (i + 1) % sides
            f = bm.faces.new((c0, rings[0][j], rings[0][i]))
            f.material_index = mat
            f.smooth = True
            f = bm.faces.new((c1, rings[-1][i], rings[-1][j]))
            f.material_index = mat
            f.smooth = True
    return rings


def ellipse_band(bm, center, rx, ry, hz, mat, segs=16, hint_up=True):
    """Vertical elliptical cuff (belt, collar, goggle strap)."""
    center = Vector(center)
    top = []
    bot = []
    for i in range(segs):
        a = 2.0 * math.pi * i / segs
        x = math.cos(a) * rx
        y = math.sin(a) * ry
        top.append(bm.verts.new(center + Vector((x, y, hz))))
        bot.append(bm.verts.new(center + Vector((x, y, -hz))))
    for i in range(segs):
        j = (i + 1) % segs
        f = bm.faces.new((bot[i], bot[j], top[j], top[i]))
        f.material_index = mat
        f.smooth = True
    return top, bot


# ---------------------------------------------------------------------------
# Soldier mesh
# ---------------------------------------------------------------------------

def build_soldier_mesh(P):
    import bmesh

    bm = bmesh.new()
    C = MAT_INDEX["Cloth"]
    G = MAT_INDEX["Gear"]
    S = MAT_INDEX["Skin"]
    R = MAT_INDEX["Rubber"]
    M = MAT_INDEX["Metal"]
    GL = MAT_INDEX["Glass"]

    # Torso is wide through the lats so the deltoids grow out of the chest
    # instead of floating beside it. Low ring fills the crotch.
    torso_pts = [
        Vector((0.0, 0.000, 0.930)),
        Vector((0.0, -0.010, 1.020)),
        Vector((0.0, -0.002, 1.120)),
        Vector((0.0, 0.012, 1.250)),
        Vector((0.0, 0.028, 1.370)),
        Vector((0.0, 0.030, 1.460)),
        Vector((0.0, 0.010, 1.530)),
        Vector((0.0, 0.006, 1.600)),
    ]
    torso_rad = [
        (0.120, 0.105),
        (0.165, 0.135),
        (0.152, 0.122),
        (0.168, 0.140),
        (0.195, 0.158),
        (0.230, 0.155),
        (0.100, 0.082),
        (0.054, 0.048),
    ]
    loft(bm, torso_pts, torso_rad, 12, C, Vector((0, 1, 0)), cap=True)
    # Groin mass so the thighs have something to leave.
    add_sphere(bm, Vector((0.0, 0.010, 0.985)), 1.0, C, scale=(0.160, 0.115, 0.095), u=8, v=4)

    # Balaclava. No eye openings; the visor covers the face.
    add_sphere(bm, Vector((0.0, 0.020, 1.668)), 1.0, C, scale=(0.088, 0.100, 0.105), u=14, v=8)
    add_sphere(bm, Vector((0.0, 0.055, 1.608)), 1.0, C, scale=(0.050, 0.042, 0.036), u=10, v=6)
    loft(
        bm,
        [Vector((0.0, 0.006, 1.545)), Vector((0.0, 0.012, 1.610)), Vector((0.0, 0.018, 1.650))],
        [(0.058, 0.050), (0.050, 0.044), (0.056, 0.048)],
        10, C, Vector((0, 1, 0)), cap=True,
    )

    # ACH helmet. Brow is pulled up so the goggles sit in front of the shell.
    h_center = Vector((0.0, -0.004, 1.692))
    Rdom = 0.120
    segs, lats = 16, 6
    rings = []
    for i in range(lats):
        t = i / (lats - 1)
        theta = 0.08 + t * 1.28
        zz = math.cos(theta) * Rdom
        rad = math.sin(theta) * Rdom
        ring = []
        for s in range(segs):
            a = 2.0 * math.pi * s / segs
            ca, sa = math.cos(a), math.sin(a)
            front = max(0.0, sa)
            back = max(0.0, -sa)
            side = abs(ca)
            x = ca * rad * 1.05
            y = sa * rad * 1.08
            z = zz - back * 0.058 * t - side * 0.016 * t + front * 0.030 * t
            if front > 0.4 and t > 0.5:
                y -= front * 0.030 * t
                z += 0.012 * t
            ring.append(bm.verts.new(h_center + Vector((x, y, z))))
        rings.append(ring)
    crown = bm.verts.new(h_center + Vector((0.0, -0.002, Rdom * 1.01)))
    for i in range(segs):
        f = bm.faces.new((crown, rings[0][i], rings[0][(i + 1) % segs]))
        f.material_index = G
        f.smooth = True
    for r0, r1 in zip(rings, rings[1:]):
        for i in range(segs):
            j = (i + 1) % segs
            f = bm.faces.new((r0[i], r0[j], r1[j], r1[i]))
            f.material_index = G
            f.smooth = True
    inner = []
    for v in rings[-1]:
        rel = v.co - h_center
        inner.append(bm.verts.new(h_center + rel * 0.78 + Vector((0.0, 0.006, 0.014))))
    for i in range(segs):
        j = (i + 1) % segs
        f = bm.faces.new((rings[-1][i], rings[-1][j], inner[j], inner[i]))
        f.material_index = G
        f.smooth = True
    cap_c = bm.verts.new(h_center + Vector((0.0, 0.0, 0.02)))
    for i in range(segs):
        j = (i + 1) % segs
        f = bm.faces.new((cap_c, inner[j], inner[i]))
        f.material_index = G
        f.smooth = True

    # Brow shroud, top rail, side rails. Highest point stays at about 1.82 m.
    add_cube(bm, Vector((0.0, 0.072, 1.758)), (0.052, 0.020, 0.036), G)
    add_cube(bm, Vector((0.0, 0.084, 1.746)), (0.024, 0.014, 0.018), M)
    for y in (-0.030, 0.008, 0.042):
        add_cube(bm, Vector((0.0, y, 1.808)), (0.012, 0.028, 0.012), M)
    for sx in (-1.0, 1.0):
        add_cube(bm, Vector((sx * 0.108, -0.006, 1.700)), (0.010, 0.062, 0.012), M)

    # Smoked one-piece goggles. The lens is in front of the balaclava.
    g_z = 1.650
    g_pts, g_rad, f_pts, f_rad = [], [], [], []
    for i in range(7):
        t = i / 6.0
        x = lerp(-0.074, 0.074, t)
        y = 0.112 - (x * x) * 1.6
        z = g_z + 0.005 * math.cos((t - 0.5) * math.pi)
        g_pts.append(Vector((x, y, z)))
        g_rad.append((0.009, 0.030 if 0.12 < t < 0.88 else 0.024))
        f_pts.append(Vector((x * 1.06, y - 0.008, z)))
        f_rad.append((0.013, 0.038))
    loft(bm, g_pts, g_rad, 6, GL, Vector((0, 0, 1)), cap=True)
    loft(bm, f_pts, f_rad, 6, R, Vector((0, 0, 1)), cap=True)

    # Plate carrier. The front plate and pouches stand proud of the shirt (+Y).
    add_cube(bm, Vector((0.0, 0.198, 1.345)), (0.300, 0.062, 0.330), G)
    add_cube(bm, Vector((0.0, -0.148, 1.350)), (0.260, 0.048, 0.280), G)
    ellipse_band(bm, Vector((0.0, 0.012, 1.195)), 0.200, 0.162, 0.038, G, segs=14)
    for sx in (-1.0, 1.0):
        loft(
            bm,
            [
                Vector((sx * 0.090, 0.155, 1.490)),
                Vector((sx * 0.145, 0.030, 1.555)),
                Vector((sx * 0.110, -0.090, 1.490)),
            ],
            [(0.032, 0.016), (0.036, 0.016), (0.030, 0.014)],
            6, G, Vector((0, 0, 1)), cap=True,
        )
        add_cube(bm, Vector((sx * 0.092, 0.210, 1.478)), (0.030, 0.012, 0.018), M)
    for x in (-0.082, 0.0, 0.082):
        add_cube(bm, Vector((x, 0.242, 1.250)), (0.068, 0.048, 0.130), G)
        add_cube(bm, Vector((x, 0.262, 1.308)), (0.018, 0.010, 0.012), M)
    add_cube(bm, Vector((0.090, 0.236, 1.405)), (0.078, 0.036, 0.070), G)
    ellipse_band(bm, Vector((0.0, 0.008, 1.115)), 0.168, 0.138, 0.016, G, segs=12)
    add_cube(bm, Vector((0.0, 0.175, 1.116)), (0.040, 0.014, 0.024), M)

    # Arms. The first ring is buried in the lat so the shoulder stays sealed
    # when the arm leaves the A-pose.
    for side, key in ((-1, "l"), (1, "r")):
        sho = P[f"shoulder_{key}"]
        elb = P[f"elbow_{key}"]
        wst = P[f"wrist_{key}"]
        tip = P[f"hand_{key}"]
        inner = Vector((sho.x - side * 0.11, sho.y + 0.01, sho.z + 0.02))
        mid_u = sho.lerp(elb, 0.48)
        mid_f = elb.lerp(wst, 0.55)
        loft(
            bm,
            [inner, sho, mid_u, elb, mid_f, wst],
            [(0.090, 0.078), (0.082, 0.070), (0.058, 0.050), (0.048, 0.042), (0.042, 0.036), (0.038, 0.032)],
            8, C, Vector((0, 1, 0)), cap=True,
        )
        # Deltoid cap stays on the shoulder when the arm drops out of the A-pose.
        add_sphere(bm, sho, 1.0, C, scale=(0.105, 0.095, 0.100), u=8, v=4)
        add_cube(bm, elb + Vector((side * 0.01, -0.032, -0.01)), (0.060, 0.026, 0.072), R)
        add_sphere(bm, elb, 1.0, C, scale=(0.055, 0.050, 0.055), u=6, v=4)
        d = (tip - wst).normalized()
        skin0 = wst + d * 0.008
        skin1 = wst + d * 0.024
        loft(bm, [skin0, skin1], [(0.032, 0.026), (0.034, 0.028)], 8, S, Vector((0, 0, 1)), cap=True)
        g0 = wst + d * 0.012
        g1 = wst + d * 0.048
        g2 = tip
        loft(bm, [g0, g1, g2], [(0.040, 0.030), (0.042, 0.028), (0.034, 0.020)], 8, R, Vector((0, 0, 1)), cap=True)
        thumb_dir = Vector((side * -0.35, 0.85, -0.12)).normalized()
        t0 = g1 + Vector((side * -0.01, 0.015, 0.0))
        loft(bm, [t0, t0 + thumb_dir * 0.040], [(0.014, 0.012), (0.011, 0.010)], 5, R, Vector((0, 0, 1)), cap=True)

    # Legs continuous into the boot. The root ring sits inside the pelvis.
    for side, key in ((-1, "l"), (1, "r")):
        hip = P[f"hip_{key}"]
        knee = P[f"knee_{key}"]
        ankle = P[f"ankle_{key}"]
        root = Vector((side * 0.035, -0.005, 1.090))
        mid_t = hip.lerp(knee, 0.45)
        low_t = hip.lerp(knee, 0.82)
        mid_c = knee.lerp(ankle, 0.42)
        boot_top = ankle + Vector((0.0, 0.0, 0.150))
        loft(
            bm,
            [root, hip, mid_t, low_t, knee, mid_c, boot_top],
            [(0.115, 0.100), (0.108, 0.092), (0.086, 0.076), (0.068, 0.060), (0.056, 0.052), (0.050, 0.046), (0.052, 0.048)],
            8, C, Vector((0, 1, 0)), cap=True,
        )
        add_sphere(bm, hip, 1.0, C, scale=(0.100, 0.090, 0.095), u=8, v=4)
        add_cube(bm, mid_t + Vector((side * 0.072, 0.030, 0.0)), (0.036, 0.070, 0.090), C)
        add_sphere(bm, knee, 1.0, C, scale=(0.062, 0.058, 0.062), u=6, v=4)
        add_cube(bm, knee + Vector((0.0, 0.030, 0.005)), (0.092, 0.058, 0.115), R)
        add_sphere(bm, ankle + Vector((0.0, 0.01, 0.02)), 1.0, R, scale=(0.055, 0.050, 0.048), u=6, v=4)
        # Boot shaft overlaps the pant cuff, then runs into the foot.
        heel = Vector((ankle.x, ankle.y - 0.065, 0.040))
        arch = Vector((ankle.x, ankle.y + 0.055, 0.038))
        toe = Vector((ankle.x, ankle.y + 0.175, 0.034))
        loft(
            bm,
            [boot_top + Vector((0, 0, 0.02)), ankle + Vector((0, 0.01, 0.055)), heel + Vector((0, 0, 0.012)), arch + Vector((0, 0, 0.010)), toe + Vector((0, 0, 0.008))],
            [(0.058, 0.052), (0.058, 0.058), (0.050, 0.046), (0.052, 0.046), (0.038, 0.030)],
            8, R, Vector((0, 1, 0)), cap=True,
        )
        add_cube(bm, Vector((ankle.x, ankle.y + 0.050, 0.012)), (0.108, 0.260, 0.024), R)
        add_cube(bm, ankle + Vector((side * 0.040, 0.035, 0.085)), (0.014, 0.010, 0.018), M)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    mesh = bpy.data.meshes.new("SK_Soldier")
    bm.to_mesh(mesh)
    bm.free()
    for name in MAT_NAMES:
        mat = bpy.data.materials.new(name)
        mat.use_nodes = False
        mat.diffuse_color = MAT_COLOR[name]
        mesh.materials.append(mat)
    obj = bpy.data.objects.new("SK_Soldier", mesh)
    bpy.context.scene.collection.objects.link(obj)
    for p in mesh.polygons:
        p.use_smooth = True
    mesh.update()
    return obj


# ---------------------------------------------------------------------------
# First-person arms. Origin is the camera / shoulder side; hands reach +Y.
# ---------------------------------------------------------------------------

def _bent_finger(bm, pts, radius, mat, sides=5):
    rads = []
    n = len(pts)
    for i in range(n):
        t = i / max(1, n - 1)
        r = radius * (1.0 - 0.35 * t)
        rads.append((r, r * 0.85))
    loft(bm, pts, rads, sides, mat, Vector((0, 0, 1)), cap=True)


def build_fp_arms():
    import bmesh

    bm = bmesh.new()
    C = 0  # Cloth
    R = 1  # Rubber
    S = 2  # Skin

    # Origin is the camera/shoulder plane. Both arms reach forward (+Y) about 0.55 m.
    # Right hand closes on a vertical pistol grip; left hand wraps the handguard.
    arms = {
        "r": (
            Vector((0.17, 0.00, -0.20)),
            Vector((0.09, 0.16, -0.14)),
            Vector((0.045, 0.30, -0.08)),
        ),
        "l": (
            Vector((-0.18, 0.00, -0.20)),
            Vector((-0.10, 0.20, -0.13)),
            Vector((-0.06, 0.38, -0.05)),
        ),
    }
    for _key, (sho, elb, wri) in arms.items():
        mid_u = sho.lerp(elb, 0.5)
        mid_f = elb.lerp(wri, 0.5)
        loft(
            bm,
            [sho, mid_u, elb, mid_f, wri],
            [(0.055, 0.048), (0.046, 0.042), (0.042, 0.038), (0.036, 0.032), (0.034, 0.030)],
            8, C, Vector((0, 0, 1)), cap=True,
        )
        fwd = (wri - elb).normalized()
        loft(
            bm,
            [wri - fwd * 0.014, wri + fwd * 0.012],
            [(0.042, 0.038), (0.044, 0.040)],
            8, S, Vector((0, 0, 1)), cap=True,
        )

    # Right glove: one fist on a vertical pistol grip, knuckle and thumb buried in it.
    wrist_r = arms["r"][2]
    grip = Vector((0.040, 0.348, -0.070))
    loft(
        bm,
        [wrist_r - Vector((0, 0.012, 0)), grip],
        [(0.046, 0.040), (0.044, 0.040)],
        8, R, Vector((0, 0, 1)), cap=True,
    )
    add_cube(bm, grip, (0.066, 0.072, 0.112), R)
    add_cube(bm, grip + Vector((0.000, 0.022, 0.004)), (0.056, 0.044, 0.072), R)
    add_cube(bm, grip + Vector((-0.026, 0.006, 0.042)), (0.038, 0.046, 0.032), R)

    # Left glove: palm under the handguard, fingers continuing out of that palm.
    wrist_l = arms["l"][2]
    guard = Vector((-0.040, 0.455, -0.030))
    loft(
        bm,
        [wrist_l - Vector((0, 0.012, 0)), guard + Vector((0.0, -0.020, 0.0))],
        [(0.046, 0.040), (0.042, 0.034)],
        8, R, Vector((0, 0, 1)), cap=True,
    )
    add_cube(bm, guard, (0.074, 0.096, 0.042), R)
    add_cube(bm, guard + Vector((0.002, 0.038, 0.010)), (0.062, 0.064, 0.030), R)
    add_cube(bm, guard + Vector((-0.030, 0.004, 0.008)), (0.036, 0.052, 0.028), R)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    mesh = bpy.data.meshes.new("SM_Arms")
    bm.to_mesh(mesh)
    bm.free()
    for name in ("Cloth", "Rubber", "Skin"):
        mat = bpy.data.materials.new(name)
        mat.use_nodes = False
        mat.diffuse_color = MAT_COLOR[name]
        mesh.materials.append(mat)
    obj = bpy.data.objects.new("SM_Arms", mesh)
    bpy.context.scene.collection.objects.link(obj)
    for p in mesh.polygons:
        p.use_smooth = True
    mesh.update()
    return obj


# ---------------------------------------------------------------------------
# Armature, weights, animation
# ---------------------------------------------------------------------------

def create_armature(specs):
    arm_data = bpy.data.armatures.new("SK_Soldier_Arm")
    arm = bpy.data.objects.new("SK_Soldier_Rig", arm_data)
    bpy.context.scene.collection.objects.link(arm)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode="EDIT")
    for name, head, tail, parent, hint in specs:
        b = arm_data.edit_bones.new(name)
        b.head = head
        b.tail = tail
        b.use_connect = False
        b.use_deform = True
        if parent:
            b.parent = arm_data.edit_bones[parent]
        b.align_roll(hint)
    bpy.ops.object.mode_set(mode="OBJECT")
    return arm


def cache_rest(arm):
    rest_local = {}
    rest_rel = {}
    length = {}
    parent = {}
    for pb in arm.pose.bones:
        b = pb.bone
        rest_local[b.name] = b.matrix_local.copy()
        length[b.name] = b.length
        parent[b.name] = b.parent.name if b.parent else None
        if b.parent:
            rest_rel[b.name] = b.parent.matrix_local.inverted() @ b.matrix_local
        else:
            rest_rel[b.name] = b.matrix_local.copy()
        pb.rotation_mode = "QUATERNION"
        pb.location = (0.0, 0.0, 0.0)
        pb.rotation_quaternion = (1.0, 0.0, 0.0, 0.0)
        pb.scale = (1.0, 1.0, 1.0)
    return rest_local, rest_rel, length, parent


def swing_world(natural, y_dir):
    y_rest = Vector(natural.col[1].xyz)
    if y_rest.length < 1e-8:
        return natural.copy()
    y_rest.normalize()
    y = Vector(y_dir)
    if y.length < 1e-8:
        return natural.copy()
    y.normalize()
    q = y_rest.rotation_difference(y)
    R = q.to_matrix().to_4x4()
    M = R @ natural
    M.translation = natural.translation.copy()
    return M


def aim_world(natural, y_dir, z_hint):
    head = natural.translation.copy()
    y = Vector(y_dir).normalized()
    z = Vector(z_hint)
    z = z - y * y.dot(z)
    if z.length < 1e-6:
        z = Vector(natural.col[2].xyz)
        z = z - y * y.dot(z)
    if z.length < 1e-6:
        z = Vector((1, 0, 0))
        z = z - y * y.dot(z)
    z.normalize()
    x = y.cross(z).normalized()
    z = x.cross(y).normalized()
    return Matrix((
        (x.x, y.x, z.x, head.x),
        (x.y, y.y, z.y, head.y),
        (x.z, y.z, z.z, head.z),
        (0.0, 0.0, 0.0, 1.0),
    ))


def rotate_keep_head(world, quat):
    R = quat.to_matrix().to_4x4()
    M = R @ world
    M.translation = world.translation.copy()
    return M


def basis_from_world(name, parent_world, desired, rest_rel):
    if parent_world is None:
        basis = rest_rel[name].inverted() @ desired
    else:
        basis = (parent_world @ rest_rel[name]).inverted() @ desired
    loc, rot, _scl = basis.decompose()
    if rot.magnitude < 1e-8:
        rot = Quaternion((1, 0, 0, 0))
    else:
        rot.normalize()
    return loc, rot


def solve_two_bone(root, target, L1, L2, pole):
    root = Vector(root)
    target = Vector(target)
    pole = Vector(pole)
    span = target - root
    dist = span.length
    maxd = L1 + L2 - 1e-4
    mind = abs(L1 - L2) + 1e-4
    if dist < 1e-6:
        span = Vector((0, 0, -1))
        dist = mind
    dist = clamp(dist, mind, maxd)
    span_n = span.normalized()
    target = root + span_n * dist
    along = (L1 * L1 - L2 * L2 + dist * dist) / (2.0 * dist)
    h2 = max(0.0, L1 * L1 - along * along)
    h = math.sqrt(h2)
    pv = pole - root
    pv = pv - span_n * pv.dot(span_n)
    if pv.length < 1e-6:
        pv = Vector((0, 1, 0))
    pv.normalize()
    knee = root + span_n * along + pv * h
    return knee, target


def reachable(hip, target, maxlen):
    hip = Vector(hip)
    target = Vector(target)
    delta = target - hip
    dist = delta.length
    maxd = maxlen * 0.992
    if dist <= maxd or dist < 1e-6:
        return target
    vert = delta.z
    # Prefer keeping the requested height (foot on the ground) and shorten the stride.
    hmax_sq = maxd * maxd - vert * vert
    if hmax_sq > 1e-6:
        horiz = Vector((delta.x, delta.y, 0.0))
        if horiz.length > 1e-6:
            horiz = horiz.normalized() * math.sqrt(hmax_sq)
        return Vector((hip.x + horiz.x, hip.y + horiz.y, hip.z + vert))
    return hip + delta * (maxd / dist)


def natural_of(name, worlds, rest_rel, parent):
    p = parent[name]
    if p is None:
        return rest_rel[name].copy()
    return worlds[p] @ rest_rel[name]


def apply_two_bone(worlds, rest_rel, parent, length, names, target, pole, plant_foot=None, foot_pitch=0.0):
    """names = (thigh, calf, foot). plant_foot is a world yaw direction or None to follow the chain."""
    thigh, calf, foot = names
    nat_th = natural_of(thigh, worlds, rest_rel, parent)
    hip = nat_th.translation.copy()
    L1 = length[thigh]
    L2 = length[calf]
    ankle = reachable(hip, target, L1 + L2)
    knee, ankle = solve_two_bone(hip, ankle, L1, L2, pole)
    worlds[thigh] = swing_world(nat_th, knee - hip)
    nat_cf = natural_of(calf, worlds, rest_rel, parent)
    worlds[calf] = swing_world(nat_cf, ankle - nat_cf.translation)
    nat_ft = natural_of(foot, worlds, rest_rel, parent)
    if plant_foot is None:
        worlds[foot] = swing_world(nat_ft, ankle - knee)
    else:
        # Flat sole: match the rest foot orientation, then pitch around world X.
        rest = rest_rel  # unused, orientation comes from the bind matrix stored outside
        M = plant_foot.copy()
        M.translation = nat_ft.translation.copy()
        if abs(foot_pitch) > 1e-4:
            M = rotate_keep_head(M, Quaternion(Vector((1, 0, 0)), foot_pitch))
        worlds[foot] = M
    return hip, knee, ankle


class Rig:
    def __init__(self, arm, rest_local, rest_rel, length, parent):
        self.arm = arm
        self.rest_local = rest_local
        self.rest_rel = rest_rel
        self.length = length
        self.parent = parent
        self.order = [b.name for b in arm.data.bones]  # creation order, parents first

    def channels_for(self, worlds):
        out = {}
        parent_world = {None: None}
        for name in self.order:
            desired = worlds[name]
            p = self.parent[name]
            pw = None if p is None else worlds[p]
            loc, rot = basis_from_world(name, pw, desired, self.rest_rel)
            out[name] = (loc, rot)
            parent_world[name] = desired
        return out

    def assign(self, worlds):
        ch = self.channels_for(worlds)
        for pb in self.arm.pose.bones:
            loc, rot = ch[pb.name]
            pb.rotation_mode = "QUATERNION"
            pb.location = loc
            pb.rotation_quaternion = rot
            pb.scale = (1.0, 1.0, 1.0)
        return ch


def pose_body(rig, pelvis_pos, pelvis_q, spine_pitch=0.0, spine_yaw=0.0, spine_roll=0.0,
              head_pitch=0.0, head_yaw=0.0,
              ankles=None, poles=None, foot_pitch=None,
              wrists=None, elbow_poles=None):
    """Build world matrices for a full-body pose. ankles/wrists are world targets."""
    worlds = {}
    worlds["root"] = rig.rest_local["root"].copy()
    pelvis_rest = rig.rest_local["pelvis"].copy()
    P = pelvis_q.to_matrix().to_4x4() @ pelvis_rest
    P.translation = Vector(pelvis_pos)
    worlds["pelvis"] = P

    # Spine chain. Extra pitch/yaw/roll are applied in world space, parent to child,
    # so they accumulate into a curve instead of a rigid plank.
    pitch_share = {
        "spine_01": 0.20,
        "spine_02": 0.35,
        "spine_03": 0.30,
        "neck": 0.10,
        "head": 0.05,
    }
    yaw_share = {
        "spine_01": 0.15,
        "spine_02": 0.35,
        "spine_03": 0.35,
        "neck": 0.10,
        "head": 0.05,
    }
    for name in ("spine_01", "spine_02", "spine_03", "neck", "head"):
        nat = natural_of(name, worlds, rig.rest_rel, rig.parent)
        q = Quaternion((1, 0, 0, 0))
        q = Quaternion(Vector((1, 0, 0)), spine_pitch * pitch_share.get(name, 0.0)) @ q
        q = Quaternion(Vector((0, 0, 1)), spine_yaw * yaw_share.get(name, 0.0)) @ q
        q = Quaternion(Vector((0, 1, 0)), spine_roll * pitch_share.get(name, 0.0)) @ q
        if name == "head":
            q = Quaternion(Vector((1, 0, 0)), head_pitch) @ q
            q = Quaternion(Vector((0, 0, 1)), head_yaw) @ q
        worlds[name] = rotate_keep_head(nat, q)

    for name in ("clavicle_l", "clavicle_r"):
        worlds[name] = natural_of(name, worlds, rig.rest_rel, rig.parent)

    # Arms
    if wrists is None:
        wrists = {}
    if elbow_poles is None:
        elbow_poles = {}
    for side in ("l", "r"):
        thigh_names = (f"upperarm_{side}", f"lowerarm_{side}", f"hand_{side}")
        # Shoulder is the upperarm head.
        nat = natural_of(f"upperarm_{side}", worlds, rig.rest_rel, rig.parent)
        shoulder = nat.translation.copy()
        target = wrists.get(side)
        if target is None:
            # Hang the hand near the rest direction.
            rest_y = Vector(rig.rest_local[f"upperarm_{side}"].col[1].xyz).normalized()
            target = shoulder + rest_y * (rig.length[f"upperarm_{side}"] + rig.length[f"lowerarm_{side}"] * 0.92)
        pole = elbow_poles.get(side)
        if pole is None:
            sign = -1.0 if side == "l" else 1.0
            pole = (shoulder + Vector(target)) * 0.5 + Vector((sign * 0.15, -0.55, 0.0))
        # Reuse the leg solver; the "foot" is the hand and we let it follow the forearm.
        apply_two_bone(
            worlds, rig.rest_rel, rig.parent, rig.length,
            thigh_names, target, pole, plant_foot=None,
        )

    # Legs
    if ankles is None:
        ankles = {}
    if poles is None:
        poles = {}
    if foot_pitch is None:
        foot_pitch = {"l": 0.0, "r": 0.0}
    for side in ("l", "r"):
        target = ankles.get(side)
        if target is None:
            target = Vector(rig.rest_local[f"foot_{side}"].translation)
        pole = poles.get(side)
        if pole is None:
            pole = (Vector(target) + Vector((0, 0, 1))) + Vector((0, 0.45, 0))
        apply_two_bone(
            worlds, rig.rest_rel, rig.parent, rig.length,
            (f"thigh_{side}", f"calf_{side}", f"foot_{side}"),
            target, pole,
            plant_foot=rig.rest_local[f"foot_{side}"],
            foot_pitch=foot_pitch.get(side, 0.0),
        )
    return worlds


def foot_cycle(phase, stride, lift, stance=0.62):
    """phase 0 = contact with the foot forward. Returns (y, z_lift, pitch)."""
    p = phase % 1.0
    if p < stance:
        u = p / stance
        # Ease the slide so contact and toe-off are not linear pops.
        s = u * u * (3.0 - 2.0 * u)
        y = stride * (1.0 - 2.0 * s)
        z = 0.0
        # Heel strike at the start, flat through midstance, a little toe-off at the end.
        if u < 0.18:
            pitch = lerp(0.22, 0.0, u / 0.18)
        elif u > 0.75:
            pitch = lerp(0.0, -0.35, (u - 0.75) / 0.25)
            z = lerp(0.0, lift * 0.15, (u - 0.75) / 0.25)
        else:
            pitch = 0.0
    else:
        u = (p - stance) / (1.0 - stance)
        s = u * u * (3.0 - 2.0 * u)
        y = -stride + s * (2.0 * stride)
        z = math.sin(u * math.pi) * lift
        # Toe drops through the swing and comes up for the next heel strike.
        pitch = lerp(-0.45, 0.28, s)
    return y, z, pitch


def arm_target(shoulder, side, swing, style):
    """swing +1 means this arm is back. style is walk/run/crouch/idle/fall/death."""
    sign = -1.0 if side == "l" else 1.0
    if style == "run":
        y = -0.10 * swing
        z = -0.30 - 0.05 * abs(swing)
        x = sign * 0.06
        # Elbows stay bent: pull the wrist back toward the shoulder a bit.
        reach = 0.46
    elif style == "crouch":
        y = 0.28 - 0.08 * swing
        z = -0.22
        x = sign * 0.02
        reach = 0.46
    elif style == "idle":
        y = 0.04 - 0.05 * swing
        z = -0.48
        x = sign * 0.07
        reach = 0.54
    elif style == "fall":
        y = 0.05
        z = -0.15 - 0.10 * swing
        x = sign * 0.28
        reach = 0.55
    else:
        y = -0.16 * swing
        z = -0.42
        x = sign * 0.05
        reach = 0.52
    offset = Vector((x, y, z))
    if offset.length > 1e-6:
        offset = offset.normalized() * reach
    return shoulder + offset


def _shoulder(worlds, rig, side):
    return natural_of(f"upperarm_{side}", worlds, rig.rest_rel, rig.parent).translation.copy()


def pose_locomotion(rig, frame, cycle, kind):
    """kind: walk, run, crouch_walk."""
    # Bias the cycle so walk frame 8 is a full stride (left contact), which is
    # the pose the preview camera has to show.
    bias = {"walk": -7.0 / 32.0, "run": -5.0 / 24.0, "crouch_walk": -7.0 / 32.0}[kind]
    phase = ((frame - 1) / float(cycle) + bias) % 1.0
    if kind == "run":
        stride, lift, stance = 0.34, 0.22, 0.36
        bob_amp, sway_amp = 0.040, 0.045
        lean, arm_style = -0.28, "run"
        pelvis_z = STAND_PELVIS_Z
        step_x = 0.12
    elif kind == "crouch_walk":
        stride, lift, stance = 0.14, 0.05, 0.64
        bob_amp, sway_amp = 0.010, 0.028
        lean, arm_style = 0.34, "crouch"
        pelvis_z = CROUCH_PELVIS_Z
        step_x = 0.20
    else:
        stride, lift, stance = 0.26, 0.10, 0.62
        bob_amp, sway_amp = 0.016, 0.032
        lean, arm_style = 0.08, "walk"
        pelvis_z = STAND_PELVIS_Z
        step_x = 0.115

    bob = -bob_amp * math.cos(4.0 * math.pi * phase)
    sway = -sway_amp * math.cos(2.0 * math.pi * phase)  # toward the stance (left) foot at phase 0
    yaw = -0.10 * math.cos(2.0 * math.pi * phase)
    roll = 0.05 * math.sin(2.0 * math.pi * phase)
    if kind == "run":
        yaw *= 1.25
        roll *= 1.3
    if kind == "crouch_walk":
        yaw *= 0.65

    pelvis_pos = Vector((sway, 0.0, pelvis_z + bob))
    pelvis_q = Quaternion(Vector((1, 0, 0)), lean * 0.35 + (-0.04 if kind != "run" else -0.02))
    pelvis_q = Quaternion(Vector((0, 0, 1)), yaw * 0.55) @ pelvis_q
    pelvis_q = Quaternion(Vector((0, 1, 0)), roll) @ pelvis_q

    # A first pass with neutral arms so the spine (and therefore the shoulders) settle.
    ankles = {}
    pitches = {}
    poles = {}
    for side, offset in (("l", 0.0), ("r", 0.5)):
        y, z, pitch = foot_cycle(phase + offset, stride, lift, stance)
        sign = -1.0 if side == "l" else 1.0
        ankles[side] = Vector((sign * step_x, y, ANKLE_Z + z))
        pitches[side] = pitch
        # Crouch knees bow outward so the bend reads from the front, not only in profile.
        if kind == "crouch_walk":
            poles[side] = Vector((sign * 0.55, y + 0.20, 0.45))
        else:
            poles[side] = Vector((sign * step_x, y + 0.25, ANKLE_Z + z + 0.55))

    worlds = pose_body(
        rig, pelvis_pos, pelvis_q,
        spine_pitch=lean, spine_yaw=-yaw * 0.85, spine_roll=-roll * 0.4,
        head_pitch=-lean * 0.15, head_yaw=-yaw * 0.25,
        ankles=ankles, poles=poles, foot_pitch=pitches,
    )
    # Arms opposite the legs. swing +1 at phase 0 puts the LEFT arm back
    # while the left foot is forward.
    wrists = {}
    elbow_poles = {}
    swing = math.cos(2.0 * math.pi * phase)
    for side, sgn in (("l", 1.0), ("r", -1.0)):
        sh = _shoulder(worlds, rig, side)
        wrists[side] = arm_target(sh, side, swing * sgn, arm_style)
        sign = -1.0 if side == "l" else 1.0
        elbow_poles[side] = (sh + wrists[side]) * 0.5 + Vector((sign * 0.20, -0.50, 0.02))
    worlds = pose_body(
        rig, pelvis_pos, pelvis_q,
        spine_pitch=lean, spine_yaw=-yaw * 0.85, spine_roll=-roll * 0.4,
        head_pitch=-lean * 0.15, head_yaw=-yaw * 0.25,
        ankles=ankles, poles=poles, foot_pitch=pitches,
        wrists=wrists, elbow_poles=elbow_poles,
    )
    return worlds


def pose_idle(rig, frame, frames=40):
    phase = ((frame - 1) % frames) / float(frames)
    breath = math.sin(2.0 * math.pi * phase)
    shift = math.sin(2.0 * math.pi * phase)
    pelvis_pos = Vector((0.022 * shift, 0.0, STAND_PELVIS_Z + 0.006 * breath))
    pelvis_q = Quaternion(Vector((0, 1, 0)), 0.03 * shift)
    pelvis_q = Quaternion(Vector((0, 0, 1)), 0.02 * shift) @ pelvis_q
    ankles = {
        "l": Vector((-0.11, 0.01 + 0.005 * shift, ANKLE_Z)),
        "r": Vector((0.11, -0.005 - 0.005 * shift, ANKLE_Z)),
    }
    poles = {
        "l": Vector((-0.11, 0.40, 0.7)),
        "r": Vector((0.11, 0.40, 0.7)),
    }
    worlds = pose_body(
        rig, pelvis_pos, pelvis_q,
        spine_pitch=-0.05 * breath,  # chest rises / opens on the inhale
        spine_yaw=0.03 * shift,
        spine_roll=-0.02 * shift,
        head_pitch=0.02 * breath,
        head_yaw=-0.04 * shift,
        ankles=ankles, poles=poles,
    )
    wrists = {}
    poles_e = {}
    for side, sgn in (("l", 1.0), ("r", -1.0)):
        sh = _shoulder(worlds, rig, side)
        # Quiet arm sway, opposite the hip shift so the body doesn't look locked.
        wrists[side] = arm_target(sh, side, 0.35 * shift * sgn, "idle")
        sign = -1.0 if side == "l" else 1.0
        poles_e[side] = (sh + wrists[side]) * 0.5 + Vector((sign * 0.1, -0.4, 0))
    return pose_body(
        rig, pelvis_pos, pelvis_q,
        spine_pitch=-0.05 * breath,
        spine_yaw=0.03 * shift,
        spine_roll=-0.02 * shift,
        head_pitch=0.02 * breath,
        head_yaw=-0.04 * shift,
        ankles=ankles, poles=poles,
        wrists=wrists, elbow_poles=poles_e,
    )


def pose_crouch_idle(rig, frame, frames=24):
    phase = ((frame - 1) % frames) / float(frames)
    breath = math.sin(2.0 * math.pi * phase)
    shift = math.sin(2.0 * math.pi * phase)
    pelvis_pos = Vector((0.018 * shift, 0.03, CROUCH_PELVIS_Z + 0.004 * breath))
    pelvis_q = Quaternion(Vector((1, 0, 0)), 0.16)
    pelvis_q = Quaternion(Vector((0, 1, 0)), 0.035 * shift) @ pelvis_q
    # Feet forward and wide. Knee poles sit outside the feet so the thighs
    # splay and the crouch reads from the front while the pelvis stays at 1.05 m.
    ankles = {
        "l": Vector((-0.20, 0.16, ANKLE_Z)),
        "r": Vector((0.20, 0.12, ANKLE_Z)),
    }
    poles = {
        "l": Vector((-0.55, 0.40, 0.40)),
        "r": Vector((0.55, 0.36, 0.40)),
    }
    pitch = 0.28 - 0.03 * breath
    worlds = pose_body(
        rig, pelvis_pos, pelvis_q,
        spine_pitch=pitch,
        spine_roll=-0.02 * shift,
        head_pitch=-0.12,
        ankles=ankles, poles=poles,
    )
    wrists = {}
    poles_e = {}
    for side in ("l", "r"):
        sh = _shoulder(worlds, rig, side)
        sign = -1.0 if side == "l" else 1.0
        wrists[side] = sh + Vector((sign * 0.02, 0.30, -0.16))
        poles_e[side] = (sh + wrists[side]) * 0.5 + Vector((sign * 0.12, -0.20, -0.05))
    return pose_body(
        rig, pelvis_pos, pelvis_q,
        spine_pitch=pitch,
        spine_roll=-0.02 * shift,
        head_pitch=-0.12,
        ankles=ankles, poles=poles,
        wrists=wrists, elbow_poles=poles_e,
    )


def pose_fall(rig, frame, frames=16):
    t = (frame - 1) / float(frames - 1)
    wobble = math.sin(t * math.pi * 2.0)
    pelvis_pos = Vector((0.01 * wobble, 0.0, STAND_PELVIS_Z + 0.04 + 0.03 * math.sin(t * math.pi)))
    pelvis_q = Quaternion(Vector((1, 0, 0)), -0.08 + 0.05 * wobble)
    pelvis_q = Quaternion(Vector((0, 0, 1)), 0.08 * wobble) @ pelvis_q
    # Both feet off the ground, knees soft.
    ankles = {
        "l": Vector((-0.14, 0.06, 0.28 + 0.06 * math.sin(t * math.pi))),
        "r": Vector((0.16, -0.02, 0.34 + 0.05 * math.cos(t * math.pi))),
    }
    poles = {
        "l": Vector((-0.14, 0.35, 0.8)),
        "r": Vector((0.16, 0.30, 0.85)),
    }
    pitches = {"l": 0.4, "r": 0.25}
    worlds = pose_body(
        rig, pelvis_pos, pelvis_q,
        spine_pitch=-0.12, spine_yaw=0.05 * wobble,
        head_pitch=0.1, head_yaw=-0.1 * wobble,
        ankles=ankles, poles=poles, foot_pitch=pitches,
    )
    wrists = {}
    poles_e = {}
    for side, sgn in (("l", 1.0), ("r", -1.0)):
        sh = _shoulder(worlds, rig, side)
        wrists[side] = arm_target(sh, side, wobble * sgn, "fall")
        sign = -1.0 if side == "l" else 1.0
        poles_e[side] = (sh + wrists[side]) * 0.5 + Vector((sign * 0.2, -0.2, 0.2))
    return pose_body(
        rig, pelvis_pos, pelvis_q,
        spine_pitch=-0.12, spine_yaw=0.05 * wobble,
        head_pitch=0.1, head_yaw=-0.1 * wobble,
        ankles=ankles, poles=poles, foot_pitch=pitches,
        wrists=wrists, elbow_poles=poles_e,
    )


def pose_death(rig, frame, frames=36):
    t = (frame - 1) / float(frames - 1)
    buckle = smoother(min(1.0, t / 0.22))
    fall = smoother(clamp((t - 0.12) / 0.62, 0.0, 1.0))
    settle = smoother(clamp((t - 0.72) / 0.28, 0.0, 1.0))

    # Drop into a deep knee buckle, then rotate onto the back.
    z = lerp(STAND_PELVIS_Z, 0.82, buckle)
    z = lerp(z, 0.175, fall)
    z += 0.018 * math.sin(settle * math.pi) * (1.0 - settle)
    y = lerp(0.0, -0.04, fall)
    pelvis_pos = Vector((0.0, y, z))

    # Positive X rotation swings the head backward (-Y) and turns the chest up.
    lean_back = lerp(0.0, 1.55, fall)
    pelvis_q = Quaternion(Vector((1, 0, 0)), lean_back)
    # A small roll so the settle isn't perfectly symmetrical.
    pelvis_q = Quaternion(Vector((0, 1, 0)), lerp(0.0, 0.06, settle)) @ pelvis_q

    # Feet stay down while he buckles, then slide out as the back hits.
    rest_l = Vector((-0.11, 0.02, ANKLE_Z))
    rest_r = Vector((0.11, -0.02, ANKLE_Z))
    end_l = Vector((-0.18, 0.62, ANKLE_Z))
    end_r = Vector((0.20, 0.48, ANKLE_Z + 0.02))
    # During the buckle the feet stay planted; during the fall they shoot forward.
    ankles = {
        "l": vlerp(rest_l, end_l, fall),
        "r": vlerp(rest_r, end_r, fall),
    }
    # Knee poles swing from forward to upward so the knees point at the sky
    # once he is on his back, instead of locking straight.
    poles = {}
    for side, ankle in ankles.items():
        forward = Vector((0.0, 0.55, 0.15))
        upward = Vector((0.0, 0.15, 0.85))
        poles[side] = Vector(ankle) + vlerp(forward, upward, fall)

    pitches = {
        "l": lerp(0.0, 0.35, fall),
        "r": lerp(0.0, 0.15, fall),
    }
    # Upper spine adds a little more extension so the helmet settles back,
    # not tucked onto the chest. Negative pitch would curl him into a sit-up.
    extra_arch = lerp(0.0, -0.25, fall)

    worlds = pose_body(
        rig, pelvis_pos, pelvis_q,
        spine_pitch=extra_arch,
        head_pitch=lerp(0.0, -0.20, fall),
        ankles=ankles, poles=poles, foot_pitch=pitches,
    )
    wrists = {}
    poles_e = {}
    for side in ("l", "r"):
        sh = _shoulder(worlds, rig, side)
        sign = -1.0 if side == "l" else 1.0
        hang = arm_target(sh, side, 0.2 * sign, "idle")
        # End splayed, just off the ground, elbows soft (not a T).
        splay_dir = Vector((sign * 0.62, -0.18, -0.08)).normalized()
        splay = sh + splay_dir * 0.48
        splay.z = max(0.06, lerp(sh.z - 0.35, 0.07, fall))
        wrists[side] = vlerp(hang, splay, fall)
        poles_e[side] = (sh + wrists[side]) * 0.5 + Vector((sign * 0.05, -0.35, 0.15 * (1.0 - fall)))
    return pose_body(
        rig, pelvis_pos, pelvis_q,
        spine_pitch=extra_arch,
        head_pitch=lerp(0.0, -0.20, fall),
        ankles=ankles, poles=poles, foot_pitch=pitches,
        wrists=wrists, elbow_poles=poles_e,
    )


def bake_action(rig, name, f0, f1, pose_fn):
    arm = rig.arm
    act = bpy.data.actions.new(name)
    act.use_fake_user = True
    if arm.animation_data is None:
        arm.animation_data_create()
    arm.animation_data.action = act
    slot = act.slots.new(arm.id_type, "Soldier") if len(act.slots) == 0 else act.slots[0]
    try:
        arm.animation_data.action_slot = slot
    except Exception:
        pass
    for f in range(f0, f1 + 1):
        worlds = pose_fn(f)
        rig.assign(worlds)
        for pb in arm.pose.bones:
            pb.keyframe_insert(data_path="rotation_quaternion", frame=f)
            pb.keyframe_insert(data_path="location", frame=f)
    # Linear keys so bezier handles cannot bow a planted foot off the ground
    # if something downstream samples between frames. Export samples on keys.
    try:
        bag = act.layers[0].strips[0].channelbag(slot)
        curves = bag.fcurves
    except Exception:
        curves = act.layers[0].strips[0].channelbags[0].fcurves
    for fc in curves:
        for kp in fc.keyframe_points:
            kp.interpolation = "LINEAR"
    return act


# Envelope radii. Overlapping radii blend the shoulder, hip, and ankle so
# separate shells stay glued when the pose leaves the A-pose bind.
BONE_RADIUS = {
    "pelvis": 0.22,
    "spine_01": 0.20,
    "spine_02": 0.22,
    "spine_03": 0.20,
    "neck": 0.09,
    "head": 0.16,
    "clavicle_l": 0.12,
    "clavicle_r": 0.12,
    "upperarm_l": 0.105,
    "upperarm_r": 0.105,
    "lowerarm_l": 0.080,
    "lowerarm_r": 0.080,
    "hand_l": 0.075,
    "hand_r": 0.075,
    "thigh_l": 0.135,
    "thigh_r": 0.135,
    "calf_l": 0.105,
    "calf_r": 0.105,
    "foot_l": 0.140,
    "foot_r": 0.140,
}


def parent_and_weight(mesh_obj, arm):
    bpy.ops.object.mode_set(mode="OBJECT")
    bpy.ops.object.select_all(action="DESELECT")
    mesh_obj.select_set(True)
    arm.select_set(True)
    bpy.context.view_layer.objects.active = arm
    # Required bind. Heat weighting fails on the overlapping shells, so the
    # influences below replace it with a distance blend on the same groups.
    bpy.ops.object.parent_set(type="ARMATURE_AUTO")
    groups = {g.name for g in mesh_obj.vertex_groups}
    missing = [b.name for b in arm.data.bones if b.name not in groups]
    for name in missing:
        mesh_obj.vertex_groups.new(name=name)
    vg_by_name = {g.name: g for g in mesh_obj.vertex_groups}

    bones = []
    for b in arm.data.bones:
        if b.name == "root":
            continue
        bones.append((b.name, Vector(b.head_local), Vector(b.tail_local), BONE_RADIUS.get(b.name, 0.10)))

    def influence(p, a, b, radius):
        ab = b - a
        L2 = ab.length_squared
        if L2 < 1e-10:
            d = (p - a).length
        else:
            t = clamp((p - a).dot(ab) / L2, 0.0, 1.0)
            d = (p - (a + ab * t)).length
        if d >= radius:
            return 0.0
        return (1.0 - d / radius) ** 2

    for v in mesh_obj.data.vertices:
        scores = []
        p = Vector(v.co)
        # Helmet shell and visor stay on the head, not the neck.
        head_boost = 2.4 if p.z > 1.70 else 1.0
        for name, a, b, radius in bones:
            w = influence(p, a, b, radius)
            if name == "head":
                w *= head_boost
            if w > 0.02:
                scores.append((w, name))
        if not scores:
            best = None
            best_d = 1e9
            for name, a, b, _radius in bones:
                ab = b - a
                L2 = ab.length_squared
                t = 0.0 if L2 < 1e-10 else clamp((p - a).dot(ab) / L2, 0.0, 1.0)
                d = (p - (a + ab * t)).length
                if d < best_d:
                    best_d = d
                    best = name
            scores = [(1.0, best)]
        scores.sort(reverse=True)
        scores = scores[:4]
        total = sum(w for w, _ in scores) or 1.0
        for g in list(v.groups):
            mesh_obj.vertex_groups[g.group].remove([v.index])
        for w, name in scores:
            vg_by_name[name].add([v.index], w / total, "REPLACE")

    # Pin overlapping caps to the joint so a bend cannot open a hole.
    # bias is the share kept on the parent bone (the side that stays with the body).
    joint_pairs = []
    for side in ("l", "r"):
        joint_pairs.extend([
            ("clavicle_" + side, "upperarm_" + side, arm.data.bones["upperarm_" + side].head_local, 0.125, 0.78),
            ("upperarm_" + side, "lowerarm_" + side, arm.data.bones["lowerarm_" + side].head_local, 0.070, 0.50),
            ("lowerarm_" + side, "hand_" + side, arm.data.bones["hand_" + side].head_local, 0.055, 0.50),
            ("pelvis", "thigh_" + side, arm.data.bones["thigh_" + side].head_local, 0.135, 0.70),
            ("thigh_" + side, "calf_" + side, arm.data.bones["calf_" + side].head_local, 0.090, 0.50),
            ("calf_" + side, "foot_" + side, arm.data.bones["foot_" + side].head_local, 0.095, 0.40),
        ])
    for v in mesh_obj.data.vertices:
        p = Vector(v.co)
        best = None
        best_d = 1e9
        for parent_n, child_n, head, radius, bias in joint_pairs:
            d = (p - Vector(head)).length
            if d < radius and d < best_d:
                best_d = d
                best = (parent_n, child_n, bias, d, radius)
        if best is None:
            continue
        parent_n, child_n, bias, d, radius = best
        # Near the joint center, favor the parent so the cap stays on the body.
        t = d / radius
        parent_w = bias * (1.0 - 0.35 * t)
        child_w = 1.0 - parent_w
        for g in list(v.groups):
            mesh_obj.vertex_groups[g.group].remove([v.index])
        vg_by_name[parent_n].add([v.index], parent_w, "REPLACE")
        vg_by_name[child_n].add([v.index], child_w, "REPLACE")
    return len(mesh_obj.data.vertices)


def apply_transforms(obj):
    bpy.ops.object.mode_set(mode="OBJECT")
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)


def look_at(obj, target):
    direction = Vector(target) - obj.location
    obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()


def render_preview(scene, filepath, cam_loc, target, hide):
    scene.camera = scene.camera
    cam = scene.camera
    cam.location = Vector(cam_loc)
    look_at(cam, Vector(target))
    for obj, hidden in hide:
        obj.hide_render = hidden
        obj.hide_set(hidden)
    scene.render.filepath = str(filepath)
    bpy.ops.render.render(write_still=True)


def deformed_bounds(obj, frame):
    bpy.context.scene.frame_set(frame)
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    tmp = bpy.data.meshes.new_from_object(obj.evaluated_get(dg), depsgraph=dg)
    zs = [v.co.z for v in tmp.vertices]
    ys = [v.co.y for v in tmp.vertices]
    info = (min(zs), max(zs), min(ys), max(ys))
    bpy.data.meshes.remove(tmp)
    return info


def group_min_z(obj, group, frame, min_w=0.45):
    bpy.context.scene.frame_set(frame)
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    tmp = bpy.data.meshes.new_from_object(obj.evaluated_get(dg), depsgraph=dg)
    gi = obj.vertex_groups[group].index
    zs = []
    for v in obj.data.vertices:
        for g in v.groups:
            if g.group == gi and g.weight >= min_w:
                zs.append(tmp.vertices[v.index].co.z)
                break
    bpy.data.meshes.remove(tmp)
    return min(zs) if zs else None


def main():
    import bmesh  # noqa: F401  (helpers refer to the module global)

    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.scale_length = 1.0
    scene.render.fps = 30
    scene.frame_start = 1
    scene.frame_end = 40

    P = build_joint_table()
    specs = bone_specs(P)
    # Sanity: upper arm angle from horizontal.
    for side in ("l", "r"):
        d = P[f"elbow_{side}"] - P[f"shoulder_{side}"]
        horiz = math.sqrt(d.x * d.x + d.y * d.y)
        ang = math.degrees(math.atan2(-d.z, horiz))
        print(f"arm {side} degrees below horizontal: {ang:.1f}")

    arm = create_armature(specs)
    rest_local, rest_rel, length, parent = cache_rest(arm)
    rig = Rig(arm, rest_local, rest_rel, length, parent)
    print("bones", len(arm.data.bones), [b.name for b in arm.data.bones])
    print("thigh_l", round(length["thigh_l"], 3), "calf_l", round(length["calf_l"], 3),
          "leg", round(length["thigh_l"] + length["calf_l"], 3))

    mesh_obj = build_soldier_mesh(P)
    print("soldier verts (pre-weight)", len(mesh_obj.data.vertices), "faces", len(mesh_obj.data.polygons))
    zs = [v.co.z for v in mesh_obj.data.vertices]
    print("bind z", round(min(zs), 4), round(max(zs), 4))

    for p in mesh_obj.data.polygons:
        p.use_smooth = True

    apply_transforms(mesh_obj)
    apply_transforms(arm)

    fixed = parent_and_weight(mesh_obj, arm)
    print("weight fixes", fixed, "verts", len(mesh_obj.data.vertices))
    if len(mesh_obj.data.vertices) > 9000:
        raise RuntimeError(f"soldier over vert budget: {len(mesh_obj.data.vertices)}")

    # Bind-pose identity check: zero channels must reproduce rest matrices.
    rig.assign({n: rest_local[n].copy() for n in rest_local})
    bpy.context.view_layer.update()

    actions = {
        "AN_Idle": (1, 40, lambda f: pose_idle(rig, f, 40)),
        "AN_Walk": (1, 32, lambda f: pose_locomotion(rig, f, 32, "walk")),
        "AN_Run": (1, 24, lambda f: pose_locomotion(rig, f, 24, "run")),
        "AN_CrouchIdle": (1, 24, lambda f: pose_crouch_idle(rig, f, 24)),
        "AN_CrouchWalk": (1, 32, lambda f: pose_locomotion(rig, f, 32, "crouch_walk")),
        "AN_Fall": (1, 16, lambda f: pose_fall(rig, f, 16)),
        "AN_Death": (1, 36, lambda f: pose_death(rig, f, 36)),
    }
    for name, (a, b, fn) in actions.items():
        bake_action(rig, name, a, b, fn)
        print("baked", name, b - a + 1)

    # Pose diagnostics before export.
    def head_of(bone_name, action, frame):
        acmesh.assign_action(arm, bpy.data.actions[action])
        scene.frame_set(frame)
        bpy.context.view_layer.update()
        pb = arm.pose.bones[bone_name]
        return Vector(pb.head), Vector(pb.tail), Vector(pb.y_axis), Vector(pb.z_axis)

    def report_pose(action, frame):
        pel, _, _, _ = head_of("pelvis", action, frame)
        ank_l, _, _, _ = head_of("foot_l", action, frame)
        ank_r, _, _, _ = head_of("foot_r", action, frame)
        w_l, _, _, _ = head_of("hand_l", action, frame)
        w_r, _, _, _ = head_of("hand_r", action, frame)
        hd, _, y_axis, z_axis = head_of("head", action, frame)
        print(
            f"{action} f{frame} pelvis=({pel.x:.3f},{pel.y:.3f},{pel.z:.3f}) "
            f"ankL=({ank_l.x:.3f},{ank_l.y:.3f},{ank_l.z:.3f}) "
            f"ankR=({ank_r.x:.3f},{ank_r.y:.3f},{ank_r.z:.3f}) "
            f"handL.y={w_l.y:.3f} handR.y={w_r.y:.3f} "
            f"head=({hd.x:.3f},{hd.y:.3f},{hd.z:.3f}) headY=({y_axis.x:.2f},{y_axis.y:.2f},{y_axis.z:.2f})"
        )

    report_pose("AN_Walk", 1)
    report_pose("AN_Walk", 8)
    report_pose("AN_Walk", 17)
    report_pose("AN_Run", 1)
    report_pose("AN_Run", 7)
    report_pose("AN_CrouchIdle", 8)
    report_pose("AN_CrouchWalk", 1)
    report_pose("AN_Idle", 1)
    report_pose("AN_Idle", 10)
    report_pose("AN_Fall", 8)
    report_pose("AN_Death", 1)
    report_pose("AN_Death", 18)
    report_pose("AN_Death", 36)

    # Foot contact: sole of the planted foot should meet the ground.
    for action, frame, group in (
        ("AN_Walk", 1, "foot_l"),
        ("AN_Walk", 17, "foot_r"),
        ("AN_Run", 1, "foot_l"),
        ("AN_CrouchWalk", 1, "foot_l"),
        ("AN_Idle", 10, "foot_l"),
    ):
        acmesh.assign_action(arm, bpy.data.actions[action])
        z = group_min_z(mesh_obj, group, frame)
        print(f"sole {action} f{frame} {group} minz={None if z is None else round(z, 4)}")

    acmesh.assign_action(arm, bpy.data.actions["AN_Death"])
    zmin, zmax, ymin, ymax = deformed_bounds(mesh_obj, 36)
    print(f"death bounds z {zmin:.3f}..{zmax:.3f} y {ymin:.3f}..{ymax:.3f}")

    arms = build_fp_arms()
    print("arms verts", len(arms.data.vertices))
    if len(arms.data.vertices) > 2500:
        raise RuntimeError(f"arms over vert budget: {len(arms.data.vertices)}")
    xs = [v.co.x for v in arms.data.vertices]
    ys = [v.co.y for v in arms.data.vertices]
    zs = [v.co.z for v in arms.data.vertices]
    print(
        "arms bounds",
        "x", round(min(xs), 3), round(max(xs), 3),
        "y", round(min(ys), 3), round(max(ys), 3),
        "lenY", round(max(ys) - min(ys), 3),
        "z", round(min(zs), 3), round(max(zs), 3),
    )
    apply_transforms(arms)

    # Export from the bind pose for the skinned mesh. Bone rest matrices come
    # from the edit bones, so the current pose does not change the mesh export.
    bpy.ops.object.mode_set(mode="OBJECT")
    OUT.mkdir(parents=True, exist_ok=True)
    PREVIEW.mkdir(parents=True, exist_ok=True)

    # The exporter orders bones with a set, so sibling order follows bone
    # identity. Force the required parents-first sequence. Format is unchanged.
    bone_order = [
        "root", "pelvis",
        "spine_01", "spine_02", "spine_03",
        "neck", "head",
        "clavicle_l", "upperarm_l", "lowerarm_l", "hand_l",
        "clavicle_r", "upperarm_r", "lowerarm_r", "hand_r",
        "thigh_l", "calf_l", "foot_l",
        "thigh_r", "calf_r", "foot_r",
    ]

    def _topo_fixed(armature_obj):
        by_name = {b.name: b for b in armature_obj.data.bones}
        return [by_name[n] for n in bone_order]

    acmesh._topo_bones = _topo_fixed

    sk_path = OUT / "SK_Soldier.acmesh"
    nverts, nbones = acmesh.export_skinned(str(sk_path), mesh_obj, arm)
    print("exported skinned", nverts, nbones, sk_path, sk_path.stat().st_size)
    if nverts > 9000:
        raise RuntimeError(f"skinned export has {nverts} verts, budget is 9000")

    arm_path = OUT / "SM_Arms.acmesh"
    av, ai = acmesh.export_objects(str(arm_path), [arms], cube_size=0.4)
    print("exported arms", av, ai, arm_path, arm_path.stat().st_size)
    if av > 2500:
        raise RuntimeError(f"arms export has {av} verts, budget is 2500")

    anim_ranges = {
        "AN_Idle": (1, 40),
        "AN_Walk": (1, 32),
        "AN_Run": (1, 24),
        "AN_CrouchIdle": (1, 24),
        "AN_CrouchWalk": (1, 32),
        "AN_Fall": (1, 16),
        "AN_Death": (1, 36),
    }
    for name, (a, b) in anim_ranges.items():
        path = OUT / f"{name}.acanim"
        frames, bones = acmesh.export_action(str(path), arm, name, a, b, fps=30, inplace=True)
        print("exported", name, frames, bones, path, path.stat().st_size)

    # Previews. Workbench solid, material colors, camera in front (+Y).
    scene.render.engine = "BLENDER_WORKBENCH"
    scene.render.resolution_x = 1200
    scene.render.resolution_y = 900
    scene.render.resolution_percentage = 100
    scene.render.film_transparent = False
    scene.render.image_settings.file_format = "PNG"
    scene.display.shading.light = "STUDIO"
    scene.display.shading.color_type = "MATERIAL"
    scene.display.shading.show_shadows = True
    scene.display.shading.shadow_intensity = 0.4
    try:
        scene.display.shading.show_cavity = True
    except Exception:
        pass
    scene.display.render_aa = "8"
    scene.display.shading.background_type = "VIEWPORT"
    scene.display.shading.background_color = (0.16, 0.17, 0.18)

    cam_data = bpy.data.cameras.new("PreviewCam")
    cam_data.lens = 55
    cam_data.clip_start = 0.01
    cam_data.clip_end = 80
    cam = bpy.data.objects.new("PreviewCam", cam_data)
    scene.collection.objects.link(cam)
    scene.camera = cam

    # Ground reference, preview only.
    bpy.ops.mesh.primitive_plane_add(size=6, location=(0, 0, 0))
    ground = bpy.context.active_object
    ground.name = "PreviewGround"
    gmat = bpy.data.materials.new("PreviewGround")
    gmat.use_nodes = False
    gmat.diffuse_color = (0.22, 0.23, 0.22, 1)
    ground.data.materials.append(gmat)

    arm.hide_render = True
    arm.hide_set(True)

    # Required: walk frame 8, camera in front.
    acmesh.assign_action(arm, bpy.data.actions["AN_Walk"])
    scene.frame_set(8)
    bpy.context.view_layer.update()
    render_preview(
        scene,
        PREVIEW / "soldier.png",
        cam_loc=(1.15, 4.15, 1.06),
        target=(0.0, 0.05, 0.95),
        hide=[(arms, True), (mesh_obj, False), (ground, False), (arm, True)],
    )
    cam_data.lens = 38
    render_preview(
        scene,
        PREVIEW / "arms.png",
        cam_loc=(0.48, 0.05, 0.36),
        target=(0.00, 0.40, -0.04),
        hide=[(arms, False), (mesh_obj, True), (ground, True), (arm, True)],
    )

    print("FILES")
    for p in sorted(OUT.glob("SK_Soldier.acmesh")) + sorted(OUT.glob("SM_Arms.acmesh")) + sorted(OUT.glob("AN_*.acanim")):
        print(f"  {p}  {p.stat().st_size}")
    print("DONE")


if __name__ == "__main__":
    # bmesh is used inside builders; import at module level for the helpers that
    # call bmesh.ops without a local import.
    import bmesh  # noqa: F401
    try:
        main()
    except Exception:
        traceback.print_exc()
        sys.exit(1)

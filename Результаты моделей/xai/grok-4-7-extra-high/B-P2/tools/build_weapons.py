"""Original hard-surface firearms for Ashen Coast.

Blender Z-up, weapons point along +Y (export swaps Y into Unreal +X).
One mesh per file. Material slots are the section names the game splits on.
"""

from __future__ import annotations

import math
import os
import struct
import sys
import traceback
from pathlib import Path

import bpy
import bmesh
from mathutils import Euler, Matrix, Vector

ROOT = Path("/Users/amti/bench-runs/xai-grok-4-7-extra-high-B-P2-20261216-183015/game")
sys.path.append(str(ROOT / "tools"))
import acmesh  # noqa: E402

OUT = ROOT / "AshenCoast" / "Content" / "Raw" / "Meshes"
PREV = ROOT / "tools" / "previews"

BODY, POLY, MAG, BOLT, RUBBER, GLASS, EMIT, WOOD, METAL = range(9)
NAMES = ["Body", "Polymer", "Mag", "Bolt", "Rubber", "Glass", "Emissive", "Wood", "Metal"]
ALLOWED = set(NAMES)

COLORS = {
    "Body": ((0.20, 0.205, 0.21, 1), 1.0, 0.32, 0),
    "Polymer": ((0.035, 0.036, 0.038, 1), 0.0, 0.55, 0),
    "Mag": ((0.045, 0.048, 0.040, 1), 0.05, 0.48, 0),
    "Bolt": ((0.55, 0.56, 0.57, 1), 1.0, 0.22, 0),
    "Rubber": ((0.012, 0.012, 0.012, 1), 0.0, 0.78, 0),
    "Glass": ((0.04, 0.07, 0.09, 1), 0.0, 0.04, 0),
    "Emissive": ((1.0, 0.12, 0.04, 1), 0.0, 0.3, 25),
    "Wood": ((0.28, 0.13, 0.05, 1), 0.0, 0.52, 0),
    "Metal": ((0.62, 0.63, 0.64, 1), 1.0, 0.24, 0),
}


def log(*args):
    print(*args, flush=True)


class B(object):
    def __init__(self):
        self.bm = bmesh.new()

    def _paint(self, previous, mat):
        for f in self.bm.faces:
            if f not in previous:
                f.material_index = mat
                f.smooth = True

    def box(self, center, size, mat, rot=(0, 0, 0)):
        sx, sy, sz = size
        if sx <= 0 or sy <= 0 or sz <= 0:
            return
        previous = set(self.bm.faces)
        R = Euler(rot, "XYZ").to_matrix().to_4x4()
        M = Matrix.Translation(Vector(center)) @ R @ Matrix.Diagonal((sx, sy, sz, 1.0))
        bmesh.ops.create_cube(self.bm, size=1.0, matrix=M)
        self._paint(previous, mat)

    def cyl(self, p0, p1, r0, r1, segs, mat):
        p0 = Vector(p0)
        p1 = Vector(p1)
        d = p1 - p0
        length = d.length
        if length < 1e-8 or r0 <= 0 or r1 <= 0:
            return
        previous = set(self.bm.faces)
        quat = d.normalized().to_track_quat("Z", "Y")
        M = Matrix.Translation((p0 + p1) / 2) @ quat.to_matrix().to_4x4()
        bmesh.ops.create_cone(
            self.bm,
            cap_ends=True,
            segments=int(segs),
            radius1=float(r0),
            radius2=float(r1),
            depth=float(length),
            matrix=M,
        )
        self._paint(previous, mat)

    def tube(self, p0, p1, ro, ri, segs, mat, ro1=None, ri1=None):
        ro1 = ro if ro1 is None else ro1
        ri1 = ri if ri1 is None else ri1
        if ri >= ro or ri1 >= ro1 or ro <= 0 or ri <= 0:
            return
        p0 = Vector(p0)
        p1 = Vector(p1)
        axis = p1 - p0
        if axis.length < 1e-8:
            return
        z = axis.normalized()
        up = Vector((0, 0, 1)) if abs(z.z) < 0.9 else Vector((1, 0, 0))
        x = z.cross(up).normalized()
        y = z.cross(x).normalized()
        segs = int(segs)

        def ring(origin, radius):
            vs = []
            for i in range(segs):
                a = 2.0 * math.pi * i / segs
                vs.append(self.bm.verts.new(origin + x * (math.cos(a) * radius) + y * (math.sin(a) * radius)))
            return vs

        o0, o1 = ring(p0, ro), ring(p1, ro1)
        i0, i1 = ring(p0, ri), ring(p1, ri1)

        def quad(a, b, c, d):
            f = self.bm.faces.new((a, b, c, d))
            f.material_index = mat
            f.smooth = True

        for i in range(segs):
            j = (i + 1) % segs
            quad(o0[i], o0[j], o1[j], o1[i])
            quad(i0[i], i1[i], i1[j], i0[j])
            quad(o0[i], i0[i], i0[j], o0[j])
            quad(o1[i], o1[j], i1[j], i1[i])

    def sphere(self, center, radius, mat, su=12, sv=8, scale=(1, 1, 1)):
        previous = set(self.bm.faces)
        M = Matrix.Translation(Vector(center))
        res = bmesh.ops.create_uvsphere(
            self.bm, u_segments=int(su), v_segments=int(sv), radius=float(radius), matrix=M
        )
        if scale != (1, 1, 1):
            c = Vector(center)
            sx, sy, sz = scale
            for v in res["verts"]:
                d = v.co - c
                v.co = c + Vector((d.x * sx, d.y * sy, d.z * sz))
        self._paint(previous, mat)

    def torus(self, center, major, minor, mat, seg_m=12, seg_n=6, axis="Z"):
        c = Vector(center)
        rings = []
        for i in range(seg_m):
            a = 2.0 * math.pi * i / seg_m
            ca, sa = math.cos(a), math.sin(a)
            ring = []
            for j in range(seg_n):
                b = 2.0 * math.pi * j / seg_n
                cb, sb = math.cos(b), math.sin(b)
                x = (major + minor * cb) * ca
                y = (major + minor * cb) * sa
                z = minor * sb
                if axis == "X":
                    co = Vector((z, x, y))
                elif axis == "Y":
                    co = Vector((y, z, x))
                else:
                    co = Vector((x, y, z))
                ring.append(self.bm.verts.new(c + co))
            rings.append(ring)
        for i in range(seg_m):
            ni = (i + 1) % seg_m
            for j in range(seg_n):
                nj = (j + 1) % seg_n
                f = self.bm.faces.new((rings[i][j], rings[ni][j], rings[ni][nj], rings[i][nj]))
                f.material_index = mat
                f.smooth = True

    def frustum(self, y0, y1, x0, x1, z0, z1, mat):
        xa0, xb0 = x0
        xa1, xb1 = x1
        za0, zb0 = z0
        za1, zb1 = z1
        pts = [
            (xa0, y0, za0), (xb0, y0, za0), (xb0, y0, zb0), (xa0, y0, zb0),
            (xa1, y1, za1), (xb1, y1, za1), (xb1, y1, zb1), (xa1, y1, zb1),
        ]
        vs = [self.bm.verts.new(p) for p in pts]
        faces = (
            (0, 1, 2, 3),
            (4, 7, 6, 5),
            (0, 4, 5, 1),
            (3, 2, 6, 7),
            (0, 3, 7, 4),
            (1, 5, 6, 2),
        )
        for idx in faces:
            f = self.bm.faces.new(tuple(vs[i] for i in idx))
            f.material_index = mat
            f.smooth = True

    def loft(self, rings, mat, cap=True):
        vrs = [[self.bm.verts.new(Vector(p)) for p in ring] for ring in rings]
        n = len(rings[0])
        for i in range(len(rings) - 1):
            for k in range(n):
                j = (k + 1) % n
                f = self.bm.faces.new((vrs[i][k], vrs[i][j], vrs[i + 1][j], vrs[i + 1][k]))
                f.material_index = mat
                f.smooth = True
        if cap and len(rings) >= 2:
            f0 = self.bm.faces.new(tuple(vrs[0][k] for k in range(n - 1, -1, -1)))
            f0.material_index = mat
            f0.smooth = True
            f1 = self.bm.faces.new(tuple(vrs[-1]))
            f1.material_index = mat
            f1.smooth = True

    def rail(self, y0, y1, z_mount, width, mat, sign=1.0, pitch=0.01, slot=0.0052, tooth_h=0.0031, base_h=0.0026):
        if y1 - y0 < 0.012:
            return
        cy = (y0 + y1) * 0.5
        self.box((0, cy, z_mount + sign * base_h * 0.5), (width, y1 - y0, base_h), mat)
        tooth = pitch - slot
        y = y0 + 0.001
        guard = 0
        while y + tooth < y1 - 0.0008 and guard < 80:
            zc = z_mount + sign * (base_h + tooth_h * 0.5)
            self.box((0, y + tooth * 0.5, zc), (width * 0.98, tooth, tooth_h), mat)
            y += pitch
            guard += 1

    def slotted_y(self, center, size, mat, gaps, gap_frac=0.24):
        x, y, z = center
        sx, sy, sz = size
        if gaps <= 0 or sy <= 0 or sx <= 0 or sz <= 0:
            self.box(center, size, mat)
            return
        gap = (sy * gap_frac) / gaps
        bar = (sy - gaps * gap) / (gaps + 1)
        if bar < 0.003:
            self.box(center, size, mat)
            return
        yy = y - sy * 0.5
        for i in range(gaps + 1):
            self.box((x, yy + bar * 0.5, z), (sx, bar, sz), mat)
            yy += bar
            if i < gaps:
                yy += gap

    def sleeve(self, y0, y1, hx, hz, zc, t, mat, slots=0):
        cy = (y0 + y1) * 0.5
        sy = y1 - y0
        self.box((0, cy, zc + hz - t * 0.5), (hx * 2, sy, t), mat)
        inner_h = max(0.004, (hz - t) * 2)
        side = (t, sy, inner_h)
        bot = (max(0.004, hx * 2 - 2 * t), sy, t)
        if slots <= 0:
            self.box((0, cy, zc - hz + t * 0.5), bot, mat)
            self.box((-hx + t * 0.5, cy, zc), side, mat)
            self.box((hx - t * 0.5, cy, zc), side, mat)
        else:
            self.slotted_y((0, cy, zc - hz + t * 0.5), bot, mat, slots)
            self.slotted_y((-hx + t * 0.5, cy, zc), side, mat, slots)
            self.slotted_y((hx - t * 0.5, cy, zc), side, mat, slots)

    def well(self, x0, x1, y0, y1, z0, z1, t, mat):
        cx = (x0 + x1) * 0.5
        cy = (y0 + y1) * 0.5
        cz = (z0 + z1) * 0.5
        sx, sy, sz = x1 - x0, y1 - y0, z1 - z0
        self.box((cx, y1 - t * 0.5, cz), (sx, t, sz), mat)
        self.box((cx, y0 + t * 0.5, cz), (sx, t, sz), mat)
        self.box((x0 + t * 0.5, cy, cz), (t, max(0.002, sy - 2 * t), sz), mat)
        self.box((x1 - t * 0.5, cy, cz), (t, max(0.002, sy - 2 * t), sz), mat)

    def shell(self, y0, y1, xh, z0, z1, mat, t=0.0042, port=None, open_front=False, open_rear=False):
        cy = (y0 + y1) * 0.5
        sy = y1 - y0
        zc = (z0 + z1) * 0.5
        sz = z1 - z0
        self.box((0, cy, z1 - t * 0.5), (xh * 2, sy, t), mat)
        self.box((0, cy, z0 + t * 0.5), (xh * 2, sy, t), mat)
        inner_h = max(0.003, sz - 2 * t)
        inner_w = max(0.003, xh * 2 - 2 * t)
        self.box((-xh + t * 0.5, cy, zc), (t, sy, inner_h), mat)
        if not open_rear:
            self.box((0, y0 + t * 0.5, zc), (inner_w, t, inner_h), mat)
        if not open_front:
            self.box((0, y1 - t * 0.5, zc), (inner_w, t, inner_h), mat)

        def side_span(y_a, y_b, z_a, z_b):
            if y_b - y_a < 0.003 or z_b - z_a < 0.003:
                return
            self.box((xh - t * 0.5, (y_a + y_b) * 0.5, (z_a + z_b) * 0.5), (t, y_b - y_a, z_b - z_a), mat)

        if port is None:
            side_span(y0, y1, z0 + t, z1 - t)
            return
        py0, py1, pz0, pz1 = port
        py0 = max(py0, y0)
        py1 = min(py1, y1)
        pz0 = max(pz0, z0 + t)
        pz1 = min(pz1, z1 - t)
        side_span(y0, py0, z0 + t, z1 - t)
        side_span(py1, y1, z0 + t, z1 - t)
        side_span(py0, py1, pz1, z1 - t)
        side_span(py0, py1, z0 + t, pz0)

    def stick_mag(self, center, size, mat, ribs=5):
        self.box(center, size, mat)
        x, y, z = center
        sx, sy, sz = size
        self.box((x, y, z - sz * 0.5 - 0.0035), (sx + 0.0035, sy + 0.0035, 0.007), mat)
        if ribs <= 0:
            return
        z0 = z - sz * 0.5 + 0.014
        z1 = z + sz * 0.5 - 0.012
        for i in range(ribs):
            t = z0 + (z1 - z0) * (i + 0.5) / ribs
            self.box((x, y + sy * 0.5 + 0.0007, t), (sx * 0.82, 0.0014, 0.0034), mat)

    def curved_mag(self, top, width, thick, length, curve, steps, mat):
        top = Vector(top)
        centers = []
        steps = int(steps)
        for i in range(steps + 1):
            t = i / steps
            centers.append(Vector((top.x, top.y + curve * (t ** 1.35), top.z - length * t)))
        rings = []
        side = Vector((1, 0, 0))
        for i, c in enumerate(centers):
            if i == 0:
                tan = (centers[1] - centers[0]).normalized()
            elif i == steps:
                tan = (centers[-1] - centers[-2]).normalized()
            else:
                tan = (centers[i + 1] - centers[i - 1]).normalized()
            bn = side.cross(tan)
            if bn.length < 1e-8:
                bn = Vector((0, 1, 0))
            bn.normalize()
            hw, ht = width * 0.5, thick * 0.5
            rings.append([
                c + side * (-hw) + bn * (-ht),
                c + side * (hw) + bn * (-ht),
                c + side * (hw) + bn * (ht),
                c + side * (-hw) + bn * (ht),
            ])
        self.loft(rings, mat, cap=True)
        # floor plate a touch wider at the bottom ring center
        c = centers[-1]
        self.box((c.x, c.y, c.z - 0.004), (width + 0.004, thick * 0.55, 0.008), mat)

    def grip(self, center, size, angle_deg, mat, panels=None):
        ang = math.radians(angle_deg)
        rot = (ang, 0, 0)
        self.box(center, size, mat, rot=rot)
        R = Euler(rot, "XYZ").to_matrix()
        sx, sy, sz = size
        c = Vector(center)
        for t in (-0.28, -0.06, 0.16):
            off = R @ Vector((0, 0, t * sz * 0.42))
            self.box(c + off, (sx * 1.03, sy * 0.62, sz * 0.045), mat, rot=rot)
        if panels is not None:
            self.box(center, (sx + 0.0024, sy * 0.78, sz * 0.70), panels, rot=rot)

    def guard(self, y_back, y_front, z_low, z_high, mat=BODY, bow=0.009):
        t = 0.0042
        self.box((0, (y_back + y_front) * 0.5, z_low), (bow, max(0.004, y_front - y_back), t), mat)
        self.box((0, y_front, (z_low + z_high) * 0.5), (bow, t, max(0.004, z_high - z_low)), mat)
        self.box((0, y_back, z_low + (z_high - z_low) * 0.32), (bow, t, max(0.004, (z_high - z_low) * 0.55)), mat)

    def trigger(self, y, z, mat=METAL):
        self.box((0, y, z), (0.0055, 0.008, 0.022), mat)
        self.box((0, y + 0.004, z - 0.009), (0.0065, 0.011, 0.008), mat)

    def birdcage(self, y0, y1, z, r, mat, prongs=6):
        collar = y0 + (y1 - y0) * 0.36
        self.tube((0, y0, z), (0, collar, z), r, r * 0.58, 16, mat)
        plen = max(0.006, y1 - collar)
        ymid = (collar + y1) * 0.5
        for i in range(prongs):
            a = 2.0 * math.pi * i / prongs
            R = Euler((0, a, 0), "XYZ").to_matrix()
            off = R @ Vector((r * 0.70, 0, 0))
            self.box((off.x, ymid, z + off.z), (r * 0.52, plen, r * 0.36), mat, rot=(0, a, 0))

    def brake(self, y0, y1, z, r, mat, baffles=3):
        self.tube((0, y0, z), (0, y0 + 0.012, z), r * 0.92, r * 0.42, 16, mat)
        y = y0 + 0.012
        step = max(0.008, (y1 - y - 0.010) / max(1, baffles))
        for _ in range(baffles):
            self.tube((0, y, z), (0, y + step * 0.62, z), r, r * 0.48, 16, mat)
            y += step
        self.tube((0, y1 - 0.010, z), (0, y1, z), r * 0.96, r * 0.42, 16, mat)
        return y1

    def scope(self, y0, y1, z_rail, tube_r, obj_r, sunshade=0.0, segs=16):
        """Optical axis +Y, objective toward +y1. Mount feet end on z_rail."""
        L = max(0.05, y1 - y0)
        z = z_rail + tube_r + 0.015
        bell = min(0.042, L * 0.20)
        eye = min(0.026, L * 0.13)
        segs = int(segs)
        self.tube((0, y0 + eye, z), (0, y1 - bell, z), tube_r, tube_r * 0.58, segs, BODY)
        self.tube(
            (0, y1 - bell, z), (0, y1, z),
            tube_r, tube_r * 0.50, segs, BODY,
            ro1=obj_r, ri1=obj_r * 0.70,
        )
        self.tube(
            (0, y0 + eye, z), (0, y0, z),
            tube_r, tube_r * 0.50, segs, BODY,
            ro1=tube_r * 1.16, ri1=tube_r * 0.68,
        )
        self.tube((0, y0 + eye * 0.25, z), (0, y0 + eye * 0.9, z), tube_r * 1.18, tube_r * 0.85, segs, BODY)
        if sunshade > 0.005:
            self.tube((0, y1, z), (0, y1 + sunshade, z), obj_r * 0.98, obj_r * 0.70, segs, BODY)
        self.cyl((0, y1 - 0.007, z), (0, y1 - 0.0035, z), obj_r * 0.58, obj_r * 0.58, segs, GLASS)
        self.cyl((0, y0 + 0.004, z), (0, y0 + 0.0075, z), tube_r * 0.58, tube_r * 0.58, segs, GLASS)
        mid = (y0 + y1) * 0.5
        self.cyl((0, mid + 0.008, z + tube_r * 0.15), (0, mid + 0.008, z + tube_r + 0.015), tube_r * 0.58, tube_r * 0.48, 12, BODY)
        self.cyl((tube_r * 0.25, mid - 0.006, z), (tube_r + 0.014, mid - 0.006, z), tube_r * 0.40, tube_r * 0.34, 12, BODY)
        for yy in (y0 + L * 0.34, y0 + L * 0.64):
            self.tube((0, yy - 0.005, z), (0, yy + 0.005, z), tube_r + 0.0032, tube_r * 0.52, segs, BODY)
            stem_top = z - tube_r - 0.001
            stem_bot = z_rail + 0.0055
            if stem_top - stem_bot > 0.003:
                self.box((0, yy, (stem_top + stem_bot) * 0.5), (0.016, 0.014, stem_top - stem_bot), BODY)
        mount_y0 = y0 + L * 0.30
        mount_y1 = y0 + L * 0.68
        self.box((0, (mount_y0 + mount_y1) * 0.5, z_rail + 0.0030), (0.024, mount_y1 - mount_y0, 0.006), BODY)
        self.box((-0.009, (mount_y0 + mount_y1) * 0.5, z_rail + 0.0015), (0.0065, mount_y1 - mount_y0, 0.003), BODY)
        self.box((0.009, (mount_y0 + mount_y1) * 0.5, z_rail + 0.0015), (0.0065, mount_y1 - mount_y0, 0.003), BODY)

    def flip_sight(self, y, z_base, front=False, aperture=True):
        h = 0.020 if front else 0.018
        self.box((0, y, z_base + 0.0035), (0.020, 0.016, 0.007), POLY)
        self.box((-0.0075, y, z_base + 0.006 + h * 0.5), (0.0032, 0.008, h), POLY)
        self.box((0.0075, y, z_base + 0.006 + h * 0.5), (0.0032, 0.008, h), POLY)
        if front:
            self.box((0, y, z_base + 0.008 + h * 0.35), (0.0026, 0.0032, h * 0.72), METAL)
            self.box((0, y - 0.0022, z_base + 0.008 + h * 0.62), (0.0022, 0.0014, 0.0024), EMIT)
        elif aperture:
            self.box((0, y, z_base + 0.006 + h * 0.92), (0.012, 0.0026, 0.0032), METAL)

    def bead(self, y, z, r=0.0032):
        self.cyl((0, y, z), (0, y, z + 0.010), 0.0022, 0.0016, 8, METAL)
        self.sphere((0, y, z + 0.012), r, EMIT, su=8, sv=6)

    def bipod(self, y, z, mat=METAL):
        self.box((0, y, z), (0.028, 0.034, 0.012), mat)
        for s in (-1, 1):
            p0 = (s * 0.012, y + 0.01, z - 0.004)
            p1 = (s * 0.030, y + 0.15, z - 0.010)
            self.cyl(p0, p1, 0.0042, 0.0034, 12, mat)
            self.cyl(p1, (p1[0], p1[1] + 0.012, p1[2] - 0.002), 0.006, 0.005, 10, RUBBER)

    def stock_poly(self, y_butt, y_front, z_comb, z_toe, mat=POLY):
        """Adjustable carbine stock. Outer butt face is y_butt."""
        y_pad0 = y_butt
        y_body1 = y_butt + 0.012
        # body tapers: taller toe toward the butt, comb near bore line
        self.frustum(
            y_front, y_body1,
            (-0.016, 0.016), (-0.022, 0.022),
            (z_toe + 0.028, z_comb + 0.006), (z_toe, z_comb),
            mat,
        )
        self.box((0, (y_pad0 + y_body1) * 0.5, (z_toe + z_comb) * 0.5 - 0.002), (0.048, y_body1 - y_pad0, (z_comb - z_toe) + 0.010), RUBBER)
        # cheek swell
        self.box((0, (y_front + y_body1) * 0.5 - 0.01, z_comb + 0.004), (0.028, (y_body1 - y_front) * 0.45, 0.010), mat)
        # release latch, sunk into the toe so it doesn't float under the stock
        self.box((0.0, y_front + 0.030, z_toe + 0.032), (0.014, 0.016, 0.010), METAL)

    def nonmanifold(self):
        self.bm.edges.ensure_lookup_table()
        return sum(1 for e in self.bm.edges if not e.is_manifold)

    def finish_normals(self):
        self.bm.faces.ensure_lookup_table()
        self.bm.normal_update()
        nm = self.nonmanifold()
        if nm == 0 and len(self.bm.faces) > 0:
            bmesh.ops.recalc_face_normals(self.bm, faces=list(self.bm.faces))
            self.bm.normal_update()
        return nm


def make_material(name):
    mat = bpy.data.materials.new(name)
    color, metallic, rough, emission = COLORS[name]
    mat.diffuse_color = color
    if mat.node_tree is None:
        mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = color
        bsdf.inputs["Metallic"].default_value = metallic
        bsdf.inputs["Roughness"].default_value = rough
        if emission > 0:
            bsdf.inputs["Emission Color"].default_value = color
            bsdf.inputs["Emission Strength"].default_value = emission
        if name == "Glass":
            bsdf.inputs["Transmission Weight"].default_value = 0.92
            bsdf.inputs["IOR"].default_value = 1.5
            if "Specular IOR Level" in bsdf.inputs:
                bsdf.inputs["Specular IOR Level"].default_value = 0.6
    return mat


def apply_bevel(obj, width, segments):
    mod = obj.modifiers.new("Bevel", "BEVEL")
    mod.width = float(width)
    mod.segments = int(segments)
    mod.limit_method = "ANGLE"
    mod.angle_limit = math.radians(35.0)
    mod.affect = "EDGES"
    mod.use_clamp_overlap = True
    mod.harden_normals = True
    try:
        mod.miter_outer = "MITER_SHARP"
    except Exception:
        pass
    if hasattr(mod, "material"):
        mod.material = -1
    try:
        deps = bpy.context.evaluated_depsgraph_get()
        ev = obj.evaluated_get(deps)
        new_mesh = bpy.data.meshes.new_from_object(ev, preserve_all_data_layers=True, depsgraph=deps)
        old = obj.data
        obj.modifiers.clear()
        obj.data = new_mesh
        bpy.data.meshes.remove(old)
    except Exception as exc:
        log("  bevel modifier failed, bmesh fallback:", exc)
        obj.modifiers.clear()
        bm = bmesh.new()
        bm.from_mesh(obj.data)
        bm.normal_update()
        edges = []
        limit = math.radians(35.0)
        for e in bm.edges:
            if len(e.link_faces) == 2 and e.calc_face_angle(0.0) > limit:
                edges.append(e)
        if edges:
            bmesh.ops.bevel(
                bm,
                geom=edges,
                offset=float(width),
                segments=int(segments),
                profile=0.5,
                affect="EDGES",
                clamp_overlap=True,
                offset_type="OFFSET",
            )
        bm.to_mesh(obj.data)
        bm.free()
    for p in obj.data.polygons:
        p.use_smooth = True
    try:
        bpy.context.view_layer.objects.active = obj
        obj.select_set(True)
        bpy.ops.object.shade_smooth()
    except Exception:
        pass
    try:
        bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    except Exception:
        pass


def center_origin(obj):
    verts = obj.data.vertices
    xs = [v.co.x for v in verts]
    ys = [v.co.y for v in verts]
    zs = [v.co.z for v in verts]
    c = Vector((
        (min(xs) + max(xs)) * 0.5,
        (min(ys) + max(ys)) * 0.5,
        (min(zs) + max(zs)) * 0.5,
    ))
    for v in verts:
        v.co -= c


def bounds(obj):
    xs, ys, zs = [], [], []
    for v in obj.data.vertices:
        xs.append(v.co.x)
        ys.append(v.co.y)
        zs.append(v.co.z)
    return (min(xs), max(xs), min(ys), max(ys), min(zs), max(zs))


def read_sections(path):
    data = Path(path).read_bytes()
    if data[:8] != b"ACMESH01":
        raise RuntimeError(f"bad magic {path}")
    _ver, vc, ic, sc, bc = struct.unpack_from("<5I", data, 8)
    off = 28 + vc * 44 + ic * 4
    names = []
    for _ in range(sc):
        raw = data[off:off + 32]
        name = raw.split(b"\x00", 1)[0].decode()
        _first, count = struct.unpack_from("<II", data, off + 32)
        names.append((name, count // 3))
        off += 40
    return vc, ic // 3, bc, names, len(data)


def render_preview(obj, path):
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE"
    scene.eevee.use_raytracing = True
    scene.eevee.taa_render_samples = 32
    scene.render.resolution_x = 800
    scene.render.resolution_y = 800
    scene.render.resolution_percentage = 100
    scene.render.film_transparent = False
    scene.render.image_settings.file_format = "PNG"
    scene.render.use_file_extension = False
    scene.render.filepath = str(path)
    try:
        scene.view_settings.view_transform = "AgX"
        scene.view_settings.look = "AgX - Medium High Contrast"
    except Exception:
        pass

    world = bpy.data.worlds.new("Studio")
    scene.world = world
    if world.node_tree is None:
        world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (0.46, 0.48, 0.50, 1)
        bg.inputs["Strength"].default_value = 0.42

    bpy.context.view_layer.update()
    bb = bounds(obj)
    corners = []
    for x in (bb[0], bb[1]):
        for y in (bb[2], bb[3]):
            for z in (bb[4], bb[5]):
                corners.append(Vector((x, y, z)))
    center = sum(corners, Vector()) / 8.0
    direction = Vector((0.72, 1.05, 0.40)).normalized()
    # 70mm-ish vertical fit
    # Vertical sensor is 24mm. Fit the bbox with a small margin.
    half = math.atan(12.0 / 58.0)
    tan_h = math.tan(half)
    need = 0.2
    for c in corners:
        rel = c - center
        along = rel.dot(direction)
        perp = (rel - direction * along).length
        need = max(need, along + perp / tan_h)
    dist = need * 1.06

    cam_data = bpy.data.cameras.new("Cam")
    cam_data.lens = 58
    cam_data.sensor_fit = "VERTICAL"
    cam_data.sensor_height = 24
    cam_data.clip_start = 0.02
    cam_data.clip_end = 40
    cam = bpy.data.objects.new("Cam", cam_data)
    scene.collection.objects.link(cam)
    cam.location = center + direction * dist
    look = center - cam.location
    cam.rotation_euler = look.to_track_quat("-Z", "Y").to_euler()
    scene.camera = cam

    def add_light(name, loc, energy, kind="AREA", size=0.85, color=(1, 1, 1)):
        light = bpy.data.lights.new(name, kind)
        light.energy = energy
        light.color = color
        if kind == "AREA":
            light.size = size
        if kind == "SUN":
            light.angle = math.radians(1.2)
        ob = bpy.data.objects.new(name, light)
        scene.collection.objects.link(ob)
        ob.location = Vector(loc)
        d = center - ob.location
        ob.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
        return ob

    add_light("Key", center + Vector((0.9, 1.3, 0.85)), 280, "AREA", 1.1, (1.0, 0.97, 0.93))
    add_light("Fill", center + Vector((-1.1, 0.4, 0.45)), 90, "AREA", 1.4, (0.85, 0.90, 1.0))
    add_light("Rim", center + Vector((-0.4, -1.2, 0.7)), 160, "AREA", 0.7, (0.80, 0.88, 1.0))
    add_light("Sun", center + Vector((2.0, 2.5, 3.0)), 2.4, "SUN", 1.0, (1.0, 0.98, 0.95))

    # floor just under the weapon so the contact shadow has somewhere to land
    floor_z = bb[4] - 0.012
    floor_me = bpy.data.meshes.new("Floor")
    floor = bpy.data.objects.new("Floor", floor_me)
    scene.collection.objects.link(floor)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bm.to_mesh(floor_me)
    bm.free()
    floor.location = (center.x, center.y, floor_z - 0.01)
    floor.scale = (3.5, 3.5, 0.02)
    fmat = bpy.data.materials.new("FloorMat")
    fmat.diffuse_color = (0.18, 0.185, 0.19, 1)
    if fmat.node_tree is None:
        fmat.use_nodes = True
    bsdf = fmat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = (0.16, 0.165, 0.17, 1)
        bsdf.inputs["Roughness"].default_value = 0.72
        bsdf.inputs["Metallic"].default_value = 0.0
    floor.data.materials.append(fmat)

    path.parent.mkdir(parents=True, exist_ok=True)
    bpy.context.view_layer.update()
    try:
        bpy.ops.render.render(write_still=True)
        log(f"  preview {path}")
    except Exception as exc:
        log("  eevee render failed, workbench fallback:", exc)
        scene.render.engine = "BLENDER_WORKBENCH"
        scene.display.shading.light = "STUDIO"
        scene.display.shading.color_type = "MATERIAL"
        scene.display.shading.show_shadows = True
        bpy.ops.render.render(write_still=True)
        log(f"  preview {path} (workbench)")


def export_weapon(builder, name, bevel_w, bevel_seg, preview=None, center=False, target_len=None):
    nm = builder.finish_normals()
    mesh = bpy.data.meshes.new(name)
    builder.bm.to_mesh(mesh)
    builder.bm.free()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    for mat_name in NAMES:
        obj.data.materials.append(make_material(mat_name))
    apply_bevel(obj, bevel_w, bevel_seg)
    if center:
        center_origin(obj)
    bb = bounds(obj)
    span = max(bb[1] - bb[0], bb[3] - bb[2], bb[5] - bb[4])
    length = bb[3] - bb[2]
    verts = len(obj.data.vertices)
    log(
        f"  {name} verts={verts} nonmanifold_pre={nm} "
        f"Y[{bb[2]:.3f},{bb[3]:.3f}] L={length:.3f} span={span:.3f} "
        f"X[{bb[0]:.3f},{bb[1]:.3f}] Z[{bb[4]:.3f},{bb[5]:.3f}]"
    )
    if target_len is not None and abs(span - target_len) > 0.035:
        log(f"  WARNING span {span:.3f} vs target {target_len:.3f}")
    if verts > 4500:
        log(f"  WARNING vertex count {verts} exceeds 4500")
    if verts < 8:
        raise RuntimeError(f"{name} has no geometry")
    path = OUT / f"{name}.acmesh"
    ev, ei = acmesh.export_objects(str(path), obj, cube_size=0.2)
    vc, tris, bones, sections, nbytes = read_sections(path)
    sec_names = [s[0] for s in sections]
    bad = [s for s in sec_names if s not in ALLOWED]
    if bad:
        raise RuntimeError(f"{name} bad sections {bad}")
    if nbytes < 1024:
        raise RuntimeError(f"{name} file too small ({nbytes} bytes)")
    log(f"  exported {path.name} bytes={nbytes} corners={vc} tris={tris} sections={sections}")
    if preview:
        render_preview(obj, PREV / preview)
    elif os.environ.get("QC") == "1":
        qdir = Path("/tmp/ac_qc")
        qdir.mkdir(parents=True, exist_ok=True)
        render_preview(obj, qdir / f"{name}.png")
    return {
        "name": name,
        "verts": verts,
        "bytes": nbytes,
        "corners": vc,
        "tris": tris,
        "sections": sec_names,
        "length": length,
        "bounds": bb,
    }


# ---------------------------------------------------------------------------
# Weapons. Origin is the firing-hand hold: palm center on the grip, except
# grenades (bbox center), optics (rail base), and the suppressor (rear face).
# ---------------------------------------------------------------------------

def build_mk4(Bld):
    bore = 0.068
    butt, muzzle = -0.300, 0.540
    b0, b1 = 0.136, 0.136 + 0.3683
    rec0, rec1 = -0.092, 0.150
    # lower — trigger guard sits behind the magazine, not inside it
    Bld.box((0, 0.028, 0.046), (0.0356, 0.236, 0.034), BODY)
    Bld.well(-0.018, 0.018, 0.062, 0.134, 0.004, 0.036, 0.0036, BODY)
    Bld.well(-0.022, 0.022, 0.058, 0.138, 0.000, 0.010, 0.0032, BODY)  # flare
    Bld.stick_mag((0, 0.098, -0.055), (0.025, 0.064, 0.155), MAG, ribs=6)
    # upper with ejection port
    Bld.shell(rec0, rec1, 0.0182, 0.056, 0.100, BODY, t=0.0040, port=(0.010, 0.082, 0.064, 0.090))
    Bld.box((0.001, 0.046, 0.078), (0.012, 0.078, 0.016), BOLT)  # carrier in the port
    # charging handle — one T, sunk into the rear of the upper
    Bld.box((0, rec0 + 0.004, 0.091), (0.012, 0.055, 0.009), BOLT)
    Bld.box((0, rec0 - 0.020, 0.091), (0.042, 0.014, 0.016), BOLT)
    # dust cover tucked into the right wall under the port
    Bld.box((0.0165, 0.046, 0.060), (0.005, 0.066, 0.020), BODY)
    # forward assist + deflector
    Bld.cyl((0.014, -0.045, 0.080), (0.024, -0.045, 0.080), 0.0046, 0.0046, 12, METAL)
    Bld.box((0.020, 0.000, 0.086), (0.006, 0.016, 0.012), BODY)
    # flat top rail
    Bld.rail(-0.055, 0.145, 0.100, 0.021, POLY)
    # barrel
    Bld.tube((0, b0, bore), (0, b1, bore), 0.0096, 0.00315, 20, BODY, ro1=0.0080, ri1=0.00315)
    Bld.birdcage(b1 - 0.004, muzzle, bore, 0.0112, BODY, prongs=6)
    # barrel nut
    Bld.cyl((0, 0.142, bore), (0, 0.162, bore), 0.016, 0.016, 6, METAL)
    # handguard
    top, bot = 0.100, 0.040
    zc, hz = (top + bot) * 0.5, (top - bot) * 0.5
    Bld.sleeve(0.150, 0.402, 0.0235, hz, zc, 0.0044, POLY, slots=0)
    Bld.rail(0.162, 0.392, top, 0.021, POLY)
    Bld.rail(0.27, 0.34, bot, 0.021, POLY, sign=-1.0)
    # gas block, sight tower rises from the block up to the rail line
    Bld.tube((0, 0.388, bore), (0, 0.422, bore), 0.0132, 0.0082, 16, BODY)
    Bld.box((0, 0.406, 0.094), (0.014, 0.020, 0.030), BODY)
    Bld.flip_sight(0.406, 0.104, front=True)
    Bld.flip_sight(-0.012, 0.1056, front=False)
    # vertical foregrip planted in the handguard
    Bld.box((0, 0.305, 0.032), (0.026, 0.030, 0.022), POLY)
    Bld.box((0, 0.308, -0.010), (0.024, 0.028, 0.072), POLY)
    Bld.box((0, 0.310, -0.012), (0.0265, 0.018, 0.052), RUBBER)
    # buffer tube, castle nut, stock
    Bld.tube((0, rec0 + 0.01, bore - 0.004), (0, -0.255, bore - 0.004), 0.0132, 0.0085, 16, BODY)
    Bld.cyl((0, rec0 - 0.002, bore - 0.004), (0, rec0 + 0.012, bore - 0.004), 0.0165, 0.0165, 6, METAL)
    Bld.stock_poly(butt, -0.168, 0.060, 0.000, POLY)
    # grip, trigger, controls
    Bld.grip((0, -0.002, -0.004), (0.033, 0.046, 0.112), -14, RUBBER)
    Bld.trigger(0.030, 0.038)
    Bld.guard(0.014, 0.052, 0.012, 0.040, BODY)
    Bld.cyl((0.014, -0.006, 0.048), (0.021, -0.006, 0.048), 0.0062, 0.0062, 12, METAL)
    Bld.box((0.016, -0.014, 0.042), (0.008, 0.006, 0.016), METAL)
    Bld.cyl((0.016, 0.055, 0.034), (0.022, 0.055, 0.034), 0.0042, 0.0042, 12, METAL)  # mag release
    _ = muzzle


def build_kr47(Bld):
    bore = 0.064
    butt, muzzle = -0.342, 0.598
    b0 = 0.150
    b1 = b0 + 0.415
    rec0, rec1 = -0.105, 0.168
    Bld.shell(rec0, rec1, 0.020, 0.030, 0.096, BODY, t=0.0044, port=(0.02, 0.09, 0.050, 0.086))
    # dust cover hump
    Bld.frustum(rec0 + 0.01, rec1 - 0.02, (-0.016, 0.016), (-0.015, 0.015), (0.090, 0.108), (0.088, 0.100), BODY)
    Bld.box((0.006, 0.055, 0.070), (0.012, 0.07, 0.014), BOLT)
    # charging handle, right side
    Bld.cyl((0.016, 0.04, bore + 0.004), (0.046, 0.04, bore + 0.004), 0.006, 0.0075, 12, BOLT)
    Bld.box((0.050, 0.04, bore + 0.004), (0.012, 0.016, 0.018), BOLT)
    # safety bar
    Bld.box((0.023, 0.02, 0.055), (0.003, 0.09, 0.012), METAL, rot=(math.radians(-18), 0, 0))
    Bld.cyl((0.016, -0.04, 0.062), (0.026, -0.04, 0.062), 0.008, 0.008, 12, METAL)
    # rivets
    for y, z in ((-0.06, 0.05), (-0.02, 0.042), (0.10, 0.048), (0.13, 0.05), (-0.06, 0.078), (0.12, 0.078)):
        Bld.cyl((0.018, y, z), (0.023, y, z), 0.0028, 0.0028, 8, METAL)
    # rear sight block + front sight tower
    Bld.box((0, rec0 + 0.03, 0.108), (0.016, 0.028, 0.018), BODY)
    Bld.box((0, rec0 + 0.03, 0.122), (0.010, 0.004, 0.014), METAL)
    Bld.box((-0.012, 0.52, bore + 0.004), (0.004, 0.028, 0.036), BODY)
    Bld.box((0.012, 0.52, bore + 0.004), (0.004, 0.028, 0.036), BODY)
    Bld.box((0, 0.52, bore + 0.006), (0.004, 0.006, 0.028), METAL)
    Bld.box((0, 0.508, bore + 0.022), (0.003, 0.002, 0.003), EMIT)
    # wood stock
    Bld.frustum(
        -0.09, butt + 0.012,
        (-0.018, 0.018), (-0.020, 0.020),
        (0.018, 0.078), (0.004, 0.058),
        WOOD,
    )
    Bld.box((0, butt + 0.006, 0.032), (0.044, 0.012, 0.062), RUBBER)
    # wood grip
    Bld.grip((0, -0.006, -0.006), (0.032, 0.044, 0.100), -8, RUBBER)
    Bld.trigger(0.028, 0.040)
    Bld.guard(0.010, 0.046, 0.016, 0.038, BODY)
    # curved mag
    Bld.curved_mag((0, 0.092, 0.020), 0.028, 0.070, 0.195, 0.055, 7, MAG)
    Bld.well(-0.020, 0.020, 0.055, 0.132, 0.000, 0.034, 0.004, BODY)
    # barrel, gas tube, wood handguard
    Bld.tube((0, b0, bore), (0, b1, bore), 0.0096, 0.0039, 20, BODY, ro1=0.0078)
    Bld.tube((0, 0.17, bore + 0.016), (0, 0.40, bore + 0.016), 0.0062, 0.0036, 12, BODY)
    Bld.box((0, 0.40, bore + 0.010), (0.020, 0.028, 0.024), BODY)  # gas block
    Bld.frustum(0.16, 0.39, (-0.020, 0.020), (-0.018, 0.018), (bore - 0.030, bore - 0.010), (bore - 0.026, bore - 0.010), WOOD)
    Bld.frustum(0.17, 0.38, (-0.018, 0.018), (-0.016, 0.016), (bore + 0.009, bore + 0.020), (bore + 0.009, bore + 0.018), WOOD)
    Bld.brake(b1 - 0.004, muzzle, bore, 0.013, BODY, baffles=3)
    _ = (butt, muzzle)


def build_vx9(Bld):
    bore = 0.056
    butt, muzzle = -0.322, 0.298
    rec0, rec1 = -0.055, 0.120
    Bld.shell(rec0, rec1, 0.0165, 0.040, 0.086, BODY, t=0.0036, port=(0.02, 0.07, 0.050, 0.078))
    Bld.box((0, 0.04, 0.064), (0.010, 0.05, 0.012), BOLT)
    # top charging handle
    Bld.box((0, rec0 - 0.004, 0.080), (0.010, 0.030, 0.008), BOLT)
    Bld.box((0.020, rec0 + 0.006, 0.078), (0.018, 0.010, 0.010), BOLT)
    Bld.rail(-0.02, 0.10, 0.086, 0.018, POLY, pitch=0.01)
    Bld.flip_sight(-0.005, 0.091, front=False)
    # short shroud
    top, bot = 0.086, 0.030
    zc, hz = (top + bot) * 0.5, (top - bot) * 0.5
    Bld.sleeve(0.108, 0.232, 0.018, hz, zc, 0.0036, POLY, slots=0)
    Bld.rail(0.12, 0.22, top, 0.018, POLY)
    b0, b1 = 0.105, 0.105 + 0.165
    Bld.tube((0, b0, bore), (0, b1, bore), 0.0072, 0.0026, 16, BODY, ro1=0.0064)
    Bld.birdcage(b1 - 0.002, muzzle, bore, 0.0095, BODY, prongs=4)
    Bld.flip_sight(0.218, top, front=True)
    # mag-in-grip
    Bld.grip((0, 0.0, -0.006), (0.034, 0.046, 0.096), -12, POLY, panels=RUBBER)
    Bld.stick_mag((0, 0.002, -0.055), (0.020, 0.030, 0.150), MAG, ribs=5)
    Bld.trigger(0.040, 0.034)
    Bld.guard(0.018, 0.062, 0.010, 0.034, BODY)
    # folding stock, extended
    for s in (-1, 1):
        Bld.cyl((s * 0.016, rec0, bore - 0.006), (s * 0.020, butt + 0.02, bore - 0.012), 0.0042, 0.0036, 12, METAL)
    Bld.box((0, butt + 0.016, bore - 0.010), (0.062, 0.012, 0.078), POLY)
    Bld.box((0, butt + 0.006, bore - 0.010), (0.054, 0.008, 0.064), RUBBER)
    Bld.cyl((0.014, rec0 + 0.01, 0.05), (0.022, rec0 + 0.01, 0.05), 0.005, 0.005, 10, METAL)  # hinge
    _ = muzzle


def build_sable(Bld):
    bore = 0.070
    butt, muzzle = -0.362, 0.688
    b0 = 0.125
    b1 = b0 + 0.508
    rec0, rec1 = -0.100, 0.160
    Bld.box((0, 0.028, 0.048), (0.038, 0.250, 0.036), BODY)
    Bld.shell(rec0, rec1, 0.019, 0.058, 0.104, BODY, t=0.0042, port=(0.01, 0.09, 0.066, 0.094))
    Bld.box((0.002, 0.05, 0.080), (0.012, 0.08, 0.016), BOLT)
    Bld.box((0, rec0 - 0.004, 0.094), (0.012, 0.046, 0.008), BOLT)
    Bld.box((0, rec0 - 0.026, 0.094), (0.038, 0.012, 0.014), BOLT)
    Bld.rail(-0.04, 0.15, 0.104, 0.021, POLY)
    Bld.scope(-0.02, 0.160, 0.104, 0.0155, 0.021, sunshade=0.0, segs=12)
    Bld.tube((0, b0, bore), (0, b1, bore), 0.0102, 0.0032, 20, BODY, ro1=0.0082)
    Bld.brake(b1 - 0.006, muzzle, bore, 0.0145, BODY, baffles=3)
    top, bot = 0.104, 0.042
    zc, hz = (top + bot) * 0.5, (top - bot) * 0.5
    Bld.sleeve(0.155, 0.50, 0.024, hz, zc, 0.0040, POLY, slots=0)
    Bld.rail(0.17, 0.49, top, 0.021, POLY)
    Bld.tube((0, 0.145, bore - 0.002), (0, -0.30, bore - 0.002), 0.0135, 0.008, 16, BODY)
    Bld.stock_poly(butt, -0.20, 0.064, -0.004, POLY)
    Bld.box((0, -0.24, 0.078), (0.032, 0.10, 0.016), POLY)  # cheek
    Bld.grip((0, -0.002, -0.008), (0.033, 0.046, 0.108), -13, RUBBER)
    Bld.trigger(0.032, 0.042)
    Bld.guard(0.016, 0.054, 0.016, 0.042, BODY)
    Bld.well(-0.017, 0.017, 0.062, 0.126, 0.006, 0.036, 0.0034, BODY)
    Bld.stick_mag((0, 0.094, -0.030), (0.025, 0.058, 0.120), MAG, ribs=4)
    Bld.bipod(0.46, bot - 0.004, METAL)
    Bld.cyl((0.016, -0.01, 0.050), (0.023, -0.01, 0.050), 0.006, 0.006, 12, METAL)


def build_longline(Bld):
    bore = 0.072
    butt, muzzle = -0.370, 0.810
    b0 = 0.130
    b1 = b0 + 0.610
    rec0, rec1 = -0.090, 0.175
    Bld.box((0, 0.04, 0.046), (0.040, 0.250, 0.040), BODY)
    Bld.shell(rec0, rec1, 0.020, 0.058, 0.108, BODY, t=0.0046, port=(-0.01, 0.06, 0.064, 0.092), open_rear=True)
    # bolt shroud
    Bld.cyl((0, rec0 + 0.01, bore), (0, rec0 - 0.012, bore), 0.016, 0.016, 16, BODY)
    # straight bolt handle
    Bld.cyl((0.012, 0.005, bore), (0.058, 0.005, bore), 0.0055, 0.0055, 12, BOLT)
    Bld.sphere((0.066, 0.005, bore), 0.011, BOLT, su=12, sv=8)
    Bld.rail(-0.02, 0.16, 0.108, 0.021, POLY)
    Bld.scope(-0.115, 0.165, 0.108, 0.0175, 0.029, sunshade=0.040, segs=14)
    # heavy barrel
    Bld.tube((0, b0, bore), (0, b1, bore), 0.0145, 0.00435, 18, BODY, ro1=0.0105)
    Bld.brake(b1 - 0.006, muzzle, bore, 0.016, BODY, baffles=3)
    top, bot = 0.100, 0.046
    zc, hz = (top + bot) * 0.5, (top - bot) * 0.5
    Bld.sleeve(0.168, 0.42, 0.026, hz, zc, 0.0042, POLY, slots=0)
    Bld.rail(0.18, 0.40, top, 0.021, POLY, pitch=0.012)
    # chassis stock + cheek riser
    Bld.frustum(
        -0.08, butt + 0.014,
        (-0.020, 0.020), (-0.024, 0.024),
        (0.012, 0.078), (-0.006, 0.055),
        POLY,
    )
    Bld.box((0, -0.20, 0.086), (0.034, 0.14, 0.020), POLY)  # cheek riser
    Bld.box((0, butt + 0.007, 0.028), (0.052, 0.014, 0.070), RUBBER)
    Bld.grip((0, 0.0, -0.008), (0.033, 0.048, 0.110), -12, RUBBER)
    Bld.trigger(0.034, 0.044)
    Bld.guard(0.016, 0.058, 0.016, 0.044, BODY)
    # 5-round box
    Bld.well(-0.018, 0.018, 0.072, 0.162, 0.010, 0.040, 0.0036, BODY)
    Bld.stick_mag((0, 0.118, -0.012), (0.030, 0.082, 0.090), MAG, ribs=3)
    Bld.bipod(0.38, bot, METAL)
    Bld.cyl((0.018, -0.02, 0.050), (0.026, -0.02, 0.050), 0.0065, 0.0065, 12, METAL)
    _ = (butt, muzzle)


def build_breach(Bld):
    bore = 0.078
    butt, muzzle = -0.322, 0.678
    rec0, rec1 = -0.04, 0.175
    Bld.shell(rec0, rec1, 0.022, 0.040, 0.112, BODY, t=0.0048, port=(0.04, 0.12, 0.062, 0.100))
    Bld.box((0.004, 0.09, 0.078), (0.014, 0.05, 0.016), BOLT)  # bolt head visible in the port
    Bld.rail(0.00, 0.14, 0.112, 0.020, POLY, pitch=0.01)
    b0 = 0.160
    Bld.tube((0, b0, bore), (0, muzzle - 0.012, bore), 0.0135, 0.0094, 20, BODY, ro1=0.0122)
    Bld.tube((0, muzzle - 0.018, bore), (0, muzzle, bore), 0.0148, 0.0096, 16, METAL)  # choke
    tube_z = bore - 0.030
    Bld.tube((0, 0.16, tube_z), (0, 0.60, tube_z), 0.0092, 0.0064, 16, BODY)
    Bld.cyl((0, 0.595, tube_z), (0, 0.612, tube_z), 0.011, 0.011, 12, METAL)  # mag cap
    # pump forend around the tube, under the barrel
    Bld.sleeve(0.22, 0.40, 0.020, 0.016, tube_z, 0.0042, POLY, slots=0)
    Bld.bead(muzzle - 0.008, bore + 0.014, r=0.0034)
    Bld.box((0, 0.02, 0.118), (0.004, 0.010, 0.012), METAL)  # rear ghost notch
    Bld.grip((0, -0.004, -0.004), (0.034, 0.046, 0.108), -12, RUBBER)
    Bld.trigger(0.040, 0.048)
    Bld.guard(0.020, 0.070, 0.020, 0.048, BODY)
    Bld.frustum(
        -0.02, butt + 0.012,
        (-0.018, 0.018), (-0.022, 0.022),
        (0.030, 0.086), (0.006, 0.070),
        POLY,
    )
    Bld.box((0, butt + 0.006, 0.040), (0.048, 0.012, 0.072), RUBBER)
    # loading port lips on the underside
    Bld.box((0, 0.10, 0.036), (0.024, 0.06, 0.008), BODY)
    _ = muzzle


def build_sawtooth(Bld):
    bore = 0.076
    butt, muzzle = -0.355, 0.695
    b0 = 0.175
    b1 = b0 + 0.470
    rec0, rec1 = -0.090, 0.200
    Bld.shell(rec0, rec1, 0.024, 0.046, 0.112, BODY, t=0.005, port=(0.04, 0.13, 0.070, 0.102))
    # top cover
    Bld.frustum(rec0 + 0.02, rec1 - 0.01, (-0.022, 0.022), (-0.020, 0.020), (0.108, 0.132), (0.108, 0.124), BODY)
    Bld.box((0.018, rec1 - 0.02, 0.122), (0.010, 0.016, 0.010), METAL)  # latch
    Bld.rail(0.0, 0.16, 0.132, 0.021, POLY, pitch=0.01)
    # charging handle
    Bld.box((0.030, 0.02, 0.086), (0.022, 0.016, 0.014), BOLT)
    Bld.cyl((0.018, 0.02, 0.086), (0.036, 0.02, 0.086), 0.006, 0.006, 12, BOLT)
    # heavy barrel + gas tube
    Bld.tube((0, b0, bore), (0, b1, bore), 0.0125, 0.0032, 20, BODY, ro1=0.0095)
    Bld.tube((0, 0.19, bore + 0.018), (0, 0.42, bore + 0.018), 0.0064, 0.0034, 12, BODY)
    Bld.box((0, 0.40, bore + 0.008), (0.026, 0.036, 0.030), BODY)
    Bld.brake(b1 - 0.006, muzzle, bore, 0.0155, BODY, baffles=3)
    top, bot = 0.112, 0.046
    zc, hz = (top + bot) * 0.5, (top - bot) * 0.5
    Bld.sleeve(0.19, 0.40, 0.028, hz, zc, 0.0044, POLY, slots=0)
    # belt box
    Bld.box((-0.052, 0.07, 0.01), (0.062, 0.150, 0.170), MAG)
    Bld.box((-0.052, 0.07, 0.100), (0.070, 0.06, 0.014), METAL)
    Bld.box((-0.020, 0.07, 0.07), (0.016, 0.08, 0.04), BODY)  # feed neck into the receiver
    # stock
    Bld.tube((0, rec0, bore - 0.006), (0, -0.28, bore - 0.006), 0.015, 0.009, 16, BODY)
    Bld.stock_poly(butt, -0.18, 0.066, -0.006, POLY)
    Bld.grip((0, -0.004, -0.006), (0.036, 0.048, 0.112), -12, RUBBER)
    Bld.trigger(0.036, 0.046)
    Bld.guard(0.018, 0.074, 0.016, 0.046, BODY)
    Bld.bipod(0.36, bot - 0.006, METAL)
    Bld.flip_sight(0.05, 0.136, front=False)
    _ = muzzle


def build_p17(Bld):
    # striker pistol, 0.200 overall. Palm origin. Slide is Bolt.
    bore = 0.048
    slide0, slide1 = -0.020, 0.180
    Bld.shell(slide0, slide1, 0.0136, 0.036, 0.060, BOLT, t=0.0036, port=(0.062, 0.102, 0.046, 0.054), open_front=True)
    # muzzle bushing
    Bld.tube((0, slide1 - 0.016, bore), (0, slide1, bore), 0.0082, 0.0056, 16, BOLT)
    Bld.tube((0, 0.04, bore), (0, slide1 - 0.004, bore), 0.0056, 0.0035, 16, BODY)
    # serrations
    for side in (-1, 1):
        x = side * 0.0138
        for i in range(7):
            y = slide0 + 0.010 + i * 0.0048
            Bld.box((x, y, 0.048), (0.0016, 0.0022, 0.016), BOLT)
        for i in range(4):
            y = slide1 - 0.028 + i * 0.0046
            Bld.box((x, y, 0.048), (0.0016, 0.0022, 0.014), BOLT)
    # sights on the slide
    Bld.box((-0.005, slide0 + 0.014, 0.064), (0.004, 0.010, 0.008), BOLT)
    Bld.box((0.005, slide0 + 0.014, 0.064), (0.004, 0.010, 0.008), BOLT)
    Bld.box((0, slide0 + 0.014, 0.062), (0.006, 0.008, 0.003), BOLT)
    Bld.box((0, slide1 - 0.012, 0.064), (0.0032, 0.008, 0.010), BOLT)
    Bld.box((0, slide1 - 0.0165, 0.066), (0.0024, 0.0016, 0.0026), EMIT)
    # frame
    Bld.box((0, 0.055, 0.032), (0.028, 0.110, 0.012), POLY)  # dust cover
    Bld.rail(0.03, 0.095, 0.026, 0.018, POLY, sign=-1.0, pitch=0.01)
    Bld.grip((0, 0.010, -0.008), (0.032, 0.044, 0.096), -12, POLY, panels=RUBBER)
    Bld.stick_mag((0, 0.008, -0.042), (0.018, 0.026, 0.092), MAG, ribs=4)
    Bld.trigger(0.048, 0.030)
    Bld.guard(0.024, 0.070, 0.014, 0.036, POLY, bow=0.011)
    # slide stop + takedown
    Bld.box((-0.016, 0.030, 0.036), (0.006, 0.022, 0.004), METAL)
    Bld.cyl((-0.012, 0.012, 0.034), (-0.018, 0.012, 0.034), 0.0032, 0.0032, 10, METAL)
    Bld.cyl((0.010, slide0 + 0.020, 0.040), (0.016, slide0 + 0.020, 0.040), 0.0026, 0.0026, 8, METAL)


def build_hornet(Bld):
    # disposable tube. Grip is the hold point. Tube runs the full 1.05 m.
    z = 0.090
    rear, front = -0.380, 0.670
    r = 0.052
    Bld.tube((0, rear + 0.025, z), (0, front - 0.012, z), r, r * 0.78, 24, BODY)
    # rear venturi, mouth flush with the butt of the tube
    Bld.tube((0, rear + 0.07, z), (0, rear, z), r * 0.98, r * 0.70, 20, BODY, ro1=r * 1.16, ri1=r * 0.90)
    Bld.tube((0, rear + 0.008, z), (0, rear + 0.030, z), r * 1.08, r * 0.98, 20, RUBBER)  # shoulder pad
    # frangible nose cap, face flush with the muzzle
    Bld.cyl((0, front - 0.016, z), (0, front, z), r * 0.96, r * 0.55, 20, POLY)
    Bld.box((0, front - 0.001, z), (r * 1.15, 0.0024, 0.0035), POLY)
    Bld.box((0, front - 0.001, z), (0.0035, 0.0024, r * 1.15), POLY)
    # bands
    for y in (-0.05, 0.22, 0.48):
        Bld.tube((0, y, z), (0, y + 0.018, z), r * 1.035, r * 0.99, 24, POLY)
    # sight leaf + front post
    Bld.box((0, -0.02, z + r + 0.004), (0.016, 0.04, 0.010), POLY)
    Bld.box((0, -0.02, z + r + 0.034), (0.0032, 0.028, 0.055), BODY)
    Bld.torus((0, -0.008, z + r + 0.052), 0.007, 0.0018, BODY, seg_m=10, seg_n=5, axis="X")
    Bld.box((0, 0.36, z + r), (0.010, 0.016, 0.016), POLY)
    Bld.box((0, 0.36, z + r + 0.016), (0.003, 0.003, 0.018), BODY)
    # grip and trigger
    Bld.grip((0, 0.0, 0.0), (0.034, 0.046, 0.100), -10, POLY, panels=RUBBER)
    Bld.trigger(0.036, 0.055, BODY)
    Bld.guard(0.016, 0.060, 0.030, 0.060, POLY)
    # front steady handle, seated against the tube
    Bld.box((0, 0.28, z - r + 0.008), (0.026, 0.050, 0.030), POLY)
    _ = (rear, front)


def build_frag(Bld):
    Bld.sphere((0, 0, 0), 0.034, BODY, su=16, sv=10, scale=(1.0, 1.0, 1.28))
    Bld.cyl((0, 0, 0.040), (0, 0, 0.064), 0.011, 0.010, 12, METAL)
    Bld.cyl((0, 0, 0.062), (0, 0, 0.070), 0.0125, 0.0125, 12, METAL)
    # spoon
    Bld.loft([
        [(-0.008, -0.006, 0.066), (0.008, -0.006, 0.066), (0.008, 0.008, 0.066), (-0.008, 0.008, 0.066)],
        [(-0.007, 0.006, 0.048), (0.009, 0.006, 0.048), (0.009, 0.012, 0.040), (-0.007, 0.012, 0.040)],
        [(-0.006, 0.010, 0.010), (0.008, 0.010, 0.010), (0.010, 0.018, -0.006), (-0.006, 0.018, -0.006)],
    ], METAL, cap=True)
    # pin + ring
    Bld.cyl((0, -0.006, 0.058), (0, 0.016, 0.058), 0.0016, 0.0016, 8, METAL)
    Bld.torus((0, 0.020, 0.058), 0.008, 0.0015, METAL, seg_m=12, seg_n=6, axis="X")


def build_smoke(Bld):
    r = 0.033
    Bld.tube((0, 0, -0.066), (0, 0, -0.012), r, r * 0.72, 20, BODY)
    Bld.tube((0, 0, -0.014), (0, 0, 0.018), r * 1.01, r * 0.70, 20, POLY)  # painted band
    Bld.tube((0, 0, 0.016), (0, 0, 0.066), r, r * 0.72, 20, BODY)
    Bld.cyl((0, 0, 0.064), (0, 0, 0.072), r * 0.55, r * 0.50, 12, METAL)
    Bld.cyl((0, 0, -0.064), (0, 0, -0.070), r * 1.04, r * 1.04, 16, BODY)
    Bld.loft([
        [(-0.007, -0.004, 0.070), (0.007, -0.004, 0.070), (0.007, 0.008, 0.070), (-0.007, 0.008, 0.070)],
        [(-0.006, 0.006, 0.050), (0.008, 0.006, 0.050), (0.008, 0.012, 0.042), (-0.006, 0.012, 0.042)],
        [(-0.005, 0.010, 0.028), (0.007, 0.010, 0.028), (0.009, 0.016, 0.016), (-0.005, 0.016, 0.016)],
    ], METAL, cap=True)
    Bld.cyl((0, -0.004, 0.066), (0, 0.014, 0.066), 0.0015, 0.0015, 8, METAL)
    Bld.torus((0, 0.018, 0.066), 0.0075, 0.0014, METAL, seg_m=12, seg_n=6, axis="X")


def build_knife(Bld):
    def ring(y, ze, zs, xs, xf, xe):
        zm = (ze + zs) * 0.5
        return [
            (-xs, y, zs),
            (-xf, y, zm),
            (-xe, y, ze),
            (xe, y, ze),
            (xf, y, zm),
            (xs, y, zs),
        ]
    Bld.loft([
        ring(0.064, 0.002, 0.030, 0.0025, 0.0022, 0.0008),
        ring(0.100, 0.001, 0.028, 0.0023, 0.0010, 0.00045),
        ring(0.160, 0.002, 0.024, 0.0018, 0.00085, 0.00035),
        ring(0.198, 0.006, 0.016, 0.0011, 0.0007, 0.00028),
        ring(0.222, 0.010, 0.012, 0.00035, 0.00030, 0.00022),
    ], METAL, cap=True)
    # ricasso
    Bld.box((0, 0.056, 0.016), (0.0052, 0.016, 0.030), METAL)
    # guard and pommel
    Bld.box((0, 0.046, 0.015), (0.040, 0.008, 0.036), METAL)
    Bld.frustum(-0.050, 0.0, (-0.013, 0.013), (-0.016, 0.016), (0.004, 0.026), (0.003, 0.030), RUBBER)
    Bld.frustum(0.0, 0.042, (-0.016, 0.016), (-0.013, 0.013), (0.003, 0.030), (0.004, 0.026), RUBBER)
    Bld.box((0, -0.062, 0.016), (0.024, 0.016, 0.032), METAL)
    Bld.torus((0, -0.072, 0.016), 0.006, 0.0018, METAL, seg_m=10, seg_n=5, axis="X")
    for y in (-0.028, 0.012):
        Bld.cyl((-0.018, y, 0.017), (0.018, y, 0.017), 0.0024, 0.0024, 8, METAL)


def build_optic_red(Bld):
    # bottom of the clamp is z=0. Housing ~0.08 m long.
    Bld.box((-0.008, 0, 0.0032), (0.008, 0.046, 0.0064), BODY)
    Bld.box((0.008, 0, 0.0032), (0.008, 0.046, 0.0064), BODY)
    Bld.box((0, 0, 0.0084), (0.030, 0.050, 0.006), BODY)
    Bld.cyl((-0.012, 0.012, 0.004), (-0.020, 0.012, 0.004), 0.0034, 0.0034, 10, METAL)
    z = 0.030
    Bld.tube((0, -0.040, z), (0, 0.040, z), 0.0165, 0.0125, 20, BODY)
    Bld.box((0, 0.002, 0.020), (0.020, 0.030, 0.012), BODY)  # saddle
    # battery cap and buttons
    Bld.cyl((0.014, 0.0, z), (0.022, 0.0, z), 0.006, 0.006, 12, BODY)
    Bld.cyl((0.016, -0.016, z - 0.004), (0.020, -0.016, z - 0.004), 0.003, 0.003, 8, RUBBER)
    Bld.cyl((0.016, 0.016, z - 0.004), (0.020, 0.016, z - 0.004), 0.003, 0.003, 8, RUBBER)
    Bld.cyl((0, 0.034, z), (0, 0.037, z), 0.011, 0.011, 16, GLASS)
    Bld.cyl((0, -0.037, z), (0, -0.034, z), 0.011, 0.011, 16, GLASS)
    Bld.sphere((0, 0.010, z), 0.0026, EMIT, su=8, sv=6)


def build_optic_mid(Bld):
    Bld.scope(-0.090, 0.090, 0.0, 0.0150, 0.0205, sunshade=0.0)


def build_optic_long(Bld):
    Bld.scope(-0.140, 0.140, 0.0, 0.0175, 0.0285, sunshade=0.040)


def build_suppressor(Bld):
    # rear face at y=0, bore on the origin, 0.18 m long
    Bld.tube((0, 0.0, 0), (0, 0.180, 0), 0.0182, 0.0046, 24, BODY)
    Bld.tube((0, 0.0, 0), (0, 0.020, 0), 0.0156, 0.0046, 20, METAL)
    Bld.cyl((0, 0.022, 0), (0, 0.034, 0), 0.0216, 0.0216, 6, BODY)  # wrench flats
    for y in (0.048, 0.078, 0.108, 0.138, 0.164):
        Bld.tube((0, y, 0), (0, y + 0.008, 0), 0.0202, 0.0176, 24, BODY)
    Bld.tube((0, 0.172, 0), (0, 0.180, 0), 0.0174, 0.0052, 20, BODY)


JOBS = [
    (build_mk4, "SM_MK4", 0.00075, 1, "mk4.png", False, 0.84),
    (build_kr47, "SM_KR47", 0.00085, 1, None, False, 0.94),
    (build_vx9, "SM_VX9", 0.00065, 1, None, False, 0.62),
    (build_sable, "SM_Sable", 0.00080, 1, None, False, 1.05),
    (build_longline, "SM_Longline", 0.00090, 1, "longline.png", False, 1.18),
    (build_breach, "SM_Breach", 0.00085, 1, None, False, 1.00),
    (build_sawtooth, "SM_Sawtooth", 0.00095, 1, None, False, 1.05),
    (build_p17, "SM_P17", 0.00045, 1, None, False, 0.20),
    (build_hornet, "SM_Hornet", 0.0012, 1, None, False, 1.05),
    (build_frag, "SM_Frag", 0.00050, 1, None, True, 0.11),
    (build_smoke, "SM_Smoke", 0.00055, 1, None, True, 0.15),
    (build_knife, "SM_Knife", 0.00040, 1, None, False, 0.30),
    (build_optic_red, "SM_Optic_Red", 0.00040, 1, None, False, 0.08),
    (build_optic_mid, "SM_Optic_Mid", 0.00045, 1, None, False, 0.18),
    (build_optic_long, "SM_Optic_Long", 0.00050, 1, None, False, 0.32),
    (build_suppressor, "SM_Suppressor", 0.00050, 1, None, False, 0.18),
]


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    PREV.mkdir(parents=True, exist_ok=True)
    only = set(filter(None, os.environ.get("ONLY", "").split(",")))
    results = []
    failures = []
    for fn, name, width, segs, preview, center, target in JOBS:
        if only and name not in only:
            continue
        log(f"=== {name} bevel={width*1000:.2f}mm segments={segs}")
        try:
            bpy.ops.wm.read_factory_settings(use_empty=True)
            builder = B()
            fn(builder)
            results.append(export_weapon(builder, name, width, segs, preview, center, target))
        except Exception:
            failures.append(name)
            log(traceback.format_exc())
    log("\n==== SUMMARY ====")
    for r in results:
        log(
            f"{r['name']}.acmesh  verts={r['verts']}  tris={r['tris']}  "
            f"bytes={r['bytes']}  length={r['length']:.3f}m  sections={','.join(r['sections'])}"
        )
    if failures:
        log("FAILED", failures)
        sys.exit(1)
    missing = []
    for fn, name, *_rest in JOBS:
        if only and name not in only:
            continue
        path = OUT / f"{name}.acmesh"
        if not path.exists() or path.stat().st_size < 1024:
            missing.append(name)
    if missing:
        log("MISSING", missing)
        sys.exit(1)
    log(f"ok {len(results)} files")


if __name__ == "__main__":
    main()

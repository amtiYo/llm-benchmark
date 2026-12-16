"""Build Ashen Coast static meshes in meters (Z up, vehicles face +Y) and export ACMESH.

Run:
  blender --background --python tools/build_meshes.py
"""

from __future__ import annotations

import math
import struct
import sys
import traceback
from pathlib import Path

import bpy
import bmesh
from mathutils import Matrix, Vector

ROOT = Path("/Users/amti/bench-runs/xai-grok-4-7-extra-high-B-P2-20261216-183015/game")
sys.path.append(str(ROOT / "tools"))
import acmesh  # noqa: E402

OUT = ROOT / "AshenCoast" / "Content" / "Raw" / "Meshes"
PRE = ROOT / "tools" / "previews"
QA = Path("/tmp/ac_qa")

MATS = [
    "Body",
    "Glass",
    "Rubber",
    "Metal",
    "Emissive",
    "Wood",
    "Foliage",
    "Bark",
    "Cloth",
    "Concrete",
    "Rock",
]
M = {name: i for i, name in enumerate(MATS)}

BUDGET = {
    "SM_Truck": 7000,
    "SM_Wheel": 1200,
    "SM_Boat": 5000,
    "SM_Heli": 6000,
    "SM_Rotor": 800,
    "SM_TailRotor": 800,
    "SM_Plane": 9000,
    "SM_Prop": 2500,
    "SM_Pine": 2000,
    "SM_Broadleaf": 2000,
    "SM_Palm": 1500,
    "SM_Bush": 400,
    "SM_Rock_A": 800,
    "SM_Rock_B": 800,
    "SM_Grass": 200,
    "SM_Crate": 4000,
    "SM_Barrel": 4000,
    "SM_Sandbag": 8000,
    "SM_Chute": 1500,
}


def V(x, y, z):
    return Vector((float(x), float(y), float(z)))


def get_mat(name):
    mat = bpy.data.materials.get(name)
    if mat is not None:
        return mat
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    spec = {
        "Body": dict(color=(0.16, 0.175, 0.125, 1), rough=0.55, metal=0.02),
        "Glass": dict(color=(0.62, 0.78, 0.84, 1), rough=0.06, metal=0.0, alpha=0.42, trans=0.25),
        "Rubber": dict(color=(0.012, 0.012, 0.013, 1), rough=0.72, metal=0.0),
        "Metal": dict(color=(0.42, 0.43, 0.45, 1), rough=0.34, metal=0.9),
        "Emissive": dict(color=(1.0, 0.86, 0.55, 1), rough=0.2, metal=0.0, emit=8.0),
        "Wood": dict(color=(0.28, 0.16, 0.07, 1), rough=0.68, metal=0.0),
        "Foliage": dict(color=(0.07, 0.16, 0.045, 1), rough=0.82, metal=0.0),
        "Bark": dict(color=(0.14, 0.09, 0.05, 1), rough=0.9, metal=0.0),
        "Cloth": dict(color=(0.34, 0.32, 0.24, 1), rough=0.86, metal=0.0),
        "Concrete": dict(color=(0.45, 0.44, 0.42, 1), rough=0.9, metal=0.0),
        "Rock": dict(color=(0.28, 0.27, 0.26, 1), rough=0.94, metal=0.0),
    }[name]
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = spec["color"]
    bsdf.inputs["Roughness"].default_value = spec["rough"]
    bsdf.inputs["Metallic"].default_value = spec["metal"]
    mat.diffuse_color = spec["color"]
    if spec.get("emit"):
        bsdf.inputs["Emission Color"].default_value = spec["color"]
        bsdf.inputs["Emission Strength"].default_value = spec["emit"]
    if "alpha" in spec:
        bsdf.inputs["Alpha"].default_value = spec["alpha"]
        bsdf.inputs["Transmission Weight"].default_value = spec.get("trans", 0.0)
        if "Thin Wall" in bsdf.inputs:
            bsdf.inputs["Thin Wall"].default_value = True
        if hasattr(mat, "blend_method"):
            try:
                mat.blend_method = "BLEND"
            except Exception:
                pass
        if hasattr(mat, "surface_render_method"):
            try:
                mat.surface_render_method = "BLENDED"
            except Exception:
                pass
        if hasattr(mat, "use_transparency_overlap"):
            mat.use_transparency_overlap = True
    return mat


def map_z_to(direction, location):
    d = direction.normalized()
    z = Vector((0.0, 0.0, 1.0))
    axis = z.cross(d)
    if axis.length < 1e-8:
        rot = Matrix.Identity(4) if d.z > 0 else Matrix.Rotation(math.pi, 4, "X")
    else:
        ang = math.acos(max(-1.0, min(1.0, z.dot(d))))
        rot = Matrix.Rotation(ang, 4, axis.normalized())
    return Matrix.Translation(location) @ rot


class Builder:
    def __init__(self):
        self.bm = bmesh.new()

    def mi(self, name):
        return M[name]

    def _tag(self, faces, mat):
        idx = self.mi(mat) if isinstance(mat, str) else mat
        for f in faces:
            f.material_index = idx
        return faces

    def new_faces_since(self, pre):
        return [f for f in self.bm.faces if f not in pre]

    def box(self, x0, y0, z0, x1, y1, z1, mat):
        x0, x1 = sorted((x0, x1))
        y0, y1 = sorted((y0, y1))
        z0, z1 = sorted((z0, z1))
        if min(x1 - x0, y1 - y0, z1 - z0) < 1e-5:
            return []
        pre = set(self.bm.faces)
        res = bmesh.ops.create_cube(self.bm, size=1.0)
        dx, dy, dz = x1 - x0, y1 - y0, z1 - z0
        cx, cy, cz = (x0 + x1) * 0.5, (y0 + y1) * 0.5, (z0 + z1) * 0.5
        S = Matrix.Diagonal((dx, dy, dz, 1.0))
        T = Matrix.Translation((cx, cy, cz))
        bmesh.ops.transform(self.bm, verts=res["verts"], matrix=T @ S)
        faces = self.new_faces_since(pre)
        return self._tag(faces, mat)

    def frustum(self, back, front, mat):
        """Two loops of 4 points. back[i] connects to front[i]."""
        verts = [self.bm.verts.new(p) for p in list(back) + list(front)]
        faces = []

        def face(ids):
            f = self.bm.faces.new([verts[i] for i in ids])
            faces.append(f)
            return f

        face((0, 1, 2, 3))
        face((4, 7, 6, 5))
        for i in range(4):
            j = (i + 1) % 4
            face((i, j, 4 + j, 4 + i))
        self._tag(faces, mat)
        self.orient_outward(faces)
        return faces

    def orient_outward(self, faces, center=None):
        if not faces:
            return
        if center is None:
            acc = Vector()
            seen = set()
            for f in faces:
                for v in f.verts:
                    if v not in seen:
                        seen.add(v)
                        acc += v.co
            center = acc / max(1, len(seen))
        flips = []
        for f in faces:
            vs = [v.co for v in f.verts]
            nrm = (vs[1] - vs[0]).cross(vs[2] - vs[0])
            c = sum(vs, Vector()) / len(vs)
            if nrm.dot(c - center) < 0.0:
                flips.append(f)
        if flips:
            bmesh.ops.reverse_faces(self.bm, faces=flips)

    def cylinder(self, a, b, radius, segs, mat, caps=True):
        return self.cone(a, b, radius, radius, segs, mat, caps=caps)

    def cone(self, a, b, r0, r1, segs, mat, caps=True):
        a = Vector(a)
        b = Vector(b)
        d = b - a
        length = d.length
        if length < 1e-6:
            return []
        pre = set(self.bm.faces)
        res = bmesh.ops.create_cone(
            self.bm,
            cap_ends=caps,
            cap_tris=False,
            segments=int(segs),
            radius1=float(r0),
            radius2=float(r1),
            depth=float(length),
        )
        M = map_z_to(d, (a + b) * 0.5)
        bmesh.ops.transform(self.bm, verts=res["verts"], matrix=M)
        return self._tag(self.new_faces_since(pre), mat)

    def spin(self, profile, segs, mat, axis="X"):
        """Open strip. profile is (axial, radius) pairs. Spun around axis."""
        rings = []
        for i in range(segs):
            ang = 2.0 * math.pi * i / segs
            c, s = math.cos(ang), math.sin(ang)
            ring = []
            for along, rad in profile:
                if axis == "X":
                    co = (along, rad * c, rad * s)
                elif axis == "Y":
                    co = (rad * c, along, rad * s)
                else:
                    co = (rad * c, rad * s, along)
                ring.append(self.bm.verts.new(co))
            rings.append(ring)
        faces = []
        n = len(profile)
        for i in range(segs):
            j = (i + 1) % segs
            for k in range(n - 1):
                f = self.bm.faces.new(
                    (rings[i][k], rings[j][k], rings[j][k + 1], rings[i][k + 1])
                )
                faces.append(f)
        self._tag(faces, mat)
        return faces

    def orient_radial(self, faces, axis="X"):
        flips = []
        for f in faces:
            vs = [v.co for v in f.verts]
            nrm = (vs[1] - vs[0]).cross(vs[2] - vs[0])
            c = sum(vs, Vector()) / len(vs)
            if axis == "X":
                radial = Vector((0.0, c.y, c.z))
            elif axis == "Y":
                radial = Vector((c.x, 0.0, c.z))
            else:
                radial = Vector((c.x, c.y, 0.0))
            if nrm.dot(radial) < 0.0:
                flips.append(f)
        if flips:
            bmesh.ops.reverse_faces(self.bm, faces=flips)

    def fan_cap(self, ring_verts, mat, center=None, flip=False):
        if center is None:
            center = sum((v.co for v in ring_verts), Vector()) / len(ring_verts)
        c = self.bm.verts.new(center)
        faces = []
        n = len(ring_verts)
        for i in range(n):
            a, b = ring_verts[i], ring_verts[(i + 1) % n]
            ids = (c, b, a) if flip else (c, a, b)
            faces.append(self.bm.faces.new(ids))
        self._tag(faces, mat)
        return faces

    def glass(self, pts, mat="Glass", gap=0.006):
        nrm = (pts[1] - pts[0]).cross(pts[2] - pts[0])
        if nrm.length < 1e-8:
            nrm = Vector((0.0, 0.0, 1.0))
        nrm.normalize()
        vs = [self.bm.verts.new(p) for p in pts]
        f1 = self.bm.faces.new(vs)
        vs2 = [self.bm.verts.new(p - nrm * gap) for p in pts]
        f2 = self.bm.faces.new(list(reversed(vs2)))
        self._tag([f1, f2], mat)
        return [f1, f2]

    def loft(self, rings, mat, cap0=False, cap1=False):
        vts = [[self.bm.verts.new(p) for p in ring] for ring in rings]
        faces = []
        n = len(rings[0])
        for i in range(len(rings) - 1):
            for k in range(n):
                k2 = (k + 1) % n
                f = self.bm.faces.new((vts[i][k], vts[i][k2], vts[i + 1][k2], vts[i + 1][k]))
                faces.append(f)
        if cap0:
            faces.append(self.bm.faces.new(list(reversed(vts[0]))))
        if cap1:
            faces.append(self.bm.faces.new(vts[-1]))
        self._tag(faces, mat)
        self.orient_outward(faces)
        return faces

    def force_away(self, faces, outward_fn):
        """Flip faces whose Newell normal disagrees with outward_fn(center)."""
        flips = []
        for f in faces:
            if not getattr(f, "is_valid", True):
                continue
            vs = [vt.co for vt in f.verts]
            nrm = Vector()
            for i in range(len(vs)):
                a = vs[i]
                c = vs[(i + 1) % len(vs)]
                nrm.x += (a.y - c.y) * (a.z + c.z)
                nrm.y += (a.z - c.z) * (a.x + c.x)
                nrm.z += (a.x - c.x) * (a.y + c.y)
            cen = sum(vs, Vector()) / len(vs)
            if nrm.dot(outward_fn(cen)) < 0.0:
                flips.append(f)
        if flips:
            bmesh.ops.reverse_faces(self.bm, faces=flips)

    def mirror_x(self, faces):
        faces = [f for f in faces if getattr(f, "is_valid", True)]
        if not faces:
            return []
        verts = list({v for f in faces for v in f.verts})
        ret = bmesh.ops.duplicate(self.bm, geom=verts + faces)
        new_faces, new_verts = [], []
        for g in ret["geom"]:
            if isinstance(g, bmesh.types.BMFace):
                new_faces.append(g)
            elif isinstance(g, bmesh.types.BMVert):
                new_verts.append(g)
        for v in new_verts:
            v.co.x = -v.co.x
        if new_faces:
            bmesh.ops.reverse_faces(self.bm, faces=new_faces)
        return new_faces

    def pipe_along(self, points, radius, segs, mat, caps=True):
        pts = [Vector(p) for p in points]
        tangents = []
        for i, p in enumerate(pts):
            if i == 0:
                t = pts[1] - pts[0]
            elif i == len(pts) - 1:
                t = pts[-1] - pts[-2]
            else:
                t = pts[i + 1] - pts[i - 1]
            tangents.append(t.normalized() if t.length > 1e-8 else Vector((0, 1, 0)))
        up = Vector((0.0, 0.0, 1.0))
        n = up - tangents[0] * up.dot(tangents[0])
        if n.length < 1e-6:
            n = Vector((1.0, 0.0, 0.0))
        n.normalize()
        frames = []
        prev_t = tangents[0]
        for t in tangents:
            axis = prev_t.cross(t)
            if axis.length > 1e-6:
                ang = prev_t.angle(t)
                n = Matrix.Rotation(ang, 3, axis.normalized()) @ n
            n = (n - t * n.dot(t))
            if n.length < 1e-6:
                n = up - t * up.dot(t)
            n.normalize()
            b = t.cross(n).normalized()
            n = b.cross(t).normalized()
            frames.append((t, b, n))
            prev_t = t
        rings = []
        for p, (t, b, nrm) in zip(pts, frames):
            ring = []
            for k in range(segs):
                a = 2.0 * math.pi * k / segs
                ring.append(p + b * (math.cos(a) * radius) + nrm * (math.sin(a) * radius))
            rings.append(ring)
        faces = self.loft(rings, mat, cap0=caps, cap1=caps)
        return faces

    def bevel_major(self, offset=0.01, min_len=0.16, min_ang=52.0):
        self.bm.normal_update()
        thr = math.radians(min_ang)
        skip = {M["Glass"], M["Emissive"]}
        edges = []
        for e in self.bm.edges:
            if len(e.link_faces) != 2:
                continue
            if e.calc_length() < min_len:
                continue
            ang = e.calc_face_angle(0.0)
            if ang < thr:
                continue
            mats = {f.material_index for f in e.link_faces}
            if mats & skip:
                continue
            edges.append(e)
        if not edges:
            return 0
        bmesh.ops.bevel(
            self.bm,
            geom=edges,
            offset=offset,
            segments=1,
            affect="EDGES",
            clamp_overlap=True,
            material=-1,
        )
        return len(edges)

    def autosmooth(self, angle_deg=52.0):
        thr = math.radians(angle_deg)
        self.bm.normal_update()
        for f in self.bm.faces:
            f.smooth = True
        for e in self.bm.edges:
            if len(e.link_faces) != 2:
                e.smooth = False
                continue
            e.smooth = e.calc_face_angle(0.0) < thr

    def finish(self, name, bevel=0.0, angle=52.0, min_len=0.16):
        try:
            loose = [v for v in self.bm.verts if not v.link_faces]
            if loose:
                bmesh.ops.delete(self.bm, geom=loose, context="VERTS")
        except Exception:
            pass
        try:
            bmesh.ops.dissolve_degenerate(self.bm, dist=1e-6, edges=list(self.bm.edges))
        except Exception:
            pass
        if bevel > 0:
            self.bevel_major(bevel, min_len=min_len, min_ang=angle)
        self.autosmooth(angle)
        me = bpy.data.meshes.new(name)
        self.bm.normal_update()
        used = sorted({f.material_index for f in self.bm.faces})
        remap = {old: i for i, old in enumerate(used)}
        for f in self.bm.faces:
            f.material_index = remap[f.material_index]
        self.bm.to_mesh(me)
        self.bm.free()
        me.validate(clean_customdata=False)
        obj = bpy.data.objects.new(name, me)
        bpy.context.collection.objects.link(obj)
        for old in used:
            me.materials.append(get_mat(MATS[old]))
        return obj


def tri_estimate(obj):
    n = 0
    for p in obj.data.polygons:
        n += max(1, len(p.vertices) - 2)
    return n


def bounds(obj):
    xs, ys, zs = [], [], []
    for v in obj.data.vertices:
        xs.append(v.co.x)
        ys.append(v.co.y)
        zs.append(v.co.z)
    return min(xs), max(xs), min(ys), max(ys), min(zs), max(zs)


def prepare(obj):
    view = bpy.context.view_layer
    for o in list(view.objects):
        try:
            o.select_set(False)
        except Exception:
            pass
    view.objects.active = obj
    obj.select_set(True)
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    obj.select_set(False)


def export_named(name, obj):
    prepare(obj)
    path = OUT / f"{name}.acmesh"
    nv, ni = acmesh.export_objects(str(path), obj, cube_size=1.0)
    bb = bounds(obj)
    size = path.stat().st_size
    sections = read_sections(path)
    flag = "OK" if nv <= BUDGET.get(name, 10**9) and size > 1024 else "OVER"
    print(
        f"{flag} {name}: file_verts={nv} tris={ni // 3} bytes={size} "
        f"bbox=({bb[0]:.2f},{bb[1]:.2f}) y=({bb[2]:.2f},{bb[3]:.2f}) z=({bb[4]:.2f},{bb[5]:.2f}) "
        f"sections={sections}"
    )
    return nv


def read_sections(path):
    data = Path(path).read_bytes()
    ver, vc, ic, sc, bc = struct.unpack_from("<IIIII", data, 8)
    off = 28 + vc * 44 + ic * 4
    names = []
    for _ in range(sc):
        name = data[off : off + 32].split(b"\x00", 1)[0].decode()
        _first, count = struct.unpack_from("<II", data, off + 32)
        names.append(f"{name}:{count // 3}")
        off += 40
    return names


# ---------------------------------------------------------------------------
# Wheel
# ---------------------------------------------------------------------------

def build_wheel():
    b = Builder()
    tire = [
        (-0.140, 0.310),
        (-0.145, 0.365),
        (-0.110, 0.412),
        (-0.045, 0.420),
        (0.045, 0.420),
        (0.110, 0.412),
        (0.145, 0.365),
        (0.140, 0.310),
    ]
    segs = 14
    faces = b.spin(tire, segs, "Rubber", axis="X")
    # Tread blocks: pull groove verts in.
    for f in faces:
        for v in f.verts:
            r = math.hypot(v.co.y, v.co.z)
            if r < 0.40:
                continue
            ang = math.atan2(v.co.z, v.co.y)
            if math.cos(ang * 14.0) < -0.15:
                s = 0.978
                v.co.y *= s
                v.co.z *= s
    b.orient_radial(faces, "X")
    rim = [
        (-0.100, 0.300),
        (-0.040, 0.140),
        (0.020, 0.080),
        (0.070, 0.200),
        (0.110, 0.325),
    ]
    rf = b.spin(rim, 10, "Metal", axis="X")
    b.orient_radial(rf, "X")
    b.cylinder(V(0.06, 0, 0), V(0.125, 0, 0), 0.07, 8, "Metal")
    obj = b.finish("SM_Wheel", bevel=0.0, angle=38.0)
    # Exact diameter 0.84 and width 0.28, axle along X.
    me = obj.data
    rad = max(math.hypot(v.co.y, v.co.z) for v in me.vertices) or 1.0
    xs = [v.co.x for v in me.vertices]
    width = (max(xs) - min(xs)) or 1.0
    sx = 0.28 / width
    srad = 0.42 / rad
    mid = (max(xs) + min(xs)) * 0.5
    for v in me.vertices:
        v.co.x = (v.co.x - mid) * sx
        v.co.y *= srad
        v.co.z *= srad
    me.update()
    return obj


# ---------------------------------------------------------------------------
# Truck
# ---------------------------------------------------------------------------

def build_truck():
    b = Builder()
    # Crew-cab tactical pickup. Origin on the ground at mid-length / mid-width.
    # Envelope: X ±0.975, Y ±2.65, Z 0..1.90. Wheel arches stay empty.
    AF, AR = 1.78, -1.50
    AZ, AX = 0.42, 0.78

    def right_only(faces):
        b.mirror_x(faces)
        return faces

    # Frame and belly.
    b.box(-0.46, -2.15, 0.28, -0.30, 2.15, 0.40, "Metal")
    b.box(0.30, -2.15, 0.28, 0.46, 2.15, 0.40, "Metal")
    for y in (-1.7, -0.4, 0.7, 1.7):
        b.box(-0.46, y, 0.30, 0.46, y + 0.06, 0.40, "Metal")
    b.box(-0.55, 0.4, 0.30, 0.55, 2.05, 0.36, "Metal")  # skid plate

    # Lower cabin shell (jamb behind the doors). Stops before the front wheel.
    b.box(-0.88, -0.42, 0.46, 0.88, 1.16, 1.16, "Body")
    # Rocker between the wheels, slightly wider.
    b.box(-0.93, -0.90, 0.38, 0.93, 1.12, 0.52, "Body")
    # Rear quarter ahead of the rear arch / behind the cab.
    right_only(b.box(0.55, -0.98, 0.46, 0.93, -0.40, 0.86, "Body"))
    # Nose valence ahead of the front arch.
    b.box(-0.90, 2.28, 0.40, 0.90, 2.50, 0.78, "Body")

    # Hood, split for a center gap.
    hood_r = b.frustum(
        [V(0.018, 1.22, 1.00), V(0.86, 1.22, 1.00), V(0.86, 1.22, 1.14), V(0.018, 1.22, 1.14)],
        [V(0.018, 2.34, 0.86), V(0.74, 2.34, 0.86), V(0.74, 2.34, 0.98), V(0.018, 2.34, 0.98)],
        "Body",
    )
    right_only(hood_r)
    # Cowl at the base of the windshield.
    b.box(-0.84, 1.16, 1.05, 0.84, 1.46, 1.20, "Body")

    # Roof.
    b.box(-0.76, -0.34, 1.70, 0.76, 1.00, 1.785, "Body")
    # Roof crown rib.
    b.box(-0.08, -0.20, 1.78, 0.08, 0.85, 1.80, "Body")

    # Pillars.
    b.box(-0.90, -0.44, 1.10, -0.78, -0.34, 1.76, "Body")
    b.box(0.78, -0.44, 1.10, 0.90, -0.34, 1.76, "Body")
    b.box(-0.90, 0.38, 1.12, -0.78, 0.48, 1.74, "Body")
    b.box(0.78, 0.38, 1.12, 0.90, 0.48, 1.74, "Body")
    # A-pillars, raked with the windshield.
    for sign in (1, -1):
        x = 0.78 * sign
        b.frustum(
            [
                V(x, 1.30, 1.16),
                V(x + 0.10 * sign, 1.30, 1.16),
                V(x + 0.10 * sign, 1.38, 1.24),
                V(x, 1.38, 1.24),
            ],
            [
                V(x * 0.90, 0.94, 1.68),
                V(x * 0.90 + 0.08 * sign, 0.94, 1.68),
                V(x * 0.90 + 0.08 * sign, 1.02, 1.76),
                V(x * 0.90, 1.02, 1.76),
            ],
            "Body",
        )

    # Windshield and rear glass.
    b.glass(
        [
            V(-0.74, 1.40, 1.20),
            V(0.74, 1.40, 1.20),
            V(0.64, 0.98, 1.70),
            V(-0.64, 0.98, 1.70),
        ]
    )
    b.glass(
        [
            V(-0.62, -0.445, 1.24),
            V(-0.62, -0.445, 1.64),
            V(0.62, -0.445, 1.64),
            V(0.62, -0.445, 1.24),
        ]
    )
    # Side glass, right, then mirrored. Two panes so the B-pillar reads.
    g1 = b.glass(
        [
            V(0.875, -0.30, 1.24),
            V(0.875, 0.34, 1.24),
            V(0.855, 0.34, 1.64),
            V(0.855, -0.30, 1.64),
        ]
    )
    g2 = b.glass(
        [
            V(0.875, 0.52, 1.24),
            V(0.860, 1.16, 1.22),
            V(0.840, 1.12, 1.62),
            V(0.855, 0.52, 1.64),
        ]
    )
    b.mirror_x(g1 + g2)

    # Doors: thin proud panels with a smaller raised inner panel (gap/trim).
    def door(y0, y1):
        skin = b.box(0.885, y0, 0.52, 0.918, y1, 1.145, "Body")
        panel = b.box(0.916, y0 + 0.05, 0.60, 0.934, y1 - 0.05, 1.08, "Body")
        handle = b.box(0.930, (y0 + y1) * 0.5 - 0.02, 0.96, 0.955, (y0 + y1) * 0.5 + 0.10, 1.01, "Metal")
        return skin + panel + handle

    right_only(door(-0.32, 0.34))
    right_only(door(0.52, 1.10))

    # Wheel arches (open). Right side, mirrored. Angles: 0 at +Y, pi/2 at +Z.
    def arch(y):
        return arch_band(b, y, AZ, 0.60, 0.975, 0.50, 0.64, 0.18, math.pi - 0.18, 7, "Body")

    right_only(arch(AF))
    right_only(arch(AR))
    # Inner wheel-well wall so the opening isn't a hole through the cabin.
    right_only(b.box(0.52, AF - 0.36, 0.36, 0.60, AF + 0.36, 0.95, "Body"))
    right_only(b.box(0.52, AR - 0.36, 0.55, 0.60, AR + 0.36, 1.00, "Body"))

    # Bed.
    b.box(-0.84, -2.42, 0.80, 0.84, -0.46, 0.86, "Body")  # floor
    # Wheel humps inside the bed.
    right_only(b.box(0.40, AR - 0.42, 0.86, 0.84, AR + 0.42, 1.02, "Body"))
    right_only(b.box(0.86, -2.50, 0.86, 0.94, -0.42, 1.18, "Body"))  # side
    # Upper rail continues over the arch; lower side is interrupted by the arch.
    right_only(b.box(0.84, -2.50, 1.02, 0.95, -0.42, 1.18, "Body"))
    right_only(b.box(0.84, -2.50, 0.70, 0.94, -2.08, 1.04, "Body"))
    right_only(b.box(0.84, -1.00, 0.70, 0.94, -0.42, 1.04, "Body"))
    b.box(-0.86, -0.50, 0.80, 0.86, -0.42, 1.16, "Body")  # bed front
    # Tailgate with inset panel.
    b.box(-0.84, -2.52, 0.84, 0.84, -2.46, 1.16, "Body")
    b.box(-0.70, -2.555, 0.92, 0.70, -2.52, 1.08, "Body")
    b.box(-0.08, -2.57, 0.98, 0.08, -2.54, 1.04, "Metal")

    # Bumpers.
    b.box(-0.94, 2.40, 0.34, 0.94, 2.62, 0.60, "Metal")
    b.box(-0.90, -2.65, 0.30, 0.90, -2.50, 0.50, "Metal")
    # Recovery eyes.
    b.box(-0.62, 2.58, 0.40, -0.48, 2.65, 0.50, "Metal")
    b.box(0.48, 2.58, 0.40, 0.62, 2.65, 0.50, "Metal")
    b.cylinder(V(0, -2.62, 0.40), V(0, -2.40, 0.40), 0.035, 6, "Metal")

    # Bull bar.
    b.cylinder(V(-0.40, 2.60, 0.42), V(-0.40, 2.60, 0.96), 0.026, 6, "Metal")
    b.cylinder(V(0.40, 2.60, 0.42), V(0.40, 2.60, 0.96), 0.026, 6, "Metal")
    b.cylinder(V(-0.40, 2.60, 0.90), V(0.40, 2.60, 0.90), 0.024, 6, "Metal")
    b.cylinder(V(-0.40, 2.60, 0.62), V(0.40, 2.60, 0.62), 0.022, 6, "Metal")

    # Grille and lamps.
    b.box(-0.46, 2.30, 0.66, 0.46, 2.40, 0.98, "Rubber")
    for i in range(6):
        z = 0.70 + i * 0.045
        b.box(-0.42, 2.38, z, 0.42, 2.44, z + 0.022, "Metal")
    def lamp(x, z, y0=2.40):
        bucket = b.box(x - 0.11, y0, z - 0.07, x + 0.11, y0 + 0.08, z + 0.07, "Metal")
        lens = b.box(x - 0.08, y0 + 0.06, z - 0.045, x + 0.08, y0 + 0.10, z + 0.045, "Emissive")
        return bucket + lens

    lamp(-0.68, 0.84)
    lamp(0.68, 0.84)
    lamp(-0.78, 0.48, 2.48)
    lamp(0.78, 0.48, 2.48)
    # Tail lamps.
    b.box(-0.92, -2.64, 0.78, -0.72, -2.56, 0.92, "Emissive")
    b.box(0.72, -2.64, 0.78, 0.92, -2.56, 0.92, "Emissive")
    b.box(-0.92, -2.64, 0.70, -0.78, -2.58, 0.76, "Emissive")
    b.box(0.78, -2.64, 0.70, 0.92, -2.58, 0.76, "Emissive")

    # Mirrors.
    def mirror():
        arm = b.box(0.88, 1.02, 1.28, 0.975, 1.08, 1.34, "Body")
        head = b.box(0.90, 0.98, 1.18, 0.975, 1.14, 1.32, "Body")
        glass = b.glass(
            [V(0.972, 1.12, 1.20), V(0.972, 1.12, 1.30), V(0.972, 1.00, 1.30), V(0.972, 1.00, 1.20)]
        )
        return arm + head + glass

    right_only(mirror())

    # Steps, mud flaps, wipers, antenna, roof lights.
    b.box(-0.96, -0.20, 0.30, -0.70, 1.05, 0.36, "Metal")
    b.box(0.70, -0.20, 0.30, 0.96, 1.05, 0.36, "Metal")
    right_only(b.box(0.70, AF + 0.40, 0.06, 0.92, AF + 0.48, 0.40, "Rubber"))
    right_only(b.box(0.70, AR + 0.46, 0.06, 0.92, AR + 0.54, 0.55, "Rubber"))
    b.box(-0.34, 1.34, 1.16, -0.30, 1.55, 1.185, "Metal")
    b.box(0.08, 1.34, 1.16, 0.12, 1.52, 1.185, "Metal")
    b.cylinder(V(-0.55, -0.10, 1.78), V(-0.55, -0.10, 1.90), 0.008, 5, "Metal")
    b.box(-0.46, -0.05, 1.785, 0.46, 0.08, 1.83, "Metal")
    for x in (-0.32, -0.11, 0.11, 0.32):
        b.box(x - 0.05, -0.02, 1.82, x + 0.05, 0.06, 1.90, "Emissive")

    # Interior, visible through glass.
    b.box(-0.78, -0.30, 0.48, 0.78, 1.05, 0.54, "Rubber")
    # Front seats.
    for x in (-0.38, 0.38):
        b.box(x - 0.18, 0.35, 0.54, x + 0.18, 0.78, 0.68, "Rubber")
        b.box(x - 0.18, 0.28, 0.68, x + 0.17, 0.42, 1.12, "Rubber")
    # Rear bench.
    b.box(-0.72, -0.22, 0.54, 0.72, 0.18, 0.70, "Rubber")
    b.box(-0.72, -0.28, 0.70, 0.72, -0.12, 1.08, "Rubber")
    # Dash and wheel (left-hand drive).
    b.box(-0.78, 0.95, 0.62, 0.78, 1.18, 0.92, "Body")
    b.box(-0.55, 1.05, 0.90, 0.15, 1.16, 1.08, "Body")
    add_torus(b, 0.15, 0.012, 10, 5, "Metal", Matrix.Translation(Vector((-0.38, 1.02, 0.92))) @ Matrix.Rotation(math.radians(68), 4, "X"))
    b.cylinder(V(-0.38, 1.04, 0.78), V(-0.38, 0.92, 0.90), 0.015, 5, "Metal")

    # Bed rails.
    b.cylinder(V(-0.90, -2.35, 1.20), V(-0.90, -0.50, 1.20), 0.018, 5, "Metal")
    b.cylinder(V(0.90, -2.35, 1.20), V(0.90, -0.50, 1.20), 0.018, 5, "Metal")
    b.cylinder(V(-0.90, -0.50, 1.20), V(0.90, -0.50, 1.20), 0.018, 5, "Metal")

    obj = b.finish("SM_Truck", bevel=0.007, angle=62.0, min_len=1.25)
    # Width is the only axis the arch bands push past the 1.95 m envelope.
    me = obj.data
    xs = [v.co.x for v in me.vertices]
    span = (max(xs) - min(xs)) or 1.0
    sx = 1.95 / span
    cx = (max(xs) + min(xs)) * 0.5
    for v in me.vertices:
        v.co.x = (v.co.x - cx) * sx
    me.update()
    return obj


def arch_band(b, y, z, x_in, x_out, r_in, r_out, a0, a1, segs, mat):
    angs = [a0 + (a1 - a0) * i / segs for i in range(segs + 1)]
    vts = []
    for a in angs:
        ca, sa = math.cos(a), math.sin(a)

        def P(x, r, ca=ca, sa=sa):
            return V(x, y + r * ca, z + r * sa)

        vts.append(
            [
                b.bm.verts.new(P(x_out, r_out)),
                b.bm.verts.new(P(x_out, r_in)),
                b.bm.verts.new(P(x_in, r_in)),
                b.bm.verts.new(P(x_in, r_out)),
            ]
        )
    faces = []
    for i in range(segs):
        for k in range(4):
            k2 = (k + 1) % 4
            faces.append(b.bm.faces.new((vts[i][k], vts[i][k2], vts[i + 1][k2], vts[i + 1][k])))
    faces.append(b.bm.faces.new(tuple(reversed(vts[0]))))
    faces.append(b.bm.faces.new(tuple(vts[-1])))
    b._tag(faces, mat)
    # Normals: outer skin away from the axle, inner skin toward it, sides ±X.
    r_mid = (r_in + r_out) * 0.5
    flips = []
    for f in faces:
        vs = [v.co for v in f.verts]
        nrm = (vs[1] - vs[0]).cross(vs[2] - vs[0])
        c = sum(vs, Vector()) / len(vs)
        radial = Vector((0.0, c.y - y, c.z - z))
        rl = radial.length or 1.0
        ru = radial / rl
        if abs(nrm.x) > abs(nrm.dot(ru)) * 1.2 and abs(c.x) > 0.2:
            if nrm.x * c.x < 0.0:
                flips.append(f)
        else:
            want_out = rl >= r_mid - 0.01
            dot = nrm.dot(ru)
            if want_out and dot < 0.0:
                flips.append(f)
            elif (not want_out) and dot > 0.0:
                flips.append(f)
    if flips:
        bmesh.ops.reverse_faces(b.bm, faces=flips)
    return faces


def add_torus(b, major, minor, seg_u, seg_v, mat, matrix):
    verts = []
    for i in range(seg_u):
        u = 2.0 * math.pi * i / seg_u
        ring = []
        for j in range(seg_v):
            v = 2.0 * math.pi * j / seg_v
            x = (major + minor * math.cos(v)) * math.cos(u)
            y = (major + minor * math.cos(v)) * math.sin(u)
            z = minor * math.sin(v)
            ring.append(b.bm.verts.new(matrix @ V(x, y, z)))
        verts.append(ring)
    faces = []
    for i in range(seg_u):
        i2 = (i + 1) % seg_u
        for j in range(seg_v):
            j2 = (j + 1) % seg_v
            faces.append(b.bm.faces.new((verts[i][j], verts[i2][j], verts[i2][j2], verts[i][j2])))
    b._tag(faces, mat)
    b.orient_outward(faces)
    return faces


# ---------------------------------------------------------------------------
# Boat
# ---------------------------------------------------------------------------

def build_boat():
    b = Builder()
    # RIB patrol boat. Origin at waterline amidships. Length 7.6, beam 2.6.

    def fullness(y):
        t = (y + 3.8) / 7.6
        if t < 0.10:
            f = 0.86 + 0.14 * (t / 0.10)
        elif t < 0.68:
            f = 1.0
        else:
            u = (t - 0.68) / 0.32
            f = math.cos(min(1.0, u) * math.pi * 0.5) ** 0.72
        return max(0.0, f)

    # Tube centerline, port stern -> bow -> starboard stern.
    path = []
    radii = []
    for i in range(12):
        t = i / 11.0
        y = -3.62 + t * 7.28
        f = fullness(y)
        rad = 0.24 * (0.42 + 0.58 * max(f, 0.18))
        outer = 1.275 * f
        cx = max(0.0, outer - rad * 0.92)
        cz = 0.22 + 0.20 * max(0.0, (y - 1.4) / 2.4)
        path.append(V(-cx, y, cz))
        radii.append(rad)
    # bow cap point is the last port sample; walk back on starboard
    star = []
    sr = []
    for i in range(10, -1, -1):
        t = i / 11.0
        y = -3.62 + t * 7.28
        f = fullness(y)
        rad = 0.24 * (0.42 + 0.58 * max(f, 0.18))
        outer = 1.275 * f
        cx = max(0.0, outer - rad * 0.92)
        cz = 0.22 + 0.20 * max(0.0, (y - 1.4) / 2.4)
        star.append(V(cx, y, cz))
        sr.append(rad)
    # Build the tube as a varying-radius loft rather than a constant pipe.
    tube_path = path + star[1:]
    tube_rad = radii + sr[1:]
    rings = []
    # frames
    pts = tube_path
    tangents = []
    for i in range(len(pts)):
        if i == 0:
            tng = pts[1] - pts[0]
        elif i == len(pts) - 1:
            tng = pts[-1] - pts[-2]
        else:
            tng = pts[i + 1] - pts[i - 1]
        tangents.append(tng.normalized() if tng.length > 1e-8 else V(0, 1, 0))
    up = V(0, 0, 1)
    nrm = up - tangents[0] * up.dot(tangents[0])
    nrm.normalize()
    prev = tangents[0]
    segs = 8
    for p, tng, rad in zip(pts, tangents, tube_rad):
        axis = prev.cross(tng)
        if axis.length > 1e-6:
            nrm = Matrix.Rotation(prev.angle(tng), 3, axis.normalized()) @ nrm
        nrm = nrm - tng * nrm.dot(tng)
        if nrm.length < 1e-6:
            nrm = up - tng * up.dot(tng)
        nrm.normalize()
        side = tng.cross(nrm).normalized()
        nrm = side.cross(tng).normalized()
        ring = []
        for k in range(segs):
            a = 2 * math.pi * k / segs
            # Slightly oval tube.
            ring.append(p + side * (math.cos(a) * rad * 1.05) + nrm * (math.sin(a) * rad * 0.92))
        rings.append(ring)
        prev = tng
    b.loft(rings, "Rubber", cap0=True, cap1=True)

    # Hull stations.
    hull = []
    ys = [-3.65, -3.1, -2.2, -1.0, 0.2, 1.4, 2.3, 3.0, 3.45, 3.72]
    for y in ys:
        f = fullness(y)
        bow = max(0.0, (y - 2.2) / 1.6)
        half = 0.78 * f
        keel = -0.46 * (1.0 - bow) + 0.38 * bow
        if y < -2.6:
            keel = -0.28
        chine_w = half * 0.62
        chine_z = keel * 0.45 + 0.02
        sheer_z = 0.14 + 0.22 * bow
        hull.append(
            [
                V(-half, y, sheer_z),
                V(-half * 0.96, y, sheer_z - 0.08),
                V(-chine_w, y, chine_z),
                V(0.0, y, keel),
                V(chine_w, y, chine_z),
                V(half * 0.96, y, sheer_z - 0.08),
                V(half, y, sheer_z),
            ]
        )
    b.loft(hull, "Body", cap0=True, cap1=True)
    # Deck quads between sheer points (index 0 and 6).
    # Already closed by the loft only along the ring — the ring includes the deck edge
    # but not a deck face. Add a deck.
    # Sample deck height and rebuild as boxes would z-fight. Add a thin deck slab per bay via boxes.
    b.box(-0.70, -3.2, 0.12, 0.70, 2.5, 0.16, "Body")

    # Transom and stern platform.
    b.box(-0.78, -3.78, -0.05, 0.78, -3.62, 0.36, "Body")
    b.box(-0.55, -3.80, 0.10, 0.55, -3.55, 0.16, "Metal")

    # Cuddy cabin.
    b.frustum(
        [V(-0.58, 1.35, 0.16), V(0.58, 1.35, 0.16), V(0.58, 1.35, 0.95), V(-0.58, 1.35, 0.95)],
        [V(-0.42, 2.55, 0.28), V(0.42, 2.55, 0.28), V(0.36, 2.55, 0.78), V(-0.36, 2.55, 0.78)],
        "Body",
    )
    b.box(-0.58, 1.40, 0.90, 0.58, 2.35, 1.08, "Body")
    # Cabin side windows and sloped front glass. Cut visually by placing glass proud of the walls.
    b.glass([V(-0.59, 1.70, 0.48), V(-0.59, 2.20, 0.48), V(-0.55, 2.20, 0.88), V(-0.55, 1.70, 0.88)])
    b.glass([V(0.59, 2.20, 0.48), V(0.59, 1.70, 0.48), V(0.55, 1.70, 0.88), V(0.55, 2.20, 0.88)])
    b.glass(
        [
            V(-0.40, 2.40, 0.42),
            V(0.40, 2.40, 0.42),
            V(0.32, 2.15, 0.92),
            V(-0.32, 2.15, 0.92),
        ]
    )
    # Open cabin rear: a frame, no door.
    b.box(-0.58, 1.32, 0.16, -0.48, 1.40, 0.95, "Body")
    b.box(0.48, 1.32, 0.16, 0.58, 1.40, 0.95, "Body")
    b.box(-0.58, 1.32, 0.88, 0.58, 1.40, 0.98, "Body")

    # Helm console.
    b.box(-0.28, 0.25, 0.16, 0.28, 1.05, 0.78, "Body")
    b.frustum(
        [V(-0.30, 0.55, 0.55), V(0.30, 0.55, 0.55), V(0.30, 0.55, 0.78), V(-0.30, 0.55, 0.78)],
        [V(-0.32, 1.05, 0.70), V(0.32, 1.05, 0.70), V(0.32, 1.05, 1.02), V(-0.32, 1.05, 1.02)],
        "Body",
    )
    b.glass([V(-0.22, 0.98, 0.78), V(0.22, 0.98, 0.78), V(0.20, 0.90, 0.98), V(-0.20, 0.90, 0.98)])
    add_torus(
        b,
        0.11,
        0.01,
        8,
        4,
        "Metal",
        Matrix.Translation(V(-0.12, 0.72, 0.78)) @ Matrix.Rotation(math.radians(70), 4, "X"),
    )
    # Helm windshield.
    b.box(-0.62, 0.18, 0.55, -0.56, 0.24, 1.15, "Metal")
    b.box(0.56, 0.18, 0.55, 0.62, 0.24, 1.15, "Metal")
    b.glass(
        [
            V(-0.58, 0.22, 0.62),
            V(0.58, 0.22, 0.62),
            V(0.52, 0.08, 1.18),
            V(-0.52, 0.08, 1.18),
        ]
    )

    # Rear bench and console foot.
    b.box(-0.62, -2.55, 0.16, 0.62, -2.05, 0.32, "Body")
    b.box(-0.62, -2.50, 0.32, 0.62, -2.10, 0.42, "Rubber")
    b.box(-0.62, -2.15, 0.32, 0.62, -2.05, 0.62, "Rubber")

    # Twin outboards.
    for x in (-0.34, 0.34):
        b.box(x - 0.12, -3.72, 0.18, x + 0.12, -3.38, 0.62, "Body")
        b.box(x - 0.08, -3.68, -0.35, x + 0.08, -3.48, 0.22, "Metal")
        b.box(x - 0.015, -3.70, -0.48, x + 0.015, -3.55, -0.30, "Metal")
        b.cylinder(V(x, -3.62, -0.22), V(x, -3.78, -0.22), 0.06, 8, "Metal")

    # Bow rail along the tube crown, and stern rail.
    rail = []
    for i in range(12):
        t = i / 11.0
        y = -1.0 + t * 4.6
        f = fullness(min(3.5, y))
        rad = 0.25 * (0.40 + 0.60 * max(f, 0.15))
        outer = 1.30 * f
        cx = max(0.02, outer - rad * 0.92)
        cz = 0.22 + 0.20 * max(0.0, (y - 1.4) / 2.4) + rad * 0.9 + 0.08
        rail.append(V(-cx, y, cz))
    # only port rail then mirror by also adding starboard explicitly
    b.pipe_along(rail, 0.012, 5, "Metal", caps=True)
    b.pipe_along([V(-p.x, p.y, p.z) for p in rail], 0.012, 5, "Metal", caps=True)
    b.pipe_along([rail[-1], V(0, 3.55, rail[-1].z + 0.02), V(-rail[-1].x, rail[-1].y, rail[-1].z)], 0.012, 5, "Metal", caps=False)
    b.cylinder(V(-0.7, -3.45, 0.42), V(0.7, -3.45, 0.42), 0.014, 5, "Metal")

    # Cleats and a small anchor locker hatch.
    for x, y in ((-0.45, 2.7), (0.45, 2.7), (-0.55, -2.8), (0.55, -2.8)):
        b.box(x - 0.06, y, 0.16, x + 0.06, y + 0.05, 0.20, "Metal")
        b.cylinder(V(x - 0.04, y + 0.025, 0.20), V(x + 0.04, y + 0.025, 0.20), 0.012, 6, "Metal")
    b.box(-0.18, 2.55, 0.16, 0.18, 2.95, 0.20, "Body")

    # Collar straps over the tubes.
    for y in (-2.2, -0.4, 1.6):
        f = fullness(y)
        rad = 0.25 * (0.40 + 0.60 * f)
        outer = 1.30 * f
        cx = outer - rad * 0.92
        b.cylinder(V(-cx, y, 0.22), V(-cx, y + 0.04, 0.22 + rad), 0.012, 5, "Rubber")
        b.cylinder(V(cx, y, 0.22), V(cx, y + 0.04, 0.22 + rad), 0.012, 5, "Rubber")

    obj = b.finish("SM_Boat", bevel=0.0, angle=46.0, min_len=0.4)
    # Lock length 7.6 and beam 2.6, origin stays at the waterline amidships.
    me = obj.data
    xs = [v.co.x for v in me.vertices]
    ys = [v.co.y for v in me.vertices]
    sx = 2.60 / ((max(xs) - min(xs)) or 1.0)
    sy = 7.60 / ((max(ys) - min(ys)) or 1.0)
    cx = (max(xs) + min(xs)) * 0.5
    cy = (max(ys) + min(ys)) * 0.5
    for v in me.vertices:
        v.co.x = (v.co.x - cx) * sx
        v.co.y = (v.co.y - cy) * sy
    me.update()
    return obj


# ---------------------------------------------------------------------------
# Helicopter + rotors
# ---------------------------------------------------------------------------

def super_ring(y, hx, zb, zt, n=16, exp=2.6):
    zc = (zb + zt) * 0.5
    zh = (zt - zb) * 0.5 * 0.5
    # zh above is half-height; the parametric uses full half-extent.
    zh = (zt - zb) * 0.5
    pts = []
    for i in range(n):
        a = 2.0 * math.pi * i / n - math.pi / 2.0
        ca, sa = math.cos(a), math.sin(a)

        def sp(v):
            return math.copysign(abs(v) ** (2.0 / exp), v) if abs(v) > 1e-8 else 0.0

        pts.append(V(hx * sp(ca), y, zc + zh * sp(sa)))
    return pts


def build_heli():
    b = Builder()
    sections = [
        (1.72, 0.03, 0.46, 0.58, 2.1),
        (1.46, 0.22, 0.26, 0.74, 2.2),
        (1.18, 0.44, 0.08, 1.00, 2.3),
        (0.88, 0.60, -0.02, 1.20, 2.5),
        (0.52, 0.70, -0.08, 1.32, 2.6),
        (0.12, 0.74, -0.11, 1.38, 2.7),
        (-0.28, 0.73, -0.10, 1.36, 2.7),
        (-0.66, 0.62, -0.02, 1.26, 2.5),
        (-0.98, 0.36, 0.10, 0.98, 2.3),
        (-1.28, 0.20, 0.26, 0.70, 2.1),
        (-1.75, 0.145, 0.34, 0.56, 2.0),
        (-2.70, 0.125, 0.36, 0.52, 2.0),
        (-3.70, 0.115, 0.38, 0.50, 2.0),
        (-4.65, 0.105, 0.40, 0.50, 2.0),
        (-5.46, 0.07, 0.42, 0.50, 2.0),
    ]
    rings = [super_ring(y, hx, zb, zt, n=16, exp=exp) for y, hx, zb, zt, exp in sections]
    fus = b.loft(rings, "Body", cap0=False, cap1=True)
    b.force_away(fus, lambda c: c - V(0.0, c.y, 0.55))
    b.cone(V(0, 1.66, 0.52), V(0, 1.74, 0.52), 0.08, 0.012, 8, "Body", caps=True)

    b.bm.normal_update()
    for f in fus:
        if not f.is_valid:
            continue
        c = f.calc_center_median()
        n = f.normal
        windshield = c.y > 0.75 and c.z > 0.20 and (n.y > 0.2 or n.z < -0.25)
        side = abs(n.x) > 0.5 and -0.50 < c.y < 0.65 and 0.38 < c.z < 1.18
        if windshield or side:
            f.material_index = M["Glass"]

    # Cabin floor at z=0, centered on the origin.
    b.box(-0.62, -0.78, -0.02, 0.62, 0.78, 0.0, "Body")
    # Seats.
    for x in (-0.28, 0.28):
        b.box(x - 0.16, -0.15, 0.02, x + 0.16, 0.28, 0.16, "Rubber")
        b.box(x - 0.16, -0.22, 0.16, x + 0.14, -0.05, 0.55, "Rubber")
    b.box(-0.48, -0.62, 0.02, 0.48, -0.28, 0.14, "Rubber")
    b.box(-0.48, -0.70, 0.14, 0.48, -0.52, 0.42, "Rubber")
    # Glare shield and cyclic.
    b.box(-0.42, 0.48, 0.28, 0.42, 0.72, 0.42, "Body")
    b.cylinder(V(0.0, 0.15, 0.05), V(0.05, 0.32, 0.38), 0.012, 5, "Metal")
    b.cylinder(V(-0.22, -0.05, 0.10), V(-0.22, 0.15, 0.28), 0.01, 4, "Metal")

    # Engine deck and exhaust.
    b.box(-0.26, -1.05, 1.05, 0.26, -0.35, 1.48, "Body")
    b.cylinder(V(0.18, -0.85, 1.20), V(0.28, -1.25, 1.12), 0.055, 8, "Metal")
    b.box(-0.10, -0.55, 1.42, 0.10, -0.15, 1.62, "Metal")  # mast base
    b.cylinder(V(0, -0.15, 1.48), V(0, -0.15, 1.66), 0.07, 10, "Metal")

    # Skids.
    for x in (-0.55, 0.55):
        b.cylinder(V(x, -1.05, -0.56), V(x, 1.20, -0.56), 0.032, 8, "Metal")
        b.box(x - 0.04, -0.55, -0.60, x + 0.04, 0.15, -0.54, "Rubber")
        b.box(x - 0.04, 0.55, -0.60, x + 0.04, 1.05, -0.54, "Rubber")
    b.cylinder(V(-0.55, 0.85, -0.56), V(0.55, 0.85, -0.56), 0.02, 6, "Metal")
    b.cylinder(V(-0.55, -0.45, -0.56), V(0.55, -0.45, -0.56), 0.02, 6, "Metal")
    for x, y in ((-0.55, 0.85), (0.55, 0.85), (-0.55, -0.45), (0.55, -0.45)):
        b.cylinder(V(x, y, -0.54), V(x * 0.55, y * 0.85, -0.06), 0.018, 5, "Metal")

    # Tail fin, stab, tail-rotor axle (port side).
    b.frustum(
        [V(-0.035, -4.55, 0.48), V(0.035, -4.55, 0.48), V(0.035, -5.15, 0.48), V(-0.035, -5.15, 0.48)],
        [V(-0.018, -4.95, 1.42), V(0.018, -4.95, 1.42), V(0.018, -5.46, 1.36), V(-0.018, -5.46, 1.36)],
        "Body",
    )
    b.box(-0.62, -5.22, 1.12, 0.62, -4.92, 1.18, "Body")
    b.cylinder(V(-0.04, -5.02, 0.95), V(-0.20, -5.02, 0.95), 0.055, 8, "Metal")
    # Nav lights.
    b.box(-0.02, 1.62, 0.55, 0.02, 1.70, 0.60, "Emissive")
    b.box(-0.78, 0.10, 0.55, -0.72, 0.16, 0.60, "Emissive")
    b.box(0.72, 0.10, 0.55, 0.78, 0.16, 0.60, "Emissive")
    b.cylinder(V(0.0, -0.2, 1.36), V(0.0, -0.55, 1.40), 0.008, 4, "Metal")

    # Length is nose 1.86 to fin trailing -5.48 = 7.34. Pull the fin back into ~7.2
    # by the coordinates above: 1.86 - (-5.48) = 7.34. Nudge is fine (~7.2 spec).
    obj = b.finish("SM_Heli", bevel=0.01, angle=46.0, min_len=0.25)
    return obj


def airfoil_pts(n_upper=4):
    # (u 0..1 LE to TE, thickness factor -1..1) going around.
    raw = [
        (0.00, 0.00),
        (0.08, 0.42),
        (0.22, 0.62),
        (0.45, 0.55),
        (0.70, 0.28),
        (0.92, 0.08),
        (1.00, 0.00),
        (0.78, -0.18),
        (0.48, -0.32),
        (0.20, -0.28),
        (0.06, -0.16),
    ]
    return raw


def build_blade_rotor(name, radius, n_blades, span_axis, spin_axis, n_span=6, pitch_root=11.0, pitch_tip=3.0, chord_root=0.32, chord_tip=0.15, thick_root=0.034, thick_tip=0.012):
    """span_axis is the first blade direction. spin_axis is the rotation axis ('Z','Y','X')."""
    b = Builder()
    profile = airfoil_pts()
    # Hub.
    if spin_axis == "Z":
        b.cylinder(V(0, 0, -0.04), V(0, 0, 0.06), radius * 0.035 + 0.08, 10, "Body")
    elif spin_axis == "Y":
        b.cylinder(V(0, -0.06, 0), V(0, 0.08, 0), 0.10, 10, "Metal")
        # blades Body; hub already metal. User allowed Body for main rotor — prop uses metal hub.
        if name == "SM_Rotor":
            pass
    else:
        b.cylinder(V(-0.04, 0, 0), V(0.04, 0, 0), 0.06, 8, "Body")

    def place(u, zt, span, chord, thick, twist, blade_angle):
        # local: span along +X, chord along +Y (LE at +Y), thickness +Z, then rotate onto the rotor.
        x = (u - 0.22) * chord
        # LE at u=0 should be toward +Y for the +X blade of a Z-rotor.
        y = (0.22 - u) * chord
        z = zt * thick
        ct, st = math.cos(twist), math.sin(twist)
        y, z = y * ct - z * st, y * st + z * ct
        p = V(span, y, z)
        if spin_axis == "Z":
            ca, sa = math.cos(blade_angle), math.sin(blade_angle)
            p = V(p.x * ca - p.y * sa, p.x * sa + p.y * ca, p.z)
        elif spin_axis == "Y":
            # Disc in XZ, span starts along +Z. Rotate local XY blade (span X, chord Y) onto Z/X.
            # local (span, chord, thick) -> (chord, thick, span) then spin around Y.
            span_p, chord_p, thick_p = p.x, p.y, p.z
            p = V(chord_p, thick_p, span_p)
            ca, sa = math.cos(blade_angle), math.sin(blade_angle)
            p = V(p.x * ca + p.z * sa, p.y, -p.x * sa + p.z * ca)
        else:
            # Tail rotor: disc in YZ, spin around X. Span starts along +Z.
            span_p, chord_p, thick_p = p.x, p.y, p.z
            p = V(thick_p, chord_p, span_p)
            ca, sa = math.cos(blade_angle), math.sin(blade_angle)
            p = V(p.x, p.y * ca - p.z * sa, p.y * sa + p.z * ca)
        return p

    root = radius * 0.12
    for blade in range(n_blades):
        ang = 2.0 * math.pi * blade / n_blades
        rings = []
        for s in range(n_span):
            t = s / (n_span - 1)
            span = root + (radius - root) * t
            chord = chord_root * (1 - t) + chord_tip * t
            thick = thick_root * (1 - t) + thick_tip * t
            twist = math.radians(pitch_root * (1 - t) + pitch_tip * t)
            ring = [place(u, zt, span, chord, thick, twist, ang) for u, zt in profile]
            rings.append(ring)
        b.loft(rings, "Body", cap0=True, cap1=True)

    # Force Body-only on the main rotor (hub cylinder was Body already if we used Body).
    if name == "SM_Rotor":
        for f in b.bm.faces:
            f.material_index = M["Body"]
    obj = b.finish(name, bevel=0.0, angle=35.0)
    me = obj.data
    if spin_axis == "Z":
        m = max(math.hypot(v.co.x, v.co.y) for v in me.vertices) or 1
        s = radius / m
        for v in me.vertices:
            v.co.x *= s
            v.co.y *= s
    elif spin_axis == "Y":
        m = max(math.hypot(v.co.x, v.co.z) for v in me.vertices) or 1
        s = radius / m
        for v in me.vertices:
            v.co.x *= s
            v.co.z *= s
    else:
        m = max(math.hypot(v.co.y, v.co.z) for v in me.vertices) or 1
        s = radius / m
        for v in me.vertices:
            v.co.y *= s
            v.co.z *= s
    me.update()
    return obj


def build_rotor():
    return build_blade_rotor(
        "SM_Rotor",
        radius=4.1,
        n_blades=2,
        span_axis="X",
        spin_axis="Z",
        n_span=5,
        pitch_root=10.0,
        pitch_tip=2.5,
        chord_root=0.34,
        chord_tip=0.16,
        thick_root=0.032,
        thick_tip=0.011,
    )


def build_tail_rotor():
    return build_blade_rotor(
        "SM_TailRotor",
        radius=0.70,
        n_blades=2,
        span_axis="Z",
        spin_axis="X",
        n_span=4,
        pitch_root=12.0,
        pitch_tip=4.0,
        chord_root=0.10,
        chord_tip=0.055,
        thick_root=0.012,
        thick_tip=0.005,
    )


def build_prop():
    return build_blade_rotor(
        "SM_Prop",
        radius=1.80,
        n_blades=4,
        span_axis="Z",
        spin_axis="Y",
        n_span=5,
        pitch_root=28.0,
        pitch_tip=12.0,
        chord_root=0.22,
        chord_tip=0.10,
        thick_root=0.028,
        thick_tip=0.008,
    )


# ---------------------------------------------------------------------------
# Plane
# ---------------------------------------------------------------------------

def build_plane():
    b = Builder()
    # Twin-turboprop transport. Origin at cargo-floor center.
    # Cargo floor: Y ±4 (8 m), X ±1.3 (2.6 m), ceiling z=2.3.
    # Overall length 22 (nose y=9.4, tail y=-12.6), span 22 (x ±11).

    fus_secs = [
        (9.35, 0.05, 1.15, 1.30, 2.0),
        (8.70, 0.28, 0.85, 1.55, 2.1),
        (8.00, 0.55, 0.45, 1.85, 2.2),
        (7.20, 0.85, 0.05, 2.15, 2.4),
        (6.30, 1.15, -0.25, 2.40, 2.6),
        (5.30, 1.38, -0.48, 2.55, 2.8),
        (4.15, 1.50, -0.58, 2.62, 3.0),
        (2.20, 1.52, -0.62, 2.64, 3.0),
        (0.0, 1.52, -0.62, 2.64, 3.0),
        (-2.20, 1.52, -0.60, 2.62, 3.0),
        (-4.00, 1.48, -0.50, 2.58, 2.9),
    ]
    rings = [super_ring(y, hx, zb, zt, n=14, exp=exp) for y, hx, zb, zt, exp in fus_secs]
    fus_faces = b.loft(rings, "Body", cap0=False, cap1=False)
    b.force_away(fus_faces, lambda c: c - V(0.0, c.y, 1.00))
    b.cone(V(0, 9.25, 1.22), V(0, 9.40, 1.22), 0.12, 0.01, 8, "Body")

    # Cockpit glass: overlay panels on the nose so the greenhouse reads.
    b.glass(
        [
            V(-0.55, 8.15, 1.15),
            V(0.55, 8.15, 1.15),
            V(0.32, 7.15, 2.05),
            V(-0.32, 7.15, 2.05),
        ]
    )
    b.glass(
        [
            V(-0.15, 8.55, 1.05),
            V(0.15, 8.55, 1.05),
            V(0.48, 7.70, 1.70),
            V(0.10, 7.55, 1.85),
        ]
    )
    b.glass(
        [
            V(0.15, 8.55, 1.05),
            V(-0.15, 8.55, 1.05),
            V(-0.10, 7.55, 1.85),
            V(-0.48, 7.70, 1.70),
        ]
    )
    # Small cabin windows.
    for y in (3.2, 1.4, -0.4, -2.2):
        for x in (1.50, -1.50):
            s = 1 if x > 0 else -1
            b.glass(
                [
                    V(x, y - 0.16, 1.55),
                    V(x, y + 0.16, 1.55),
                    V(x - 0.02 * s, y + 0.16, 1.82),
                    V(x - 0.02 * s, y - 0.16, 1.82),
                ]
            )

    # Interior shell. Clear volume x±1.30, y±4, z 0..2.30. Normals from thin boxes.
    # Floor, walkable top at z=0.
    b.box(-1.30, -4.00, -0.05, 1.30, 4.00, 0.0, "Metal")
    # Floor seams.
    for y in (-2.0, 0.0, 2.0):
        b.box(-1.20, y - 0.015, 0.0, 1.20, y + 0.015, 0.012, "Metal")
    # Side walls (inner face at ±1.30).
    b.box(-1.42, -3.95, 0.0, -1.30, 3.95, 2.30, "Body")
    b.box(1.30, -3.95, 0.0, 1.42, 3.95, 2.30, "Body")
    # Ceiling.
    b.box(-1.30, -3.95, 2.30, 1.30, 3.95, 2.42, "Body")
    # Forward bulkhead with a cockpit window.
    b.box(-1.30, 3.92, 0.0, 1.30, 4.02, 0.70, "Body")
    b.box(-1.30, 3.92, 1.70, 1.30, 4.02, 2.30, "Body")
    b.box(-1.30, 3.92, 0.70, -0.35, 4.02, 1.70, "Body")
    b.box(0.35, 3.92, 0.70, 1.30, 4.02, 1.70, "Body")
    b.glass(
        [
            V(-0.30, 4.03, 0.78),
            V(0.30, 4.03, 0.78),
            V(0.30, 4.03, 1.60),
            V(-0.30, 4.03, 1.60),
        ]
    )
    # Rear frame — does not close the opening.
    b.box(-1.48, -4.08, 2.28, 1.48, -3.92, 2.62, "Body")
    b.box(-1.48, -4.08, 0.0, -1.30, -3.92, 2.30, "Body")
    b.box(1.30, -4.08, 0.0, 1.48, -3.92, 2.30, "Body")
    b.box(-1.30, -4.08, -0.08, 1.30, -3.92, 0.02, "Metal")

    # Ribs and troop seats.
    for y in (-3.2, -2.4, -1.6, -0.8, 0.0, 0.8, 1.6, 2.4, 3.2):
        b.box(-1.22, y - 0.025, 0.55, -1.08, y + 0.025, 2.22, "Metal")
        b.box(1.08, y - 0.025, 0.55, 1.22, y + 0.025, 2.22, "Metal")
        b.box(-1.15, y - 0.025, 2.12, 1.15, y + 0.025, 2.24, "Metal")
    for y0, y1 in ((-3.5, -2.3), (-2.0, -0.8), (0.2, 1.4), (1.8, 3.4)):
        b.box(-1.22, y0, 0.08, -0.82, y1, 0.42, "Body")
        b.box(0.82, y0, 0.08, 1.22, y1, 0.42, "Body")
        b.box(-1.22, y0, 0.42, -1.05, y1, 0.85, "Body")
        b.box(1.05, y0, 0.42, 1.22, y1, 0.85, "Body")

    # Open ramp, hinge at the rear lip, foot at ground contact of the gear.
    b.frustum(
        [V(-1.15, -4.02, 0.0), V(1.15, -4.02, 0.0), V(1.15, -4.02, -0.05), V(-1.15, -4.02, -0.05)],
        [V(-1.05, -6.55, -1.50), V(1.05, -6.55, -1.50), V(1.05, -6.55, -1.56), V(-1.05, -6.55, -1.56)],
        "Metal",
    )
    # Ramp ribs and side curbs (low, not blocking the view).
    for y in (-4.6, -5.3, -6.0):
        z = -1.50 * ((y + 4.02) / (-6.55 + 4.02))
        b.box(-1.05, y, z + 0.02, 1.05, y + 0.04, z + 0.08, "Metal")
    b.cylinder(V(-0.9, -4.02, 0.0), V(0.9, -4.02, 0.0), 0.03, 6, "Metal")

    # Dorsal spine and tail. Sits on the roof, aft, clear of the cargo opening.
    tail_secs = [
        (-2.4, 0.55, 2.50, 2.85, 2.4),
        (-4.3, 0.48, 2.40, 3.15, 2.2),
        (-6.4, 0.32, 2.70, 3.70, 2.0),
        (-8.6, 0.18, 3.30, 4.80, 2.0),
        (-10.6, 0.10, 4.20, 6.15, 2.0),
        (-12.40, 0.035, 5.05, 5.55, 2.0),
    ]
    b.loft([super_ring(y, hx, zb, zt, n=8, exp=exp) for y, hx, zb, zt, exp in tail_secs], "Body", cap0=True, cap1=True)
    # Horizontal stabilizer on the fin (T-tail). Root chord ends at y=-12.6 so overall length is 22 m.
    def stab_ring(x, zc=5.85):
        chord = 1.45 * (1.0 - 0.32 * abs(x) / 3.6)
        le = -11.15
        return [
            V(x, le, zc),
            V(x, le - chord * 0.25, zc + 0.08),
            V(x, le - chord * 0.7, zc + 0.04),
            V(x, le - chord, zc),
            V(x, le - chord * 0.7, zc - 0.05),
            V(x, le - chord * 0.25, zc - 0.06),
        ]

    b.loft([stab_ring(x) for x in (-3.6, -2.4, -1.2, 0.0, 1.2, 2.4, 3.6)], "Body", cap0=True, cap1=True)

    # Wings, right side then mirror. Tip at x=11.
    def wing_ring(x):
        t = (x - 1.40) / (11.0 - 1.40)
        t = max(0.0, min(1.0, t))
        chord = 3.25 + t * (1.40 - 3.25)
        le = 2.05 - t * 1.05
        dih = (x - 1.40) * math.tan(math.radians(3.2))
        zc = 2.55 + dih
        thick = chord * (0.15 - 0.05 * t)
        pts = []
        for u, zt in airfoil_pts():
            pts.append(V(x, le - u * chord, zc + zt * thick))
        return pts

    xs = [1.40, 2.4, 4.0, 6.2, 8.6, 11.0]
    right_wing = b.loft([wing_ring(x) for x in xs], "Body", cap0=True, cap1=True)
    b.mirror_x(right_wing)
    # Small winglet.
    b.box(10.85, 0.55, 2.95, 11.0, 1.15, 3.35, "Body")
    b.box(-11.0, 0.55, 2.95, -10.85, 1.15, 3.35, "Body")

    # Nacelles + spinners. Prop plane is the separate mesh; spinner marks the hub.
    def nacelle(x):
        zs = 2.12 + (abs(x) - 1.4) * math.tan(math.radians(3.2))
        stations = []
        for y, r in ((3.40, 0.05), (3.05, 0.26), (2.55, 0.40), (1.70, 0.44), (0.95, 0.40), (0.40, 0.24)):
            ring = []
            for k in range(10):
                a = 2 * math.pi * k / 10
                ring.append(V(x + math.cos(a) * r, y, zs + math.sin(a) * r))
            stations.append(ring)
        b.loft(stations, "Metal", cap0=True, cap1=True)
        b.cylinder(V(x, 1.15, zs + 0.30), V(x, 1.55, zs + 0.55), 0.08, 6, "Body")  # pylon
        b.cylinder(V(x + 0.15, 1.4, zs), V(x + 0.42, 1.15, zs - 0.05), 0.05, 6, "Metal")  # exhaust

    nacelle(4.05)
    nacelle(-4.05)

    # Gear. Bottoms share z=-1.50 so the ramp meets the ground.
    def wheel(x, y, zc, rad, width):
        b.cylinder(V(x - width * 0.5, y, zc), V(x + width * 0.5, y, zc), rad, 10, "Body")
        b.cylinder(V(x - width * 0.55, y, zc), V(x + width * 0.55, y, zc), rad * 0.55, 8, "Metal")

    wheel(0.0, 6.6, -1.18, 0.32, 0.18)
    b.cylinder(V(0, 6.6, -1.18), V(0, 6.6, -0.35), 0.045, 6, "Metal")
    b.box(-0.08, 6.35, -0.45, 0.08, 6.85, -0.30, "Metal")
    for x in (-1.20, 1.20):
        wheel(x, -0.35, -1.02, 0.48, 0.26)
        b.cylinder(V(x, -0.35, -1.02), V(x * 0.7, -0.15, -0.45), 0.06, 6, "Metal")
        b.box(x - 0.18, -0.7, -0.55, x + 0.05 * (1 if x > 0 else -1), 0.15, -0.40, "Body")

    # Cockpit tub so the nose glass isn't hollow.
    b.box(-0.45, 6.4, 0.55, 0.45, 7.6, 0.62, "Body")
    b.box(-0.42, 6.7, 0.62, -0.08, 7.15, 0.78, "Body")
    b.box(0.08, 6.7, 0.62, 0.42, 7.15, 0.78, "Body")
    b.box(-0.35, 7.3, 0.70, 0.35, 7.7, 1.05, "Body")

    obj = b.finish("SM_Plane", bevel=0.01, angle=52.0, min_len=2.2)
    return obj


# ---------------------------------------------------------------------------
# Vegetation and rocks
# ---------------------------------------------------------------------------

def fit_height(obj, height):
    me = obj.data
    zs = [v.co.z for v in me.vertices]
    z0, z1 = min(zs), max(zs)
    h = z1 - z0 or 1.0
    s = height / h
    for v in me.vertices:
        v.co.x *= s
        v.co.y *= s
        v.co.z = (v.co.z - z0) * s
    me.update()


def build_pine():
    b = Builder()
    # Trunk, 11 m model. Root flare and a little lean.
    rings = []
    segs = 7
    for i in range(9):
        t = i / 8.0
        z = t * 8.6
        rad = 0.34 * (1.0 - t) ** 0.72 + 0.045
        if i == 0:
            rad = 0.46
        lean = 0.10 * t
        ring = []
        for k in range(segs):
            a = 2 * math.pi * k / segs + 0.15
            wob = 1.0 + 0.06 * math.sin(a * 3 + i)
            ring.append(V(math.cos(a) * rad * wob + lean, math.sin(a) * rad * wob * 0.94, z))
        rings.append(ring)
    b.loft(rings, "Bark", cap0=True, cap1=True)
    # Leader
    b.cone(V(0.12, 0.0, 8.4), V(0.18, 0.02, 11.0), 0.05, 0.008, 5, "Bark", caps=True)

    layers = [
        (1.7, 3.6, 2.15, 0.45),
        (2.9, 4.9, 1.95, 0.42),
        (4.1, 6.1, 1.70, 0.38),
        (5.2, 7.2, 1.42, 0.34),
        (6.3, 8.2, 1.12, 0.30),
        (7.3, 9.1, 0.82, 0.26),
        (8.3, 10.0, 0.52, 0.20),
        (9.2, 11.0, 0.28, 0.12),
    ]
    for li, (z0, z1, rad, droop) in enumerate(layers):
        n = 9
        rot = (math.pi / n) * (li % 2)
        skirt = []
        mid = []
        for k in range(n):
            a = 2 * math.pi * k / n + rot
            wob = 0.88 + 0.16 * math.sin(a * 2 + li)
            skirt.append(V(math.cos(a) * rad * wob, math.sin(a) * rad * wob, z0 - droop * (0.7 + 0.3 * wob)))
            mid.append(
                V(
                    math.cos(a) * rad * 0.48 * wob,
                    math.sin(a) * rad * 0.48 * wob,
                    (z0 + z1) * 0.48,
                )
            )
        apex = [V(0.05 * math.sin(li), 0.04 * math.cos(li), z1)]
        # loft skirt -> mid -> apex ring (apex as a tiny ring)
        tiny = []
        for k in range(n):
            a = 2 * math.pi * k / n
            tiny.append(V(math.cos(a) * 0.02, math.sin(a) * 0.02, z1))
        b.loft([skirt, mid, tiny], "Foliage", cap0=False, cap1=True)
    obj = b.finish("SM_Pine", bevel=0.0, angle=40.0)
    fit_height(obj, 11.0)
    return obj


def build_broadleaf():
    b = Builder()
    rings = []
    segs = 6
    for i in range(7):
        t = i / 6.0
        z = t * 2.5
        rad = 0.28 * (1 - t) + 0.10
        if i == 0:
            rad = 0.42
        ring = []
        for k in range(segs):
            a = 2 * math.pi * k / segs
            wob = 1 + 0.08 * math.sin(a * 2 + i)
            ring.append(V(math.cos(a) * rad * wob, math.sin(a) * rad * wob, z))
        rings.append(ring)
    b.loft(rings, "Bark", cap0=True, cap1=True)
    # Three limbs.
    limbs = [(V(0.05, 0.0, 2.2), V(0.7, 0.4, 4.0), 0.09, 0.05),
             (V(-0.05, 0.02, 2.1), V(-0.8, -0.2, 3.8), 0.08, 0.045),
             (V(0.0, -0.05, 2.3), V(0.2, -0.7, 4.2), 0.075, 0.04)]
    for a, c, r0, r1 in limbs:
        b.cone(a, c, r0, r1, 5, "Bark", caps=True)

    def ico(sub, mat):
        pre = set(b.bm.faces)
        bmesh.ops.create_icosphere(b.bm, subdivisions=sub, radius=1.0)
        return b._tag(b.new_faces_since(pre), mat)

    def deform(faces, scale, loc, seed):
        verts = list({v for f in faces for v in f.verts})
        for v in verts:
            n = v.co.normalized()
            disp = 0.16 * math.sin(n.x * 3.2 + seed) + 0.10 * math.sin(n.y * 4.4 + n.z * 2.2 + seed)
            v.co = (n * (1.0 + disp))
            v.co.x = v.co.x * scale[0] + loc[0]
            v.co.y = v.co.y * scale[1] + loc[1]
            v.co.z = v.co.z * scale[2] + loc[2]

    main = ico(3, "Foliage")
    deform(main, (3.3, 2.9, 2.15), (0.1, 0.0, 6.15), 1.2)
    lobe_a = ico(2, "Foliage")
    deform(lobe_a, (1.7, 1.5, 1.25), (1.6, 0.7, 5.6), 2.4)
    lobe_b = ico(2, "Foliage")
    deform(lobe_b, (1.5, 1.7, 1.15), (-1.5, -0.5, 5.9), 3.1)
    lobe_c = ico(1, "Foliage")
    deform(lobe_c, (1.2, 1.1, 0.9), (0.2, -1.4, 6.6), 4.0)
    obj = b.finish("SM_Broadleaf", bevel=0.0, angle=38.0)
    fit_height(obj, 9.0)
    return obj


def build_palm():
    b = Builder()
    segs = 6
    n = 12
    rings = []
    for i in range(n):
        t = i / (n - 1)
        z = t * 5.5
        rad = 0.22 * (1 - t) + 0.11
        if i == 0:
            rad = 0.30
        lean = 0.55 * t * t
        sway = 0.12 * math.sin(t * 3.1)
        ring = []
        for k in range(segs):
            a = 2 * math.pi * k / segs + t * 0.6
            wob = 1 + 0.05 * math.sin(a * 3 + i)
            ring.append(V(lean + math.cos(a) * rad * wob, sway + math.sin(a) * rad * wob, z))
        rings.append(ring)
    b.loft(rings, "Bark", cap0=True, cap1=True)
    crown = V(0.55, 0.12, 5.45)
    # Crown shaft.
    b.cone(crown, crown + V(0, 0, 0.35), 0.12, 0.05, 6, "Foliage")
    for i in range(9):
        az = 2 * math.pi * i / 9.0 + (0.12 if i % 2 else 0.0)
        droop = 0.85 + 0.35 * (i % 3)
        length = 2.15 + 0.25 * math.sin(i * 1.7)
        lift = 0.55 if i % 4 == 0 else 0.15
        pts_c = []
        pts_l = []
        pts_r = []
        steps = 5
        for s in range(steps):
            t = s / (steps - 1)
            dirx = math.cos(az)
            diry = math.sin(az)
            z = crown.z + lift * (1 - t) + 0.25 * math.sin(t * math.pi) - droop * t ** 1.45
            rad = 0.12 + length * t
            c = V(crown.x + dirx * rad, crown.y + diry * rad, z)
            w = (0.28 * (1 - t) ** 0.85 + 0.015)
            side = V(-diry, dirx, 0)
            up = 0.035 * (1 - t)
            pts_c.append(c + V(0, 0, up))
            pts_l.append(c + side * w)
            pts_r.append(c - side * w)
        # Two ribbons forming a V.
        rings = []
        for s in range(steps):
            rings.append([pts_l[s], pts_c[s], pts_r[s]])
        b.loft(rings, "Foliage", cap0=False, cap1=False)
    obj = b.finish("SM_Palm", bevel=0.0, angle=42.0)
    fit_height(obj, 8.0)
    return obj


def build_bush():
    b = Builder()

    def blob(sub, scale, loc, seed):
        pre = set(b.bm.faces)
        bmesh.ops.create_icosphere(b.bm, subdivisions=sub, radius=1.0)
        faces = b.new_faces_since(pre)
        verts = list({v for f in faces for v in f.verts})
        for v in verts:
            n = v.co.normalized()
            d = 0.22 * math.sin(n.x * 4 + seed) + 0.14 * math.sin(n.z * 5 + n.y * 3 + seed)
            p = n * (1 + d)
            v.co = V(p.x * scale[0] + loc[0], p.y * scale[1] + loc[1], p.z * scale[2] + loc[2])
        b._tag(faces, "Foliage")
        return faces

    blob(2, (0.62, 0.55, 0.42), (0.0, 0.05, 0.48), 0.4)
    blob(1, (0.36, 0.34, 0.26), (0.28, -0.10, 0.36), 1.7)
    obj = b.finish("SM_Bush", bevel=0.0, angle=35.0)
    fit_height(obj, 1.2)
    return obj


def build_rock(name, longest, seed, scale):
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1.0)
    for v in bm.verts:
        n = v.co.normalized()
        f = 1.0
        f += 0.28 * math.sin(n.x * 3.1 + seed) 
        f += 0.18 * math.sin(n.y * 4.4 + n.z * 2.0 + seed * 1.7)
        f += 0.12 * math.sin((n.x + n.z) * 7.5 + seed)
        ridge = abs(math.sin(n.x * 2.2 + n.y * 3.4 + seed))
        f += 0.16 * ridge
        v.co = n * f
        v.co.x *= scale[0]
        v.co.y *= scale[1]
        v.co.z *= scale[2]
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    # Literal displace modifier for a second octave, then decimate under budget.
    tex = bpy.data.textures.new(name + "_disp", "CLOUDS")
    tex.noise_scale = 0.55
    try:
        tex.noise_depth = 2
    except Exception:
        pass
    mod = obj.modifiers.new("Displace", "DISPLACE")
    mod.texture = tex
    mod.strength = 0.18 * longest
    mod.mid_level = 0.5
    view = bpy.context.view_layer
    view.objects.active = obj
    obj.select_set(True)
    bpy.ops.object.modifier_apply(modifier=mod.name)
    dec = obj.modifiers.new("Decimate", "DECIMATE")
    dec.decimate_type = "COLLAPSE"
    dec.ratio = 0.72
    bpy.ops.object.modifier_apply(modifier=dec.name)
    obj.select_set(False)
    me = obj.data
    # If still over the triangle budget, decimate again.
    tris = sum(max(1, len(p.vertices) - 2) for p in me.polygons)
    guard = 0
    while tris * 3 > 760 and guard < 3:
        view.objects.active = obj
        obj.select_set(True)
        dec = obj.modifiers.new("Decimate", "DECIMATE")
        dec.decimate_type = "COLLAPSE"
        dec.ratio = 0.8
        bpy.ops.object.modifier_apply(modifier=dec.name)
        obj.select_set(False)
        tris = sum(max(1, len(p.vertices) - 2) for p in me.polygons)
        guard += 1
    xs = [v.co.x for v in me.vertices]
    ys = [v.co.y for v in me.vertices]
    zs = [v.co.z for v in me.vertices]
    dx, dy, dz = max(xs) - min(xs), max(ys) - min(ys), max(zs) - min(zs)
    m = max(dx, dy, dz) or 1.0
    s = longest / m
    cx, cy = (max(xs) + min(xs)) * 0.5, (max(ys) + min(ys)) * 0.5
    z0 = min(zs)
    for v in me.vertices:
        v.co.x = (v.co.x - cx) * s
        v.co.y = (v.co.y - cy) * s
        v.co.z = (v.co.z - z0) * s
    # Keep a believable ground contact: don't let it float, don't bury the whole base.
    me.materials.append(get_mat("Rock"))
    for p in me.polygons:
        p.material_index = 0
        p.use_smooth = True
    # Sharp-ish rock: mark edges above 35 deg via a temp bmesh.
    bm = bmesh.new()
    bm.from_mesh(me)
    thr = math.radians(38.0)
    for f in bm.faces:
        f.smooth = True
    bm.normal_update()
    for e in bm.edges:
        if len(e.link_faces) == 2:
            e.smooth = e.calc_face_angle(0.0) < thr
        else:
            e.smooth = False
    bm.to_mesh(me)
    bm.free()
    me.update()
    return obj


def build_grass():
    b = Builder()
    w, h = 0.70, 0.90
    hw = w * 0.5
    sets = [
        [V(-hw, 0, 0), V(hw, 0, 0), V(hw, 0, h), V(-hw, 0, h)],
        [V(0, -hw, 0), V(0, hw, 0), V(0, hw, h), V(0, -hw, h)],
    ]
    for pts in sets:
        vs = [b.bm.verts.new(p) for p in pts]
        f = b.bm.faces.new(vs)
        f.material_index = M["Foliage"]
        vs2 = [b.bm.verts.new(p) for p in pts]
        f2 = b.bm.faces.new(list(reversed(vs2)))
        f2.material_index = M["Foliage"]
    obj = b.finish("SM_Grass", bevel=0.0, angle=10.0)
    me = obj.data
    if not me.uv_layers:
        me.uv_layers.new(name="UVMap")
    uv = me.uv_layers.active
    for poly in me.polygons:
        for li in poly.loop_indices:
            co = me.vertices[me.loops[li].vertex_index].co
            if abs(co.x) >= abs(co.y) - 1e-6:
                u = (co.x + hw) / w
            else:
                u = (co.y + hw) / w
            v = co.z / h
            uv.data[li].uv = (max(0.0, min(1.0, u)), max(0.0, min(1.0, v)))
    return obj


# ---------------------------------------------------------------------------
# Small props
# ---------------------------------------------------------------------------

def build_crate():
    b = Builder()
    # Outer 0.90 (Y) x 0.45 (X) x 0.40 (Z). Origin at ground center.
    b.box(-0.215, -0.44, 0.0, 0.215, 0.44, 0.37, "Wood")
    # Lid with a seam gap.
    b.box(-0.225, -0.45, 0.375, 0.225, 0.45, 0.40, "Wood")
    # Recessed side panels.
    b.box(-0.222, -0.32, 0.06, -0.215, 0.32, 0.30, "Wood")
    b.box(0.215, -0.32, 0.06, 0.222, 0.32, 0.30, "Wood")
    # Metal edge bands.
    b.box(-0.225, -0.45, 0.0, 0.225, -0.42, 0.40, "Metal")
    b.box(-0.225, 0.42, 0.0, 0.225, 0.45, 0.40, "Metal")
    b.box(-0.225, -0.45, 0.0, -0.20, 0.45, 0.40, "Metal")
    b.box(0.20, -0.45, 0.0, 0.225, 0.45, 0.40, "Metal")
    # Latches.
    b.box(-0.06, 0.44, 0.18, 0.06, 0.47, 0.28, "Metal")
    b.box(-0.04, -0.47, 0.20, 0.04, -0.44, 0.26, "Metal")
    obj = b.finish("SM_Crate", bevel=0.004, angle=55.0, min_len=0.12)
    me = obj.data
    xs = [v.co.x for v in me.vertices]
    ys = [v.co.y for v in me.vertices]
    zs = [v.co.z for v in me.vertices]
    sx = 0.45 / ((max(xs) - min(xs)) or 1)
    sy = 0.90 / ((max(ys) - min(ys)) or 1)
    sz = 0.40 / ((max(zs) - min(zs)) or 1)
    cx = (max(xs) + min(xs)) * 0.5
    cy = (max(ys) + min(ys)) * 0.5
    z0 = min(zs)
    for v in me.vertices:
        v.co.x = (v.co.x - cx) * sx
        v.co.y = (v.co.y - cy) * sy
        v.co.z = (v.co.z - z0) * sz
    me.update()
    return obj


def build_barrel():
    b = Builder()
    profile = [
        (0.00, 0.20),
        (0.015, 0.265),
        (0.04, 0.290),
        (0.07, 0.272),
        (0.11, 0.290),
        (0.15, 0.274),
        (0.44, 0.278),
        (0.70, 0.274),
        (0.76, 0.290),
        (0.80, 0.272),
        (0.85, 0.290),
        (0.865, 0.270),
        (0.88, 0.230),
    ]
    faces = b.spin(profile, 16, "Metal", axis="Z")
    b.orient_radial(faces, "Z")
    # Caps.
    top, bot = [], []
    # Build cap rings explicitly.
    for z, r, bucket in ((0.0, 0.20, bot), (0.88, 0.23, top)):
        ring = []
        for i in range(16):
            a = 2 * math.pi * i / 16
            ring.append(b.bm.verts.new(V(math.cos(a) * r, math.sin(a) * r, z)))
        bucket.extend(ring)
        b.fan_cap(ring, "Metal", center=V(0, 0, z), flip=(z < 0.1))
    # Bungs.
    b.cylinder(V(0.10, 0.0, 0.88), V(0.10, 0.0, 0.91), 0.028, 8, "Metal")
    b.cylinder(V(-0.08, 0.06, 0.88), V(-0.08, 0.06, 0.90), 0.018, 6, "Metal")
    obj = b.finish("SM_Barrel", bevel=0.0, angle=32.0)
    # Exact size.
    me = obj.data
    rad = max(math.hypot(v.co.x, v.co.y) for v in me.vertices) or 1
    zs = [v.co.z for v in me.vertices]
    srad = 0.29 / rad
    sz = 0.88 / ((max(zs) - min(zs)) or 1)
    z0 = min(zs)
    for v in me.vertices:
        v.co.x *= srad
        v.co.y *= srad
        v.co.z = (v.co.z - z0) * sz
    me.update()
    return obj


def build_sandbag():
    b = Builder()
    # Running-bond wall, 3 high, about two bags deep.
    def bag(cx, cy, cz, sx, sy, sz, yaw):
        pre = set(b.bm.faces)
        res = bmesh.ops.create_uvsphere(b.bm, u_segments=8, v_segments=6, radius=1.0)
        ca, sa = math.cos(yaw), math.sin(yaw)
        for v in res["verts"]:
            x, y, z = v.co.x * sx, v.co.y * sy, v.co.z * sz
            # Pinch the tied ends.
            pinch = 1.0 - 0.18 * (abs(x) / sx) ** 2
            z *= 0.85 + 0.15 * pinch
            xr = x * ca - y * sa
            yr = x * sa + y * ca
            v.co = V(xr + cx, yr + cy, z + cz)
        b._tag(b.new_faces_since(pre), "Cloth")

    # Bag ~0.52 x 0.30 x 0.22
    sx, sy, sz = 0.26, 0.15, 0.115
    layout = []
    xs = (-0.52, 0.0, 0.52)
    for layer, z in enumerate((0.115, 0.33, 0.545)):
        shift = 0.26 if layer == 1 else 0.0
        yshift = 0.04 * layer
        for x in xs:
            if layer == 2 and abs(x) > 0.4:
                continue
            for y, yaw in ((-0.16, 0.04), (0.16, -0.05)):
                if layer == 2 and y < 0:
                    continue
                layout.append((x + shift * 0.15, y + yshift, z, 0.08 * math.sin(x * 3 + y + layer)))
    for x, y, z, yaw in layout:
        bag(x, y, z, sx, sy, sz, yaw)
    obj = b.finish("SM_Sandbag", bevel=0.0, angle=30.0)
    me = obj.data
    xs = [v.co.x for v in me.vertices]
    zs = [v.co.z for v in me.vertices]
    dx = (max(xs) - min(xs)) or 1
    dz = (max(zs) - min(zs)) or 1
    sx = 1.60 / dx
    sz = 0.70 / dz
    cx = (max(xs) + min(xs)) * 0.5
    z0 = min(zs)
    cy = sum(v.co.y for v in me.vertices) / len(me.vertices)
    for v in me.vertices:
        v.co.x = (v.co.x - cx) * sx
        v.co.y = v.co.y - cy
        v.co.z = (v.co.z - z0) * sz
    me.update()
    return obj


def build_chute():
    b = Builder()
    segs = 16
    rings_n = 7
    skirt_r = 3.50
    rings = []
    for i in range(rings_n):
        t = i / (rings_n - 1)  # 0 apex, 1 skirt
        r = skirt_r * math.sin(t * math.pi * 0.5) ** 0.92
        z = 1.35 * math.cos(t * math.pi * 0.5)  # shallow, relative; shifted later
        ring = []
        for k in range(segs):
            a = 2 * math.pi * k / segs
            # Keep the skirt on a 7 m diameter; gores only pull inward.
            gore = 1.0 - 0.045 * (0.5 + 0.5 * math.cos(a * 8.0))
            rr = r * gore
            zz = z
            if i == rings_n - 1:
                # Scallop between the 8 suspension points.
                zz -= 0.28 * (0.5 - 0.5 * math.cos(a * 8.0))
            ring.append(V(math.cos(a) * rr, math.sin(a) * rr, zz))
        rings.append(ring)
    faces = b.loft(rings, "Cloth", cap0=True, cap1=False)
    try:
        bmesh.ops.solidify(b.bm, geom=faces, thickness=0.02)
        for f in b.bm.faces:
            f.material_index = M["Cloth"]
    except Exception as exc:
        print("chute solidify", exc)
    # Move canopy so its centroid is at z=6.5 (lines meet 6.5 m below that).
    verts = list(b.bm.verts)
    if verts:
        cz = sum(v.co.z for v in verts) / len(verts)
        shift = 6.5 - cz
        for v in verts:
            v.co.z += shift
    # Eight lines from the high points of the skirt (every other vertex of the outer ring).
    # Recompute skirt highs from the current mesh: vertices near max radius.
    skirt_verts = sorted(b.bm.verts, key=lambda v: math.hypot(v.co.x, v.co.y), reverse=True)
    # Pick 8 well-spaced attachment points.
    attachments = []
    used = []
    for v in skirt_verts:
        ang = math.atan2(v.co.y, v.co.x)
        if all(abs((ang - a + math.pi) % (2 * math.pi) - math.pi) > 0.35 for a in used):
            # Prefer higher scallop peaks.
            attachments.append(v.co.copy())
            used.append(ang)
        if len(attachments) == 8:
            break
    for p in attachments:
        b.cylinder(p, V(0, 0, 0.0), 0.012, 3, "Cloth", caps=False)
    # Small harness gathered at the origin.
    b.cone(V(0, 0, 0.08), V(0, 0, 0.0), 0.05, 0.01, 6, "Cloth", caps=True)
    obj = b.finish("SM_Chute", bevel=0.0, angle=40.0)
    me = obj.data
    rad = max(math.hypot(v.co.x, v.co.y) for v in me.vertices) or 1.0
    s = 3.5 / rad
    for v in me.vertices:
        v.co.x *= s
        v.co.y *= s
        if v.co.z < 0.0:
            v.co.z = 0.0
    me.update()
    return obj


# ---------------------------------------------------------------------------
# Render + verify
# ---------------------------------------------------------------------------

def render_asset(obj, path, az=38.0, el=16.0, ground_z=None):
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x = 1280
    scene.render.resolution_y = 960
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.filepath = str(path)
    scene.render.film_transparent = False
    if hasattr(scene.eevee, "taa_render_samples"):
        scene.eevee.taa_render_samples = 48
    if hasattr(scene.eevee, "use_shadows"):
        scene.eevee.use_shadows = True

    world = scene.world
    if world is None:
        world = bpy.data.worlds.new("PreviewWorld")
        scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs[0].default_value = (0.62, 0.64, 0.66, 1.0)
        bg.inputs[1].default_value = 0.85

    bb = bounds(obj)
    if ground_z is None:
        ground_z = bb[4]
    center = V((bb[0] + bb[1]) * 0.5, (bb[2] + bb[3]) * 0.5, (bb[4] + bb[5]) * 0.5)
    extent = max(bb[1] - bb[0], bb[3] - bb[2], bb[5] - bb[4], 0.5)
    fov = 2.0 * math.atan(18.0 / 50.0)
    dist = (extent * 0.82) / math.tan(fov * 0.5)

    cam_data = bpy.data.cameras.new("PreviewCam")
    cam_data.lens = 50
    cam_data.clip_start = 0.05
    cam_data.clip_end = 300.0
    cam = bpy.data.objects.new("PreviewCam", cam_data)
    bpy.context.collection.objects.link(cam)
    azr, elr = math.radians(az), math.radians(el)
    cam.location = center + V(
        math.sin(azr) * math.cos(elr) * dist,
        math.cos(azr) * math.cos(elr) * dist,
        math.sin(elr) * dist,
    )
    cam.rotation_euler = (center - cam.location).to_track_quat("-Z", "Y").to_euler()
    scene.camera = cam

    sun_data = bpy.data.lights.new("PreviewSun", "SUN")
    sun_data.energy = 3.2
    sun_data.angle = math.radians(0.8)
    sun = bpy.data.objects.new("PreviewSun", sun_data)
    bpy.context.collection.objects.link(sun)
    sun_pos = center + V(5.0, 7.0, 6.0)
    sun.rotation_euler = (center - sun_pos).to_track_quat("-Z", "Y").to_euler()

    fill_data = bpy.data.lights.new("PreviewFill", "AREA")
    fill_data.energy = 400
    fill_data.size = 6
    fill = bpy.data.objects.new("PreviewFill", fill_data)
    bpy.context.collection.objects.link(fill)
    fill.location = center + V(-4.0, -2.0, 3.0)
    fill.rotation_euler = (center - fill.location).to_track_quat("-Z", "Y").to_euler()

    bpy.ops.mesh.primitive_plane_add(size=80, location=(center.x, center.y, ground_z - 0.001))
    ground = bpy.context.active_object
    gmat = bpy.data.materials.new("PreviewGround")
    gmat.use_nodes = True
    gmat.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.42, 0.43, 0.44, 1)
    gmat.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.9
    ground.data.materials.append(gmat)

    for o in scene.objects:
        if o.type == "MESH":
            o.hide_render = o not in (obj, ground)
    bpy.ops.render.render(write_still=True)
    print("rendered", path, path.stat().st_size if path.exists() else 0)


def verify():
    print("--- verify ---")
    missing = []
    for name in BUDGET:
        path = OUT / f"{name}.acmesh"
        if not path.exists() or path.stat().st_size <= 1024:
            missing.append(name)
            print("MISSING", name)
            continue
        data = path.read_bytes()
        assert data[:8] == b"ACMESH01"
        _v, vc, ic, sc, bc = struct.unpack_from("<IIIII", data, 8)
        status = "OK" if vc <= BUDGET[name] else "BUDGET"
        print(f"{status} {name}.acmesh verts={vc} bytes={path.stat().st_size}")
    if missing:
        raise SystemExit("missing " + ",".join(missing))


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    OUT.mkdir(parents=True, exist_ok=True)
    PRE.mkdir(parents=True, exist_ok=True)
    QA.mkdir(parents=True, exist_ok=True)
    scene = bpy.context.scene
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.scale_length = 1.0

    built = {}
    steps = [
        ("SM_Wheel", build_wheel),
        ("SM_Truck", build_truck),
        ("SM_Boat", build_boat),
        ("SM_Heli", build_heli),
        ("SM_Rotor", build_rotor),
        ("SM_TailRotor", build_tail_rotor),
        ("SM_Prop", build_prop),
        ("SM_Plane", build_plane),
        ("SM_Pine", build_pine),
        ("SM_Broadleaf", build_broadleaf),
        ("SM_Palm", build_palm),
        ("SM_Bush", build_bush),
        ("SM_Rock_A", lambda: build_rock("SM_Rock_A", 2.2, 1.7, (1.15, 0.82, 0.62))),
        ("SM_Rock_B", lambda: build_rock("SM_Rock_B", 3.5, 4.2, (1.05, 0.78, 0.62))),
        ("SM_Grass", build_grass),
        ("SM_Crate", build_crate),
        ("SM_Barrel", build_barrel),
        ("SM_Sandbag", build_sandbag),
        ("SM_Chute", build_chute),
    ]
    for name, fn in steps:
        try:
            obj = fn()
            obj.name = name
            built[name] = obj
            export_named(name, obj)
        except Exception:
            print("FAILED", name)
            traceback.print_exc()

    try:
        if "SM_Truck" in built:
            render_asset(built["SM_Truck"], PRE / "truck.png", az=42, el=14, ground_z=0.0)
        if "SM_Heli" in built:
            render_asset(built["SM_Heli"], PRE / "heli.png", az=40, el=12, ground_z=None)
        if "SM_Boat" in built:
            render_asset(built["SM_Boat"], QA / "boat.png", az=40, el=16, ground_z=0.0)
        if "SM_Plane" in built:
            render_asset(built["SM_Plane"], QA / "plane.png", az=36, el=12, ground_z=None)
            render_asset(built["SM_Plane"], QA / "plane_rear.png", az=200, el=8, ground_z=None)
            render_asset(built["SM_Plane"], QA / "plane_side.png", az=92, el=4, ground_z=None)
    except Exception:
        print("RENDER FAILED")
        traceback.print_exc()

    verify()


if __name__ == "__main__":
    main()

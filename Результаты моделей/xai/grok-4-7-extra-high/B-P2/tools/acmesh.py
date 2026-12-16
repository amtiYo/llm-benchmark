"""Ashen Coast mesh and animation interchange.

Files are little-endian and already converted into Unreal units:
centimetres, Z up, X forward, Y right (left-handed).

ACMESH01
    char   magic[8] = b"ACMESH01"
    u32    version = 1
    u32    vert_count
    u32    index_count
    u32    section_count
    u32    bone_count
    Vert   verts[vert_count]
    u32    indices[index_count]
    Section sections[section_count]
    Bone   bones[bone_count]

    Vert = f32 pos[3], f32 nrm[3], f32 uv[2], u8 rgba[4], u8 joints[4], u8 weights[4]
    Section = char name[32], u32 first_index, u32 index_count
    Bone = char name[32], i32 parent, f32 rest_pos[3], f32 rest_quat[4]  # quat xyzw, parent-local

ACANIM01
    char   magic[8] = b"ACANIM01"
    u32    version = 1
    char   name[32]
    u32    bone_count
    u32    frame_count
    f32    fps
    char   bone_names[bone_count][32]
    Key    keys[frame_count * bone_count]   # bone index changes fastest

    Key = f32 pos[3], f32 quat[4]  # parent-local, xyzw

Blender is Z-up and right-handed (X right, Y forward). Unreal is Z-up and
left-handed (X forward, Y right). Points map as (x, y, z) -> (y, x, z) * 100,
which mirrors handedness. Triangle winding is swapped to keep normals outward.
Local bone rotations are conjugated by that same axis swap.
"""

from __future__ import annotations

import math
import struct
from pathlib import Path

MAGIC_MESH = b"ACMESH01"
MAGIC_ANIM = b"ACANIM01"

# Blender (x right, y forward, z up) -> UE (x forward, y right, z up)
def _swap(x, y, z):
    return (y, x, z)


def _quat_normalize(x, y, z, w):
    n = math.sqrt(x * x + y * y + z * z + w * w) or 1.0
    return (x / n, y / n, z / n, w / n)


def _mat3_to_quat(m):
    """m is a 3x3 row-major rotation. Returns xyzw."""
    t = m[0][0] + m[1][1] + m[2][2]
    if t > 0.0:
        s = math.sqrt(t + 1.0) * 2.0
        w = 0.25 * s
        x = (m[2][1] - m[1][2]) / s
        y = (m[0][2] - m[2][0]) / s
        z = (m[1][0] - m[0][1]) / s
    elif m[0][0] > m[1][1] and m[0][0] > m[2][2]:
        s = math.sqrt(1.0 + m[0][0] - m[1][1] - m[2][2]) * 2.0
        w = (m[2][1] - m[1][2]) / s
        x = 0.25 * s
        y = (m[0][1] + m[1][0]) / s
        z = (m[0][2] + m[2][0]) / s
    elif m[1][1] > m[2][2]:
        s = math.sqrt(1.0 + m[1][1] - m[0][0] - m[2][2]) * 2.0
        w = (m[0][2] - m[2][0]) / s
        x = (m[0][1] + m[1][0]) / s
        y = 0.25 * s
        z = (m[1][2] + m[2][1]) / s
    else:
        s = math.sqrt(1.0 + m[2][2] - m[0][0] - m[1][1]) * 2.0
        w = (m[1][0] - m[0][1]) / s
        x = (m[0][2] + m[2][0]) / s
        y = (m[1][2] + m[2][1]) / s
        z = 0.25 * s
    return _quat_normalize(x, y, z, w)


def convert_point(x, y, z):
    sx, sy, sz = _swap(x, y, z)
    return (sx * 100.0, sy * 100.0, sz * 100.0)


def convert_dir(x, y, z):
    return _swap(x, y, z)


def _mat_to_lists(m):
    """Blender Matrix 4x4 -> rows of 3x3 and translation xyz (column convention)."""
    r = [[m[i][j] for j in range(3)] for i in range(3)]
    t = (m[0][3], m[1][3], m[2][3])
    return r, t


def convert_local_matrix(m):
    """Parent-local Blender matrix -> UE (pos cm, quat xyzw)."""
    r, t = _mat_to_lists(m)
    # Conjugate rotation by the axis swap C, where C = C^-1 = swap XY.
    # R_ue = C * R_bl * C. With column vectors, (C R C)[i][j] = R[c(j)][c(i)]? 
    # C swaps basis 0 and 1. (C R C)_{ij} = R_{c(i) c(j)} with C=C^-1 and C row-swap.
    c = (1, 0, 2)
    rue = [[r[c[i]][c[j]] for j in range(3)] for i in range(3)]
    # Remove scale/skew by Gram-Schmidt so the quaternion stays valid.
    x = rue[0][:]
    y = rue[1][:]
    z = rue[2][:]

    def nrm(v):
        l = math.sqrt(sum(a * a for a in v)) or 1.0
        return [a / l for a in v]

    def cross(a, b):
        return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]

    def dot(a, b):
        return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]

    x = nrm(x)
    y = [y[i] - x[i] * dot(y, x) for i in range(3)]
    y = nrm(y)
    z = cross(x, y)
    # Columns of the rotation we want are the basis images. Our rue was row-constructed
    # from Blender's column-vector matrix, so rows currently are the transformed basis
    # if we indexed Blender as m[row][col] with translation in column 3.
    # Rebuild a proper rotation matrix whose columns are x, y, z.
    rot = ((x[0], y[0], z[0]), (x[1], y[1], z[1]), (x[2], y[2], z[2]))
    q = _mat3_to_quat(rot)
    tp = convert_point(t[0], t[1], t[2])
    return tp, q


def _name32(name: str) -> bytes:
    raw = name.encode("utf-8")[:31]
    return raw + b"\x00" * (32 - len(raw))


def write_mesh(path, verts, indices, sections, bones=None):
    """verts: iterable of (px,py,pz, nx,ny,nz, u,v, r,g,b,a, j0,j1,j2,j3, w0,w1,w2,w3)
    indices: triangle list (already wound for UE)
    sections: list of (name, first_index, index_count)
    bones: list of (name, parent_int, rest_pos[3], rest_quat[4]) or None
    """
    bones = bones or []
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("wb") as f:
        f.write(MAGIC_MESH)
        f.write(struct.pack("<IIIII", 1, len(verts), len(indices), len(sections), len(bones)))
        for v in verts:
            f.write(struct.pack("<8f", *v[:8]))
            rgba = [int(max(0, min(255, c))) for c in v[8:12]]
            joints = [int(c) & 255 for c in v[12:16]]
            weights = [int(c) & 255 for c in v[16:20]]
            f.write(struct.pack("<4B4B4B", *rgba, *joints, *weights))
        f.write(struct.pack("<" + "I" * len(indices), *indices))
        for name, first, count in sections:
            f.write(_name32(name))
            f.write(struct.pack("<II", int(first), int(count)))
        for name, parent, pos, quat in bones:
            f.write(_name32(name))
            f.write(struct.pack("<i", int(parent)))
            f.write(struct.pack("<3f", *pos))
            f.write(struct.pack("<4f", *quat))


def write_anim(path, name, bone_names, fps, keys):
    """keys: list over frames of list over bones of (pos[3], quat[4])."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    frames = len(keys)
    bones = len(bone_names)
    with path.open("wb") as f:
        f.write(MAGIC_ANIM)
        f.write(struct.pack("<I", 1))
        f.write(_name32(name))
        f.write(struct.pack("<IIf", bones, frames, float(fps)))
        for n in bone_names:
            f.write(_name32(n))
        for frame in keys:
            if len(frame) != bones:
                raise ValueError("frame bone count mismatch")
            for pos, quat in frame:
                f.write(struct.pack("<3f4f", pos[0], pos[1], pos[2], quat[0], quat[1], quat[2], quat[3]))


def assign_action(obj, action):
    if obj.animation_data is None:
        obj.animation_data_create()
    obj.animation_data.action = action
    ad = obj.animation_data
    slots = getattr(action, "slots", None)
    if slots and len(slots) > 0 and hasattr(ad, "action_slot"):
        try:
            ad.action_slot = slots[0]
        except Exception:
            pass


def _active(obj):
    import bpy
    view = bpy.context.view_layer
    for o in list(view.objects):
        try:
            o.select_set(False)
        except Exception:
            pass
    view.objects.active = obj
    obj.select_set(True)


def ensure_uv(obj, cube_size):
    import bpy
    mesh = obj.data
    if getattr(mesh, "uv_layers", None) and mesh.uv_layers.active is not None and len(mesh.uv_layers) > 0:
        return
    try:
        _active(obj)
        bpy.ops.object.mode_set(mode="EDIT")
        bpy.ops.mesh.select_all(action="SELECT")
        bpy.ops.uv.cube_project(cube_size=max(0.05, float(cube_size)), correct_aspect=True, clip_to_bounds=False, scale_to_bounds=False)
        bpy.ops.object.mode_set(mode="OBJECT")
    except Exception:
        try:
            bpy.ops.object.mode_set(mode="OBJECT")
        except Exception:
            pass
        if not mesh.uv_layers:
            mesh.uv_layers.new(name="UVMap")
        uv = mesh.uv_layers.active
        scale = 1.0 / max(0.05, float(cube_size))
        for loop in mesh.loops:
            co = mesh.vertices[loop.vertex_index].co
            uv.data[loop.index].uv = (co.x * scale, co.y * scale)


def _evaluated_mesh(obj):
    import bpy
    deps = bpy.context.evaluated_depsgraph_get()
    eval_obj = obj.evaluated_get(deps)
    return bpy.data.meshes.new_from_object(eval_obj, preserve_all_data_layers=True, depsgraph=deps)


def _section_name(mesh, mat_index):
    if mat_index < 0 or mat_index >= len(mesh.materials) or mesh.materials[mat_index] is None:
        return "Metal"
    return mesh.materials[mat_index].name.split(".")[0][:31]


def export_objects(path, objects, cube_size=1.0):
    """Export one or more mesh objects (modifiers applied) into a single static ACMESH."""
    import bpy
    if not isinstance(objects, (list, tuple)):
        objects = [objects]
    verts = []
    indices = []
    # group triangles by material name while preserving order of first appearance
    buckets = {}
    order = []
    for obj in objects:
        if obj.type != "MESH":
            continue
        ensure_uv(obj, cube_size)
        mesh = _evaluated_mesh(obj)
        try:
            mesh.calc_loop_triangles()
            uv_layer = mesh.uv_layers.active
            for tri in mesh.loop_triangles:
                name = _section_name(mesh, tri.material_index)
                if name not in buckets:
                    buckets[name] = []
                    order.append(name)
                tri_indices = []
                for loop_index in tri.loops:
                    loop = mesh.loops[loop_index]
                    vi = loop.vertex_index
                    co = mesh.vertices[vi].co
                    n = loop.normal
                    if n.length < 1e-8:
                        n = tri.normal
                    uv = uv_layer.data[loop_index].uv if uv_layer else (0.0, 0.0)
                    px, py, pz = convert_point(co.x, co.y, co.z)
                    nx, ny, nz = convert_dir(n.x, n.y, n.z)
                    ln = math.sqrt(nx * nx + ny * ny + nz * nz) or 1.0
                    idx = len(verts)
                    verts.append((px, py, pz, nx / ln, ny / ln, nz / ln, float(uv[0]), float(uv[1]),
                                  255, 255, 255, 255, 0, 0, 0, 0, 255, 0, 0, 0))
                    tri_indices.append(idx)
                # swap winding for the handedness mirror
                buckets[name].append((tri_indices[0], tri_indices[2], tri_indices[1]))
        finally:
            bpy.data.meshes.remove(mesh)
    sections = []
    for name in order:
        first = len(indices)
        for a, b, c in buckets[name]:
            indices.extend((a, b, c))
        sections.append((name, first, len(indices) - first))
    if not verts:
        raise RuntimeError(f"no vertices for {path}")
    write_mesh(path, verts, indices, sections, None)
    return len(verts), len(indices)


def _topo_bones(armature):
    bones = list(armature.data.bones)
    ordered = []
    pending = set(bones)
    guard = 0
    while pending and guard < 10000:
        guard += 1
        progressed = False
        for b in list(pending):
            if b.parent is None or b.parent not in pending:
                ordered.append(b)
                pending.remove(b)
                progressed = True
        if not progressed:
            ordered.extend(pending)
            break
    return ordered


def _weights_for_vertex(mesh_obj, vertex, bone_index):
    pairs = []
    for g in vertex.groups:
        name = mesh_obj.vertex_groups[g.group].name
        if name in bone_index and g.weight > 0.001:
            pairs.append((bone_index[name], g.weight))
    pairs.sort(key=lambda p: p[1], reverse=True)
    pairs = pairs[:4]
    s = sum(w for _, w in pairs) or 1.0
    joints = [0, 0, 0, 0]
    weights = [0, 0, 0, 0]
    for i, (j, w) in enumerate(pairs):
        joints[i] = j
        weights[i] = int(round(255.0 * (w / s)))
    # fix rounding to 255
    drift = 255 - sum(weights)
    if pairs:
        weights[0] = max(0, min(255, weights[0] + drift))
    else:
        weights[0] = 255
    return joints, weights


def export_skinned(path, mesh_obj, armature_obj):
    import bpy
    bones = _topo_bones(armature_obj)
    bone_index = {b.name: i for i, b in enumerate(bones)}
    # Rest-pose local transforms
    bone_out = []
    for b in bones:
        if b.parent is None:
            local = b.matrix_local.copy()
        else:
            local = b.parent.matrix_local.inverted() @ b.matrix_local
        pos, quat = convert_local_matrix(local)
        bone_out.append((b.name, -1 if b.parent is None else bone_index[b.parent.name], pos, quat))

    ensure_uv(mesh_obj, 0.5)
    # Bind pose vertices live on the original mesh (do not apply the armature).
    mesh = mesh_obj.data
    mesh.calc_loop_triangles()
    uv_layer = mesh.uv_layers.active
    verts = []
    indices = []
    buckets = {}
    order = []
    for tri in mesh.loop_triangles:
        name = _section_name(mesh, tri.material_index)
        if name not in buckets:
            buckets[name] = []
            order.append(name)
        tri_indices = []
        for loop_index in tri.loops:
            loop = mesh.loops[loop_index]
            vi = loop.vertex_index
            vtx = mesh.vertices[vi]
            co = vtx.co
            n = loop.normal
            if n.length < 1e-8:
                n = tri.normal
            uv = uv_layer.data[loop_index].uv if uv_layer else (0.0, 0.0)
            px, py, pz = convert_point(co.x, co.y, co.z)
            nx, ny, nz = convert_dir(n.x, n.y, n.z)
            ln = math.sqrt(nx * nx + ny * ny + nz * nz) or 1.0
            joints, weights = _weights_for_vertex(mesh_obj, vtx, bone_index)
            idx = len(verts)
            verts.append((px, py, pz, nx / ln, ny / ln, nz / ln, float(uv[0]), float(uv[1]),
                          255, 255, 255, 255, *joints, *weights))
            tri_indices.append(idx)
        buckets[name].append((tri_indices[0], tri_indices[2], tri_indices[1]))
    sections = []
    for name in order:
        first = len(indices)
        for a, b, c in buckets[name]:
            indices.extend((a, b, c))
        sections.append((name, first, len(indices) - first))
    write_mesh(path, verts, indices, sections, bone_out)
    return len(verts), len(bones)


def export_action(path, armature_obj, action_name, frame_start, frame_end, fps=30, inplace=True):
    import bpy
    action = bpy.data.actions[action_name]
    assign_action(armature_obj, action)
    bones = _topo_bones(armature_obj)
    names = [b.name for b in bones]
    scene = bpy.context.scene
    scene.render.fps = int(fps)
    keys = []
    rest_root = None
    for frame in range(int(frame_start), int(frame_end) + 1):
        scene.frame_set(frame)
        bpy.context.view_layer.update()
        frame_keys = []
        for pb in [armature_obj.pose.bones[n] for n in names]:
            if pb.parent is None:
                local = pb.matrix.copy()
            else:
                local = pb.parent.matrix.inverted() @ pb.matrix
            pos, quat = convert_local_matrix(local)
            if pb.parent is None:
                if rest_root is None:
                    if pb.bone.parent is None:
                        rlocal = pb.bone.matrix_local.copy()
                    else:
                        rlocal = pb.bone.parent.matrix_local.inverted() @ pb.bone.matrix_local
                    rest_root, _ = convert_local_matrix(rlocal)
                if inplace:
                    pos = (rest_root[0], rest_root[1], pos[2])
            frame_keys.append((pos, quat))
        keys.append(frame_keys)
    write_anim(path, action_name, names, fps, keys)
    return len(keys), len(names)

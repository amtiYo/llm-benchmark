"""Offline look development for the SKYLINE multipart assembly."""

import math
import struct
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix, Vector

root = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(root / "Tools" / "Fleet"))
import skyline_stage as poses

folder = root / "Saved" / "Tests" / "Fleet"
art = root / "Content" / "Forge"
args = sys.argv[sys.argv.index("--") + 1 :]
if not args:
    args = ["ride"]
glass = "glass" in args
if glass:
    args.remove("glass")
view = args[0]
width = int(args[1]) if len(args) > 1 else 1200
samples = int(args[2]) if len(args) > 2 else 4
detail = int(args[3]) if len(args) > 3 else 0
on_platform = view in (
    "terminal",
    "entry",
    "drive",
    "ramp",
    "stairs",
    "ticket",
    "berth",
    "queue",
    "doors",
    "board",
    "plaza",
    "dock",
    "base",
    "machine",
    "crown",
    "pass",
    "open",
    "portal",
)
rider = view in ("ride", "below", "seat", "side", "reverse", "board", "twilight", "indicator", "ceiling", "edge")
opening = float(args[4]) if len(args) > 4 else (1.0 if on_platform else 0.0)
slope = float(args[5]) if len(args) > 5 else (0.0 if on_platform else 9.0)
swing = float(args[6]) if len(args) > 6 else (-3.9 if view == "sway" else 0.0)
sway = float(args[7]) if len(args) > 7 else (4.22 if view == "sway" else 0.0)
perspective = {
    "ride": (0.0, -7.0, 102.0),
    "below": (7.0, -76.0, 94.0),
    "side": (90.0, -11.0, 92.0),
    "seat": (17.0, -28.0, 83.0),
    "reverse": (180.0, -8.0, 102.0),
    "twilight": (-8.0, -10.0, 103.0),
    "board": (0.0, -8.0, 102.0),
    "indicator": (0.0, 18.0, 61.0),
    "ceiling": (12.0, 69.0, 104.0),
    "edge": (-44.0, -24.0, 91.0),
}
series = {
    "car": ((6.171, 6.753, 2.52), (-0.115, 0.0, 1.481), 50.0),
    "left": ((-0.231, -6.458, 1.526), (0.0, 0.0, 1.35), 55.0),
    "nose": ((6.915, -0.071, 1.361), (0.0, 0.0, 1.311), 48.0),
    "high": ((5.68, -7.12, 6.921), (0.0, 0.0, 2.154), 58.0),
    "lift": ((10.18, -11.84, 3.719), (0.0, 0.0, 3.778), 61.0),
    "sway": ((10.42, 12.722, -0.019), (0.0, 0.0, 3.734), 56.0),
    "grip": ((2.44, -3.891, 7.621), (0.0, 0.0, 7.226), 53.0),
    "yoke": ((-5.1, 6.871, 6.73), (0.0, 0.0, 5.042), 53.0),
    "terminal": ((-20.33, 24.73, 7.343), (-1.134, 0.0, 5.98), 59.0),
    "entry": ((-26.815, -0.74, 3.44), (-1.68, 0.0, 6.33), 65.0),
    "drive": ((-9.898, -7.671, 8.478), (-4.78, -2.671, 8.34), 61.0),
    "ramp": ((-11.442, 0.059, 1.63), (-0.125, 0.0, 4.132), 92.0),
    "stairs": ((-8.129, 5.33, 2.723), (1.51, 5.23, 4.473), 97.0),
    "ticket": ((-2.842, 0.066, 4.0), (0.12, 0.154, 3.723), 94.0),
    "berth": ((15.58, -21.721, 3.371), (-1.978, 0.0, 5.776), 62.0),
    "queue": ((-4.191, 0.255, 4.041), (0.0, 2.486, 3.847), 91.0),
    "doors": ((-0.148, 0.0, 3.97), (0.0, 2.84, 3.721), 94.0),
    "plaza": ((-15.876, -19.142, 14.971), (-1.778, 0.38, 5.244), 61.0),
    "dock": ((9.911, 12.422, 3.21), (-0.893, 2.641, 3.904), 49.0),
    "base": ((6.776, -2.944, 1.621), (-2.521, -2.911, 1.8), 89.0),
    "machine": ((1.732, 1.578, 5.25), (-4.734, 2.941, 8.098), 67.0),
    "crown": ((11.79, -13.02, 19.718), (-2.211, 0.0, 7.74), 79.0),
    "pass": ((15.1, 7.556, 5.701), (-2.21, 0.442, 6.009), 76.0),
    "open": ((11.217, -7.431, 2.743), (-1.45, -1.81, 4.91), 76.0),
    "portal": ((0.1, -0.078, 3.968), (-1.67, -2.7, 3.715), 100.0),
}
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = "CYCLES"
sc.cycles.samples = samples
sc.cycles.use_denoising = True
sc.cycles.max_bounces = 3
sc.cycles.diffuse_bounces = 1
sc.cycles.glossy_bounces = 2
sc.cycles.transparent_max_bounces = 16
sc.render.resolution_x = width
sc.render.resolution_y = round(width * 9 / 16)
sc.render.resolution_percentage = 100
tag = "skyline" + (f"_lod{detail}" if detail else "")
sc.render.filepath = str(folder / f"{tag}_{view}.jpg")
sc.render.image_settings.file_format = "JPEG"
sc.render.image_settings.quality = 95
sc.view_settings.view_transform = "AgX"
sc.view_settings.look = "AgX - Medium High Contrast"
world = sc.world = bpy.data.worlds.new("Offshore air")
world.use_nodes = True
sky = world.node_tree.nodes
wire = world.node_tree.links
bg = sky.get("Background")
bg.inputs["Strength"].default_value = 0.172 if view == "twilight" else 0.862
# Sky and oceanal bounce give different reflections above and below the water horizon.
coords = sky.new("ShaderNodeTexCoord")
split = sky.new("ShaderNodeSeparateXYZ")
wire.new(coords.outputs["Normal"], split.inputs[0])
map_range = sky.new("ShaderNodeMapRange")
map_range.inputs["From Min"].default_value = -1.0
map_range.inputs["From Max"].default_value = 1.0
wire.new(split.outputs[2], map_range.inputs[0])
gradient = sky.new("ShaderNodeValToRGB")
ramp = gradient.color_ramp
ramp.elements[0].color = (0.173, 0.392, 0.721, 1.0)
ramp.elements[1].color = (0.249, 0.385, 0.414, 1.0)
for pos, c in (
    (0.388, (0.516, 0.759, 0.95, 1.0)),
    (0.498, (0.975, 0.957, 0.873, 1.0)),
    (0.524, (0.413, 0.612, 0.612, 1.0)),
):
    ramp.elements.new(pos).color = c
wire.new(map_range.outputs[0], gradient.inputs[0])
wire.new(gradient.outputs[0], bg.inputs["Color"])


def material(name, mesh, a):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nd = mat.node_tree.nodes
    ln = mat.node_tree.links
    bs = nd.get("Principled BSDF")
    if name == "skyline_glass":
        bs.inputs["Alpha"].default_value = 0.086
        bs.inputs["Base Color"].default_value = (0.24, 0.49, 0.59, 1.0)
        bs.inputs["Roughness"].default_value = 0.11
        return mat
    rgb = np.clip(a["c"] / 255.0, 0.0, 1.0) ** 2.2
    for channel, tint, targets in (
        ("Tint", rgb, ["Base Color", "Emission Color"]),
        ("Roughness", a["d"][:, 8], ["Roughness"]),
        ("Metal", a["d"][:, 9], ["Metallic"]),
        ("Lamp", a["d"][:, 10], ["Emission Strength"]),
    ):
        if tint.ndim == 1:
            tint = np.tile(tint[:, None], (1, 4))
        attr = mesh.color_attributes.new(name=channel, type="FLOAT_COLOR", domain="POINT")
        attr.data.foreach_set("color", np.ascontiguousarray(tint, "f").ravel())
        node = nd.new("ShaderNodeVertexColor")
        node.layer_name = channel
        for target in targets:
            ln.new(node.outputs["Color"], bs.inputs[target])
    return mat


cache = {}


def load(name):
    if name in cache:
        return cache[name]
    filename = "fleet_" + name + ".rip"
    src = folder / filename if (folder / filename).exists() else art / filename
    with src.open("rb") as f:
        _, nv, nf = struct.unpack("<4sII", f.read(12))
        a = np.frombuffer(f.read(nv * 52), dtype=[("d", "<12f"), ("c", "4u1")])
        fs = np.frombuffer(f.read(nf * 12), dtype="<i4").reshape(-1, 3)
    v = a["d"][:, :3] * np.array([1, -1, 1])
    n = a["d"][:, 3:6] * np.array([1, -1, 1])
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(v.tolist(), [], fs[:, ::-1].tolist())
    mesh.update()
    mesh.polygons.foreach_set("use_smooth", np.ones(nf, dtype=bool))
    mesh.normals_split_custom_set_from_vertices(n.tolist())
    mesh.materials.append(material(name, mesh, a))
    cache[name] = mesh
    return mesh


def cv(p):
    return Vector((p[0], -p[1], p[2]))


def sun(direction, power, color, size):
    bpy.ops.object.light_add(type="SUN", location=(0, 0, 124))
    lamp = bpy.context.object
    lamp.data.energy = power
    lamp.data.color = color
    lamp.data.angle = size
    lamp.rotation_euler = cv(direction).to_track_quat("-Z", "Y").to_euler()


def lamp(point, power, c, r):
    bpy.ops.object.light_add(type="POINT", location=cv(point))
    src = bpy.context.object.data
    src.energy = power
    src.color = c
    src.shadow_soft_size = r


def ground_material(obj, color, roughness):
    m = bpy.data.materials.new("Ground")
    m.use_nodes = True
    shader = m.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Base Color"].default_value = color
    shader.inputs["Roughness"].default_value = roughness
    obj.data.materials.append(m)


def sea_plane():
    bpy.ops.mesh.primitive_plane_add(size=3500, location=cv((0, 0, -72.0)))
    ocean = bpy.context.object
    m = bpy.data.materials.new("Ocean")
    m.use_nodes = True
    n = m.node_tree.nodes
    bs = n.get("Principled BSDF")
    bs.inputs["Base Color"].default_value = (0.02, 0.19, 0.216, 1)
    bs.inputs["Roughness"].default_value = 0.22
    noise = n.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 1.77
    noise.inputs["Detail"].default_value = 3.0
    bump = n.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.61
    bump.inputs["Distance"].default_value = 0.045
    coords = n.new("ShaderNodeTexCoord")
    m.node_tree.links.new(coords.outputs["Object"], noise.inputs["Vector"])
    m.node_tree.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    m.node_tree.links.new(bump.outputs["Normal"], bs.inputs["Normal"])
    ocean.data.materials.append(m)


def render_part(part, pose):
    level = detail
    obj = bpy.data.objects.new(part, load(poses.name_at(part, level)))
    sc.collection.objects.link(obj)
    flip = np.diag([1.0, -1.0, 1.0, 1.0])
    obj.matrix_world = Matrix(flip @ pose @ flip)


def wire(start, end):
    a, b = cv(start), cv(end)
    d = b - a
    bpy.ops.mesh.primitive_cylinder_add(vertices=10, radius=0.046, depth=d.length, location=(a + b) * 0.5)
    obj = bpy.context.object
    obj.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
    ground_material(obj, (0.084, 0.092, 0.084, 1.0), 0.61)


def landscape():
    sea_plane()
    for x, y, z, rx, ry, rz in (
        (253, 41, -96, 158, 179, 161),
        (341, -116, -105, 184, 147, 127),
        (-129, -91, -96, 143, 147, 112),
        (63, -78, -94, 32, 49, 41),
        (-34, 29, -91, 45, 33, 26),
        (0.0, -7.0, -76.0, 12.0, 16.0, 6.0),
    ):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=1.0, location=cv((x, y, z)))
        obj = bpy.context.object
        for v in obj.data.vertices:
            p, q, r = v.co
            v.co *= 1.0 + 0.11 * math.sin(11.0 * p + 7.13 * r) * math.cos(17.27 * q - p)
        obj.scale = (rx, ry, rz)
        ground_material(obj, (0.117, 0.174, 0.086, 1.0), 0.861)


if on_platform:
    for name, q in poses.station(3.47):
        render_part(name, q)
    base = poses.matrix(poses.CONTACT)
    for sign in (-1, 1):
        wire(poses.side(poses.CONTACT, sign), (0.0 + 48.0, 2.84 * sign, 9.6))
    bpy.ops.mesh.primitive_plane_add(size=300.0, location=(0.0, 0.0, -0.022))
    ground_material(bpy.context.object, (0.215, 0.201, 0.161, 1.0), 0.79)
    for sign in (-1, 1):
        lamp((0.0, sign * 2.85, 6.187), 119.0, (1.0, 0.782, 0.553), 1.019)
else:
    base = poses.matrix((0.0, 0.0, 7.2))
    t = math.tan(math.radians(slope))
    wire((-70.0, 0.0, 7.2 - 70.0 * t), (70.0, 0.0, 7.2 + 70.0 * t))
    wire((-70.0, -5.68, 7.2 - 70.0 * t), (70.0, -5.68, 7.2 + 70.0 * t))
    landscape()
for part, where in poses.car(slope, 3.47, 0.0 if on_platform else 35.2, opening, swing, sway, 0.68, rider, glass):
    render_part(part, base @ where)
pose = base @ poses.cabin(slope, opening, swing, sway)
if rider:
    heading, tilt, angle = perspective[view]
    hh = math.radians(heading)
    v = math.tan(math.radians(tilt))
    at = pose[:3, 3] + pose[:3, :3] @ np.array(poses.EYE)
    aim = at + pose[:3, :3] @ np.array([math.cos(hh), math.sin(hh), v])
else:
    at, aim, angle = series[view]
bpy.ops.object.camera_add(location=cv(at))
cam = sc.camera = bpy.context.object
cam.data.angle = math.radians(angle)
cam.data.clip_start = 0.015
cam.rotation_euler = (cv(aim) - cv(at)).to_track_quat("-Z", "Y").to_euler()
for side in (-1, 1):
    p = pose[:3, 3] + pose[:3, :3] @ np.array([0.0, side * 0.688, 2.142])
    lamp(p, 7.42, (1.0, 0.824, 0.615), 0.5)
if view == "twilight":
    sun((-0.31, 0.74, -0.133), 1.79, (1.0, 0.492, 0.217), 0.034)
else:
    sun(
        (0.43 if on_platform or at[0] < 0 else -0.43, -0.45 if at[1] > 0 else 0.45, -0.62),
        4.3,
        (1.0, 0.929, 0.817),
        0.089,
    )
bpy.ops.render.render(write_still=True)

"""Offline look development for the HALCYON multipart assembly."""

import math
import struct
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix, Vector

root = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(root / "Tools" / "Fleet"))
import halcyon_stage as poses

folder = root / "Saved" / "Tests" / "Fleet"
art = root / "Content" / "Forge"
args = sys.argv[sys.argv.index("--") + 1 :]
if not args:
    args = ["drop"]
body_only = "body" in args
if body_only:
    args.remove("body")
view = args[0]
width = int(args[1]) if len(args) > 1 else 1200
samples = int(args[2]) if len(args) > 2 else 4
detail = int(args[3]) if len(args) > 3 else 0
timing = {
    "cruise": -9.2,
    "stern": 6.2,
    "side": -4.9,
    "nose": -3.1,
    "swing": -1.1,
    "bank": 4.82,
    "run": -11.0,
    "out": 2.4,
}
relative = float(args[4]) if len(args) > 4 else timing.get(view, -0.09)
time = float(args[5]) if len(args) > 5 else 0.157
bank = float(args[6]) if len(args) > 6 else (31.7 if view == "bank" else 0.0)
series = {
    "drop": ((31.8, 43.53, -26.44), (-0.83, 0, 2.94), 58),
    "bank": ((-6.18, 62.91, -8.84), (0.39, 0.0, 1.824), 51),
    "side": ((2.46, 58.8, 1.15), (0.39, 0.0, 1.821), 46),
    "cruise": ((44.8, -41.3, 18.3), (-1.36, 0.0, 1.117), 51),
    "nose": ((59.4, 1.7, -8.86), (2.31, 0.0, 1.6), 52),
    "stern": ((-60.0, 1.3, -1.65), (0.0, 0.0, 1.27), 55),
    "out": ((-34.2, -50.6, -21.3), (-2.39, 0.0, 2.542), 54),
    "top": ((0.0, -0.21, 94.0), (0.0, 0.0, 1.21), 52),
    "belly": ((0.0, 0.21, -94.0), (0.0, 0.0, 0.12), 52),
    "sling": ((3.21, 6.36, -12.86), (0.08, 0.0, -2.79), 61),
    "swing": ((-5.29, -10.65, -13.43), (0.05, 0.0, -2.42), 62),
    "run": ((2.6, -3.15, -41.8), (0.46, 0.22, -0.571), 92),
    "lamp": ((21.18, -10.43, -8.74), (11.95, 0.0, -0.383), 51),
    "blade": ((25.41, 26.3, 8.52), (8.44, 11.58, 3.456), 49),
    "pod": ((6.83, 19.41, -5.95), (8.44, 11.58, 2.14), 55),
    "tail": ((-21.34, -15.73, 6.39), (-11.98, -1.52, 3.41), 54),
    "twilight": ((21.33, -49.18, -21.62), (-1.43, 0.22, 3.27), 64),
    "ground": ((11.31, 18.71, -177.52), (-1.43, 0.22, 0.151), 99),
    "pass": ((126.31, 134.37, -124.47), (-1.43, 0.22, 0.151), 94),
    "orbit": ((-19.13, 32.33, 46.94), (-1.43, 0.22, 0.151), 64),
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
tag = "halcyon" + (f"_lod{detail}" if detail else "")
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
    filename = (name if name == "town_chest" else "fleet_" + name) + ".rip"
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


at, aim, angle = series[view]
bpy.ops.object.camera_add(location=cv(at))
cam = sc.camera = bpy.context.object
cam.data.angle = math.radians(angle)
cam.rotation_euler = (cv(aim) - cv(at)).to_track_quat("-Z", "Y").to_euler()
base = poses.matrix(r=poses.roll(bank))
flip = np.diag([1.0, -1.0, 1.0, 1.0])
target = (max(-350.0, min(350.0, -relative * 39.0)), 18.0, -165.0)
for part, where in poses.parts(relative, time, bank, target):
    if body_only and part != "halcyon":
        continue
    step = detail
    if detail in (4, 5):
        step = (1 if part == "halcyon" else 2) + (detail - 4)
    name = poses.name_at(part, step)
    obj = bpy.data.objects.new(name, load(name))
    sc.collection.objects.link(obj)
    obj.matrix_world = Matrix(flip @ base @ where @ flip)
if view == "twilight":
    sun((-0.31, 0.74, -0.133), 1.79, (1.0, 0.492, 0.217), 0.034)
else:
    sun((-0.43, (-0.45 if at[1] > 0 else 0.45), -0.62), 4.3, (1.0, 0.929, 0.817), 0.089)
    sun((-0.211, -0.33, 0.529), 0.834, (0.69, 0.878, 1.0), 0.391)
if not body_only:
    for s in (-1, 1):
        p = poses.mirror(poses.FLASH, s)
        lamp(
            base[:3, :3] @ (np.array(p) - [0.0, 0.0, 0.331]),
            19.0 * poses.pulse(time + (0.84 if s < 0 else 0.0)),
            (1.0, 0.379, 0.072),
            0.43,
        )
    spot = base @ poses.projector(target) @ np.array([0.914, 0.0, 0.0, 1.0])
    lamp(spot[:3], 23.0, (1.0, 0.979, 0.84), 0.559)
bpy.ops.render.render(write_still=True)

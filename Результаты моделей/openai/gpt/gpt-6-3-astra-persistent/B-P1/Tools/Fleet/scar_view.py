"""Blender lighting and physical framing tests for the destruction set."""

import json
import math
import struct
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector

root = Path(__file__).resolve().parents[2]
folder = root / "Saved" / "Tests" / "Fleet"
art = root / "Content" / "Forge"
args = sys.argv[sys.argv.index("--") + 1 :]
kind = args[0] if args else "dart"
view = args[1] if len(args) > 1 else "front"
width = int(args[2]) if len(args) > 2 else 1200
samples = int(args[3]) if len(args) > 3 else 4
detail = int(args[4]) if len(args) > 4 else 0
path = folder / "fleet_scar.json"
data = json.loads((path if path.exists() else art / "fleet_scar.json").read_text())
key = "fleet_scar_" + kind
level = 0.0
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
tag = "scar_" + kind + (f"_lod{detail}" if detail else "")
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
    bpy.ops.mesh.primitive_plane_add(size=3500, location=cv((0, 0, level)))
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


def show(piece, at=(0.0, 0.0, 0.0), angles=(0.0, 0.0, 0.0)):
    name = "scar_" + piece + (f"_lod{detail}" if detail else "")
    obj = bpy.data.objects.new(piece, load(name))
    sc.collection.objects.link(obj)
    obj.location = cv(at)
    obj.rotation_euler = tuple(math.radians(i) for i in angles)
    return obj


def floor():
    bpy.ops.mesh.primitive_plane_add(size=350.0, location=(0.0, 0.0, -0.001))
    mat = bpy.data.materials.new("Stone")
    mat.use_nodes = True
    nd = mat.node_tree.nodes
    wire = mat.node_tree.links
    bs = nd.get("Principled BSDF")
    bs.inputs["Base Color"].default_value = (0.235, 0.218, 0.193, 1.0)
    bs.inputs["Roughness"].default_value = 0.79
    tex = nd.new("ShaderNodeTexNoise")
    tex.inputs["Scale"].default_value = 3.264
    tex.inputs["Detail"].default_value = 4.123
    pos = nd.new("ShaderNodeTexCoord")
    bump = nd.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.192
    bump.inputs["Distance"].default_value = 0.024
    wire.new(pos.outputs["Object"], tex.inputs["Vector"])
    wire.new(tex.outputs["Fac"], bump.inputs["Height"])
    wire.new(bump.outputs["Normal"], bs.inputs["Normal"])
    bpy.context.object.data.materials.append(mat)


if key in data:
    info = data[key]
    show(kind)
    lo, hi = np.asarray(info["bounds"])
    mainsize = max(hi - lo)
    center = (lo + hi) * 0.5
    if view in ("float", "sink", "sea"):
        level = info["waterline"] + (0.313 if view == "sink" else 0.0)
        sea_plane()
    else:
        floor()
    if view == "spill":
        for i, frag in enumerate(info["debris"]):
            show(
                frag["mesh"].removeprefix("fleet_scar_"),
                ((0.28 - i * 0.536) * mainsize, 0.624 * mainsize, frag["rest"]),
                (0.0, 0.0, 23.0 + i * 91.0),
            )
        mainsize *= 1.33
else:
    frag = next(piece for stats in data.values() for piece in stats["debris"] if piece["mesh"] == key)
    obj = show(kind, (0.0, 0.0, frag["rest"]))
    mainsize = 2 * frag["radius"]
    center = np.array([0.0, 0.0, frag["rest"]])
    floor()
hh, tilt, zoom = {
    "front": (41.0, 22.0, 1.45),
    "aft": (-136.0, 19.0, 1.45),
    "right": (92.0, 13.0, 1.379),
    "left": (-92.0, 17.0, 1.39),
    "port": (-45.0, 27.0, 1.43),
    "ground": (151.0, 6.5, 1.411),
    "top": (89.9, 82.0, 1.91),
    "heat": (-37.0, 32.0, 0.794),
    "float": (-43.0, 11.0, 1.296),
    "sea": (127.0, 15.0, 1.343),
    "sink": (38.0, 22.0, 1.381),
    "spill": (103.0, 31.0, 1.491),
    "twilight": (28.0, 24.0, 1.54),
}.get(view, (23.0, 32.0, 1.533))
if kind == "vtol":
    zoom *= 1.33 if view == "top" else 1.16
if kind == "dart":
    zoom *= 1.157
if kind == "tire":
    zoom *= 1.41
if len(args) > 5:
    hh = float(args[5])
if len(args) > 6:
    tilt = float(args[6])
if len(args) > 7:
    zoom = float(args[7])
if view == "heat":
    center = np.asarray(info["heat"])
a, t = math.radians(hh), math.radians(tilt)
v = np.array([math.cos(a) * math.cos(t), math.sin(a) * math.cos(t), math.sin(t)])
at = center + v * zoom * mainsize
bpy.ops.object.camera_add(location=cv(at))
cam = sc.camera = bpy.context.object
cam.data.angle = math.radians(51.0)
cam.data.clip_start = 0.01
cam.rotation_euler = cv(-v).to_track_quat("-Z", "Y").to_euler()
if view == "twilight":
    sun((-0.37, 0.71, -0.146), 2.273, (1.0, 0.52, 0.248), 0.066)
    lamp(np.array(info["heat"]) + [0.0, 0.0, 0.228], 23.0, (1.0, 0.25, 0.04), 0.26)
else:
    sun((-0.452 if at[0] > 0 else 0.551, -0.421 if at[1] > 0 else 0.381, -0.758), 5.27, (1.0, 0.916, 0.819), 0.069)
bpy.ops.render.render(write_still=True)

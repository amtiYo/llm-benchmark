"""Shared Blender studio for offline fleet previews."""

import math
import struct
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix, Vector

root = Path(__file__).resolve().parents[2]
folder = root / "Saved" / "Tests" / "Fleet"
art = root / "Content" / "Forge"
flip = np.diag([1.0, -1.0, 1.0, 1.0])


def prepare(filename, width=1200, samples=4, twilight=False, aspect=16/9):
    cache.clear()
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
    sc.render.resolution_y = round(width / aspect)
    sc.render.resolution_percentage = 100
    sc.render.filepath = str(folder / (filename + ".jpg"))
    sc.render.image_settings.file_format = "JPEG"
    sc.render.image_settings.quality = 95
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "AgX - Medium High Contrast"
    world = sc.world = bpy.data.worlds.new("Offshore air")
    world.use_nodes = True
    sky = world.node_tree.nodes
    wire = world.node_tree.links
    bg = sky.get("Background")
    bg.inputs["Strength"].default_value = 0.172 if twilight else 0.862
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
    return sc


def arc(mat, me, a):
    """Approximate M_Arc with additive, UV-driven transparent emission."""
    nd = mat.node_tree.nodes
    ln = mat.node_tree.links
    output = nd.get("Material Output")
    nd.remove(nd.get("Principled BSDF"))

    def attribute(name, rgb):
        cv = me.color_attributes.new(name=name, type="FLOAT_COLOR", domain="POINT")
        cv.data.foreach_set("color", np.ascontiguousarray(rgb, "f").ravel())
        node = nd.new("ShaderNodeVertexColor")
        node.layer_name = name
        return node.outputs["Color"]

    def math_node(op, u, v, clamp=False):
        node = nd.new("ShaderNodeMath")
        node.operation = op
        node.use_clamp = clamp
        for i, k in enumerate((u, v)):
            if isinstance(k, float):
                node.inputs[i].default_value = k
            else:
                ln.new(k, node.inputs[i])
        return node.outputs[0]

    colors = a["c"] / 255
    colors = np.where(colors < 0.04045, colors / 12.92, ((colors + 0.055) / 1.055) ** 2.4)
    tint = attribute("Tint", colors)
    tex = np.column_stack((a["d"][:, 6:8], np.maximum(0.001, a["d"][:, 9]), np.ones(len(a))))
    split = nd.new("ShaderNodeSeparateXYZ")
    ln.new(attribute("Profile", tex), split.inputs[0])

    def centered(q):
        t = math_node("SUBTRACT", math_node("MULTIPLY", q, 2.0), 1.0)
        return math_node("MULTIPLY", t, t)

    distance = math_node(
        "ADD", centered(split.outputs[0]), math_node("MULTIPLY", centered(split.outputs[1]), split.outputs[2])
    )
    edge = math_node("SUBTRACT", 1.0, distance, True)
    bloom = math_node("MULTIPLY", edge, edge)
    term = math_node("MULTIPLY", 1.4, math_node("MULTIPLY", bloom, bloom))
    gain = math_node("MULTIPLY", bloom, math_node("ADD", 0.32, term))
    light = nd.new("ShaderNodeEmission")
    ln.new(tint, light.inputs[0])
    ln.new(gain, light.inputs[1])
    add = nd.new("ShaderNodeAddShader")
    ln.new(light.outputs[0], add.inputs[0])
    ln.new(nd.new("ShaderNodeBsdfTransparent").outputs[0], add.inputs[1])
    ln.new(add.outputs[0], output.inputs[0])
    bpy.context.scene.cycles.transparent_max_bounces = 32


def material(name, mesh, a):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nd = mat.node_tree.nodes
    ln = mat.node_tree.links
    if name.startswith("vfx_"):
        arc(mat, mesh, a)
        return mat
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
    # Fine surface breakup for the brushed coatings and textiles.
    tex = nd.new("ShaderNodeTexCoord")
    noise = nd.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 233.0
    noise.inputs["Detail"].default_value = 2.4
    bump = nd.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.145
    bump.inputs["Distance"].default_value = 0.00094
    ln.new(tex.outputs["Object"], noise.inputs["Vector"])
    ln.new(noise.outputs["Fac"], bump.inputs["Height"])
    ln.new(bump.outputs["Normal"], bs.inputs["Normal"])
    return mat


cache = {}


def load(name):
    if name in cache:
        return cache[name]
    filename = (name if name.startswith("suit_") else "fleet_" + name) + ".rip"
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


def instance(name, where):
    obj = bpy.data.objects.new(name, load(name))
    bpy.context.scene.collection.objects.link(obj)
    obj.matrix_world = Matrix(flip @ where @ flip)
    return obj


def floor(water):
    bpy.ops.mesh.primitive_plane_add(size=3300.0, location=(0, 0, 0.069 if water else -0.002))
    ground = bpy.context.object
    mat = bpy.data.materials.new(name="Lagoon" if water else "Wharf")
    mat.use_nodes = True
    nd = mat.node_tree.nodes
    ln = mat.node_tree.links
    bs = nd.get("Principled BSDF")
    bs.inputs["Base Color"].default_value = (0.013, 0.154, 0.173, 1.0) if water else (0.221, 0.207, 0.169, 1.0)
    bs.inputs["Roughness"].default_value = 0.179 if water else 0.853
    bs.inputs["Metallic"].default_value = 0.222 if water else 0.0
    coord = nd.new("ShaderNodeTexCoord")
    noise = nd.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 3.6 if water else 94.0
    noise.inputs["Detail"].default_value = 3.5
    noise.inputs["Roughness"].default_value = 0.52
    bump = nd.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.921 if water else 0.361
    bump.inputs["Distance"].default_value = 0.144 if water else 0.0022
    ln.new(coord.outputs["Object"], noise.inputs["Vector"])
    ln.new(noise.outputs["Fac"], bump.inputs["Height"])
    ln.new(bump.outputs["Normal"], bs.inputs["Normal"])
    ground.data.materials.append(mat)


def camera(at, aim, angle):
    bpy.ops.object.camera_add(location=cv(at))
    cam = bpy.context.scene.camera = bpy.context.object
    cam.data.angle = math.radians(angle)
    cam.data.clip_start = 0.026
    cam.data.clip_end = 3300.0
    cam.rotation_euler = (cv(aim) - cv(at)).to_track_quat("-Z", "Y").to_euler()
    return cam

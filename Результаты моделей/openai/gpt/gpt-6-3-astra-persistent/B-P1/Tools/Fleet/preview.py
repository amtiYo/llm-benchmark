"""Headless Blender look-development helper. Does not export Blender content."""

import math
import struct
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector

sys.dont_write_bytecode = True
root = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(root / "Tools/Fleet"))
from fleet_studio import arc, instance

tmp = root / "Saved/Tests/Fleet"
args = sys.argv[sys.argv.index("--") + 1 :]
asset = args[0]
view = args[1] if len(args) > 1 else "front"
res = int(args[2]) if len(args) > 2 else 1080
samples = int(args[3]) if len(args) > 3 else 4
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = "CYCLES"
sc.cycles.samples = samples
sc.cycles.use_denoising = True
sc.cycles.max_bounces = 2
sc.cycles.diffuse_bounces = 1
sc.cycles.glossy_bounces = 1
sc.render.resolution_x = res
sc.render.resolution_y = int(res * 9 / 16)
sc.render.resolution_percentage = 100
sc.render.filepath = str(tmp / f"{asset}_{view}.jpg")
sc.render.image_settings.file_format = "JPEG"
sc.render.image_settings.quality = 93
sc.view_settings.view_transform = "AgX"
sc.view_settings.look = "AgX - Medium High Contrast"
sc.view_settings.exposure = 0
world = sc.world = bpy.data.worlds.new("Atmosphere")
world.use_nodes = True
wn = world.node_tree.nodes
bg = wn.get("Background")
bg.inputs["Color"].default_value = (0.53, 0.73, 1.0, 1.0)
bg.inputs["Strength"].default_value = 0.79


def load(name):
    path = root / f"Content/Forge/fleet_{name}.rip"
    if (tmp / path.name).exists():
        path = tmp / path.name
    with path.open("rb") as f:
        _, nv, nf = struct.unpack("<4sII", f.read(12))
        a = np.frombuffer(f.read(nv * 52), dtype=[("d", "<12f"), ("c", "4u1")])
        fs = np.frombuffer(f.read(nf * 12), dtype="<i4").reshape(-1, 3)
    v = a["d"][:, :3] * np.array([1, -1, 1])
    n = a["d"][:, 3:6] * np.array([1, -1, 1])
    me = bpy.data.meshes.new(name)
    me.from_pydata(v.tolist(), [], fs[:, ::-1].tolist())
    me.update()
    obj = bpy.data.objects.new(name, me)
    sc.collection.objects.link(obj)
    me.polygons.foreach_set("use_smooth", np.ones(nf, dtype=bool))
    me.normals_split_custom_set_from_vertices(n.tolist())
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    if name.startswith("vfx_"):
        obj.visible_shadow = False
        obj.visible_diffuse = False
        obj.visible_glossy = False
        arc(mat, me, a)
        me.materials.append(mat)
        return obj
    nd = mat.node_tree.nodes
    bs = nd.get("Principled BSDF")
    cv = np.clip(a["c"] / 255, 0, 1) ** 2.2
    for channel, val, targets in (
        ("Tint", cv, ["Base Color", "Emission Color"]),
        ("Roughness", a["d"][:, 8], ["Roughness"]),
        ("Metallic", a["d"][:, 9], ["Metallic"]),
        ("Glow", a["d"][:, 10], ["Emission Strength"]),
    ):
        if val.ndim == 1:
            val = np.tile(val[:, None], (1, 4))
        attr = me.color_attributes.new(name=channel, type="FLOAT_COLOR", domain="POINT")
        attr.data.foreach_set("color", np.ascontiguousarray(val, "f").ravel())
        node = nd.new("ShaderNodeVertexColor")
        node.layer_name = channel
        for target in targets:
            mat.node_tree.links.new(node.outputs["Color"], bs.inputs[target])
    me.materials.append(mat)
    return obj


def cv(p):
    return Vector((p[0], -p[1], p[2]))


def lamp(p, energy, c=(1.0, 1.0, 1.0), size=0.2):
    bpy.ops.object.light_add(type="POINT", location=cv(p))
    source_light = bpy.context.object.data
    source_light.energy = energy
    source_light.color = c
    source_light.shadow_soft_size = size


def sun(a, energy):
    bpy.ops.object.light_add(type="SUN")
    o = bpy.context.object
    o.rotation_euler = cv(a).to_track_quat("-Z", "Y").to_euler()
    o.data.energy = energy
    o.data.angle = 0.11
    o.data.color = (1, 0.86, 0.7)


def camera(p, t, fov):
    bpy.ops.object.camera_add(location=cv(p))
    cam = sc.camera = bpy.context.object
    cam.rotation_euler = (cv(t) - cv(p)).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = 18 / math.tan(math.radians(fov / 2))
    cam.data.clip_start = 0.03


def ground_material(obj, color, roughness):
    m = bpy.data.materials.new("Ground")
    m.use_nodes = True
    shader = m.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Base Color"].default_value = color
    shader.inputs["Roughness"].default_value = roughness
    obj.data.materials.append(m)


def sea_plane():
    bpy.ops.mesh.primitive_plane_add(size=3500, location=cv((0, 0, 0)))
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


main = None if asset.startswith("wreck") else load(asset)
if asset.startswith("wreck"):

    def local(s, p):
        x, y, z = p
        a = math.radians(9 if s == 1 else -7)
        return (s * 5 + math.cos(a) * x - math.sin(a) * y, math.sin(a) * x + math.cos(a) * y, z)

    suffix = asset[5:]
    for sign, section, yaw in ((1, "bow", 9), (-1, "stern", -7)):
        main = load("wreck_" + section + suffix)
        main.location = cv((sign * 5, 0, 0))
        main.rotation_euler[2] = -math.radians(yaw)
    if view == "air":
        camera((81, 127, 83), (3, 2, 7), 47)
    elif view == "port":
        camera((-74, -123, 32), (0, 1.8, 8), 50)
    elif view == "bow":
        camera((101, 28, 2.1), (43, 7, 8), 64)
    elif view == "stern":
        camera((-86, -42, 5.1), (-44, 4, 10), 60)
    elif view == "fragment":
        camera((3, 35, 3.8), (1, 0, 6), 75)
    elif view == "deck":
        camera((27, 12.88, 6.81), (6, 9, 7.56), 91)
    elif view == "bridge":
        camera((-26, 11.44, 6.81), (-43, 6, 9), 86)
    elif view == "ladder":
        camera((-10, 18, 1.2), (-27, 13, 6), 76)
    elif view == "lane":
        camera((26, 3.33, 6.81), (38, 5.22, 7), 90)
    elif view == "top":
        camera((-46, -44, 131), (0, 4, 5), 53)
    elif view == "chart":
        camera((0, 0, 142), (0, 0.2, 0), 57)
    elif view == "pad":
        camera((-63, 34, 32), (-48, 6, 13), 54)
    elif view == "boat":
        camera((46, -21, 1.51), (41, 6, 5), 79)
    elif view == "crane":
        camera((61, -28, 28), (53, 4, 10), 62)
    elif view == "hold":
        camera(local(-1, (-33.467, 0.291, 6.81)), local(-1, (-52.33, 0, 6.33)), 84)
        # Approximate the indirect fill of the built-in UE skylight.
        for x in (-37.5, -42.5, -47.5):
            lamp(local(-1, (x, 0, 8.19)), 88, (0.97, 0.84, 0.66), 1.77)
    elif view == "bay":
        camera(local(1, (2.57, -3.48, 6.81)), local(1, (17.17, -3.496, 6.08)), 79)
        for x in (5.7, 10.0, 14.3):
            lamp(local(1, (x, -3.52, 7.24)), 16, (0.77, 0.95, 1.0), 0.93)
    elif view == "rack":
        camera(local(1, (50.438, -6.257, 6.81)), local(1, (37.52, -2.636, 7.44)), 91)
    elif view == "split":
        camera((-0.173, -4.731, 3.8), (6.627, 1.31, 3.67), 104)
    else:
        camera((20, 94, 12), (1, 1, 7), 74)
    sun((0.32, 0.56 if view in ("stern", "boat", "port", "crane", "top") else -0.56, -0.68), 5.2)
    sea_plane()
elif asset.startswith("station"):
    suffix = asset[7:]
    dish = load("dish" + suffix)
    dish.location = cv((23.5, 0, 21.6))
    dish.rotation_euler[2] = -math.radians(42.0)
    jet = load("vtol" + suffix)
    jet.location = cv((-28.0, 0.0, 11.97))
    jet.rotation_euler[2] = math.pi
    for s in (-1, 1):
        boat = load("boat" + suffix)
        boat.location = cv((-12.16, s * 21.34, 0.0))
        rotor = load("rotor" + suffix)
        rotor.parent = jet
        rotor.location = cv((0.0, s * 3.05, 1.89))
    points = {
        "air": ((63, 81, 44), (0, 0, 13), 48),
        "port": ((-60, -84, 32), (0, 0, 13), 47),
        "sea": ((-45, 64, 5), (0, 0, 12), 59),
        "East": ((45, 62, 7), (0, 0, 14), 61),
        "board": ((-21, 22, 0.89), (-3, 16.9, 3.8), 79),
        "swim": ((-10.93, 17.1, 0.69), (-1, 17.1, 4.413), 79),
        "tunnel": ((-38, -0.1, 1.75), (0, 0, 3.7), 86),
        "entry": ((-16.4, 0.15, 9.26), (-2.16, -0.02, 9.221), 88),
        "ops": ((-7.934, 0.961, 9.26), (3.36, 0.196, 9.217), 94),
        "chart": ((-1.044, 3.941, 9.26), (2.112, 3.239, 9.179), 78),
        "walk": ((11.364, 13.27, 9.26), (-4.711, 3.82, 10.245), 86),
        "mast": ((11.712, -12.131, 9.26), (-5.211, -5.736, 14.911), 88),
        "tower": ((0.064, 0.215, 13.58), (20.437, 0, 20.121), 84),
        "pad": ((-37, 4.431, 13.68), (-12, 1.367, 17.466), 84),
        "aft": ((-42, -32, 23), (-30.0, 1.16, 11.76), 51),
        "bridge": ((-2.784, -0.268, 13.58), (-21.191, -0.014, 13.969), 86),
        "top": ((-3, -3, 111), (-3, 0, 6), 46),
        "dial": ((49, 32, 40), (22.332, 0, 28.496), 45),
        "winch": ((-14.01, 31.426, 5.99), (-6.411, 18.483, 8.981), 86),
        "deck": ((12.48, -13.21, 9.26), (4.31, -7.006, 9.752), 82),
    }
    camera(*points[view])
    if view in ("entry", "ops", "chart", "walk"):
        for x in (-5.852, -2.181, 2.181, 5.852):
            for s in (-1, 1):
                lamp((x - 1.2, s * 2.821, 11.031), 47, (0.977, 0.813, 0.597), 1.261)
    sun(
        (
            -0.31 if view not in ("port", "aft", "entry") else 0.33,
            0.57 if view in ("deck", "port", "aft", "mast") else -0.57,
            -0.679,
        ),
        5.2,
    )
    sea_plane()
elif asset == "dart" or asset.startswith("dart_lod"):
    import dart_stage
    from mathutils import Matrix

    suffix = asset[4:]

    def transform_pose(obj, m):
        flip = np.diag([1.0, -1.0, 1.0, 1.0])
        obj.matrix_world = Matrix(flip @ m @ flip)

    defaults = {
        "front": ((2.039, 2.079, 1.238), (0.072, 0.01, 0.711), 57),
        "hero": ((1.847, 2.13, 0.728), (0.05, 0, 0.705), 61),
        "low": ((1.858, -2.576, 0.317), (0.034, -0.012, 0.631), 53),
        "rear": ((-1.871, -2.067, 1.31), (-0.113, 0, 0.719), 56),
        "roll": ((-1.472, 0.996, 1.594), (-0.663, 0.04, 0.983), 48),
        "fronton": ((3.211, 0.148, 0.755), (0.231, 0, 0.767), 47),
        "back": ((-3.037, 0.098, 0.84), (-0.273, 0, 0.71), 53),
        "side": ((0.029, 3.54, 0.793), (0.029, 0, 0.704), 48),
        "left": ((0.006, -3.51, 0.795), (0.006, 0, 0.669), 49),
        "top": ((-1.884, 1.901, 2.67), (-0.114, 0, 0.725), 57),
        "turn": ((1.823, 2.294, 1.111), (0.174, 0.132, 0.687), 53),
        "brake": ((2.071, -1.583, 0.581), (0.334, 0, 0.707), 52),
        "boost": ((-2.66, -1.313, 1.011), (-0.053, 0, 0.895), 57),
        "helm": ((1.656, 0.307, 1.15), (0.559, 0.0, 1.17), 60),
        "shock": ((-0.752, 1.043, 0.514), (-0.233, 0, 0.469), 46),
        "wheel": ((1.411, 0.954, 0.432), (0.786, 0.011, 0.401), 49),
        "hub": ((-0.914, -0.772, 0.449), (-0.748, 0, 0.376), 61),
        "chase": ((-4.582, 0.146, 2.279), (0.0, 0, 1.043), 83),
    }
    rider = view in ("dash", "dusk", "rider", "cockpit", "under", "wrist")
    if rider:
        x, z, p, fow = map(float, args[4:8]) if len(args) >= 8 else (*dart_stage.EYE[::2], -12.0, 102.0)
        if view == "dash":
            p, fow = -31.0, 61.0
        if view == "under":
            p, fow = -64.0, 94.0
        if view == "wrist":
            p, fow = -43.0, 86.0
        o = (x, 0.0, z)
        camera(o, (x + 1.0, 0.0, z + math.tan(math.radians(p))), fow)
        lamp((x + 0.139, 0.0, z - 0.024), 2.6, (0.693, 0.846, 1.0), 0.331)
    else:
        camera(*defaults[view])
    params = {
        "turn": (0.379, 0.043, 0.027, 16.0, 31.0),
        "brake": (-0.784, 0.103, -0.042, -17.0, -11.0),
        "boost": (0.21, -0.019, 0.091, 132.0, 13.0),
        "wrist": (0.898, 0.0, 0.0, 0.0, 0.0),
    }.get(view, (0.0, 0.0, 0.0, 0.0, 0.0))
    if len(args) > 8:
        params = tuple(map(float, args[8:13]))
    for name, m in dart_stage.parts(
        *params, kmh=127.0, charge=0.615, cockpit=rider, boost=view == "boost", parked=not rider and not any(params)
    ):
        if name == "dart":
            if main:
                transform_pose(main, m)
            continue
        model = load(name + suffix if name in dart_stage.CORE else name)
        transform_pose(model, m)
    sun((-0.447, -0.496 if view not in ("rear", "left", "low", "brake") else 0.519, -0.68), 5.17)
    bpy.ops.mesh.primitive_plane_add(size=350, location=(0.0, 0.0, -0.001))
    if view == "dusk":
        bg.inputs["Strength"].default_value = 0.06
        ground_material(bpy.context.object, (0.011, 0.023, 0.042, 1.0), 0.83)
    else:
        ground_material(bpy.context.object, (0.097, 0.143, 0.141, 1.0), 0.71)
elif asset.endswith("_cabin"):
    import instrument_stage as rig

    kind = rig.NAMES.index(asset.removesuffix("_cabin"))
    state = rig.State(kind, speed=rig.SPEED[kind]*0.464, charge=0.676, hull=0.927, altitude=137.)
    for model, pose in rig.parts(state):
        if model == asset:
            continue
        if model == "needle":
            sign = 1 if pose[1, 3] > 0. else -1
            arg = 8 + int(sign > 0)
            if len(args) > arg:
                dx, dy, dz, angle, size = rig.DIAL[kind]
                pose = rig.frame(dx, dy*sign, dz, turn=sign*angle, bank=-124.+248.*float(args[arg]), scale=(size,)*3)
        instance(model, pose)
    x = float(args[4]) if len(args) > 4 else rig.EYES[kind][0]
    hd = float(args[5]) if len(args) > 5 else rig.EYES[kind][2]
    p = float(args[6]) if len(args) > 6 else -13
    f = float(args[7]) if len(args) > 7 else (94., 99., 101.)[kind]
    start = (x, 0, hd)
    yaw = math.radians(178 if view == "rear" else 72 if view == "side" else 0)
    camera(start, (x + math.cos(yaw), math.sin(yaw), hd + math.tan(math.radians(p))), f)
    if asset == "rover_cabin":
        lamp((-0.09, 0, 1.685), 2.3, (0.61, 0.76, 1), 0.266)
    if asset == "boat_cabin":
        lamp((-0.614, 0, 1.997), 3.7, (0.61, 0.82, 1), 0.266)
    if asset == "vtol_cabin":
        for s in (-1, 1):
            rotor = load("rotor")
            rotor.location = cv((0, 3.05 * s, 1.89))
        lamp((2.23, 0, 2.3), 3.7, (0.61, 0.82, 1), 0.266)
    sun((0.46, -0.42, -0.8), 4.8)
    bpy.ops.mesh.primitive_plane_add(size=900, location=(0, 0, -0.019))
    if view == "dusk":
        bg.inputs["Strength"].default_value = 0.037
        ground_material(bpy.context.object, (0.009, 0.015, 0.024, 1.0), 0.83)
    else:
        ground_material(bpy.context.object, (0.105, 0.168, 0.081, 1.0), 0.79)
elif asset.startswith("cabin"):
    if view in ("crew", "throat", "passage", "aisle", "hidden", "lock", "crossing", "door"):
        eye, target, fov = {
            "crew": ((-1.05, 0, 1.63), (6.2, 0, 1.43), 101),
            "throat": ((2.93, -0.19, 1.635), (8.48, 0.06, 1.179), 98),
            "passage": ((4.413, 0.06, 1.63), (8.53, -0.08, 1.27), 94),
            "aisle": ((7.43, 0.25, 1.63), (6.207, -0.139, 1.342), 96),
            "hidden": ((7.633, 1.881, 1.623), (7.196, 0.12, 1.527), 104),
            "lock": ((7.101, 0.318, 1.517), (8.99, -0.091, 1.386), 92),
            "crossing": ((5.63, -0.286, 1.65), (7.613, 0.656, 1.221), 99),
            "door": ((-.78, .0, 1.657), (8.94, .0, 1.393), 27),
        }[view]
        camera(eye, target, fov)
    elif view.startswith("rear"):
        x = float(args[4]) if len(args) > 4 else -0.65
        p = float(args[5]) if len(args) > 5 else -7
        f = float(args[6]) if len(args) > 6 else 93
        camera((x, 0, 1.63), (x - 1, 0, 1.63 + math.tan(math.radians(p))), f)
    elif view == "front":
        camera((-0.65, 0, 1.63), (4, 0, 1.64), 92)
    elif view == "side":
        camera((-0.65, 0, 1.63), (-1.5, 2.4, 1.65), 92)
    else:
        camera((-4.8, 0, 1.3), (-1, 0, 1.56), 90)
    lamp((-1.1, 0, 3.15), 105, (1, 0.86, 0.69), 0.55)
    lamp((-5, 0, 2.0), 110, (0.7, 0.86, 1), 0.65)
    for s in (-1, 1):
        lamp((-3.65, 2.05 * s, 2.4), 42, (1, 0.08, 0.019), 0.32)
        lamp((2, 1.6 * s, 2.7), 25, (0.55, 0.85, 1.0), 0.24)
    sun((0.6, 0.65, -0.7), 3.7)
    if view.startswith("rear"):
        # Synthetic terrain silhouettes give a consistent horizon for testing framing.
        bpy.ops.mesh.primitive_plane_add(size=8000, location=cv((0, 0, -210)))
        water = bpy.context.object
        m = bpy.data.materials.new("Water")
        m.diffuse_color = (0.05, 0.31, 0.43, 1)
        m.roughness = 0.25
        water.data.materials.append(m)
        for x, y, r in ((-620, 0, 265), (-900, 410, 123), (-1200, 820, 320), (-1600, -720, 420)):
            bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=1, location=cv((x, y, -218)))
            island = bpy.context.object
            island.scale = (r * 0.8, r, r * 0.27)
            m = bpy.data.materials.new("Land")
            m.diffuse_color = (0.18, 0.27, 0.11, 1)
            island.data.materials.append(m)
else:
    sun((0.46, -0.42, -0.8), 4.8)
    if asset.split("_")[0] in ("rover", "boat", "vtol") and not asset.endswith("_lod3"):
        import instrument_stage as rig
        import trim_stage as exterior

        kind = rig.NAMES.index(asset.split("_")[0])
        level = int(asset[-1]) if "_lod" in asset else 0
        moving = view in ("rearboost", "boost", "turn")
        state = rig.State(kind, steer=float(view == "turn"), speed=rig.SPEED[kind]*moving)
        for model, pose in exterior.parts(state):
            instance(exterior.asset(model, level), pose)
    if asset.startswith("rover"):
        suffix = asset[5:]
        for x in (-1.52, 1.52):
            for s in (-1, 1):
                wheel = load("wheel" + suffix)
                wheel.location = cv((x, 0.95 * s, 0.49))
                if s == -1:
                    wheel.rotation_euler[2] = math.pi
                if x > 0 and view == "turn":
                    wheel.rotation_euler[2] -= math.radians(26)
    if asset.startswith("vtol"):
        suffix = asset[4:]
        for s in (-1, 1):
            rotor = load("rotor" + suffix)
            rotor.location = cv((0, 3.05 * s, 1.89))
    sz = max(main.dimensions)
    z = main.dimensions.z * 0.46 + main.bound_box[0][2]
    dz = sz * 0.31 if view != "low" else sz * 0.05
    if asset.startswith("boat"):
        z = 0.86
    if asset.startswith("plane"):
        z = 1.35
    if view in ("rearboost", "boost"):
        if asset == "boat":
            load("vfx_wash").location = cv((-3.68, 0, 0.072))
        else:
            for s in (-1, 1):
                jet = asset == "vtol"
                port = load("vfx_plume")
                port.location = cv((-3.64, 0.247 * s, 1.597) if jet else (-2.349, 0.562 * s, 0.678))
                port.scale = (1.34, 1, 1) if jet else (0.31, 0.77, 0.31)
    if view == "front":
        camera((0.95 * sz, 1.14 * sz, dz + z), (0, 0, z), 45)
    elif view == "turn":
        camera((0.98 * sz, 0.97 * sz, 0.83), (0, 0.1, 0.79), 53)
    elif view in ("rear", "rearboost"):
        camera((-0.89 * sz, -1.23 * sz, dz + z), (0, 0, z), 45)
    elif view == "top":
        camera((-0.86 * sz, 0.97 * sz, z + sz * 1.36), (0, 0, z), 42)
    elif view == "low":
        camera((-0.98 * sz, 0.92 * sz, dz + z), (0, 0, z), 47)
    elif view == "side":
        camera((0, 1.27 * sz, z + 0.14 * sz), (0, 0, z), 50)
    elif view == "belly":
        camera((-0.44 * sz, -0.35 * sz, -0.84 * sz), (0, 0, z), 59)
    elif view == "portal":
        camera((-19.5, 0, -1.23), (-3.2, 0, 1.744), 84)
    elif view == "drop":
        camera((-27.3, -4.146, -8.7), (0, 0, 1.474), 76)
    elif view in ("chase", "boost"):
        camera((-1.32 * sz, 0.09 * sz, z + 0.55 * sz), (0, 0, z * 1.55), 78)
    if not asset.startswith("plane"):
        bpy.ops.mesh.primitive_plane_add(size=500, location=(0, 0, -0.002))
        if asset.startswith("boat"):
            ground_material(bpy.context.object, (0.015, 0.13, 0.167, 1.0), 0.25)
        else:
            ground_material(bpy.context.object, (0.073, 0.081, 0.097, 1.0), 0.65)
bpy.ops.render.render(write_still=True)

"""Create Ashen Coast materials and the empty startup map. Run inside the editor."""
import unreal

MEL = unreal.MaterialEditingLibrary
EAL = unreal.EditorAssetLibrary
ASSET_TOOLS = unreal.AssetToolsHelpers.get_asset_tools()
MP = unreal.MaterialProperty
FLOAT1 = unreal.CustomMaterialOutputType.CMOT_FLOAT1
FLOAT3 = unreal.CustomMaterialOutputType.CMOT_FLOAT3
FLOAT4 = unreal.CustomMaterialOutputType.CMOT_FLOAT4


def material(name):
    path = f"/Game/Materials/{name}"
    if EAL.does_asset_exist(path):
        EAL.delete_asset(path)
    if not EAL.does_directory_exist("/Game/Materials"):
        EAL.make_directory("/Game/Materials")
    return ASSET_TOOLS.create_asset(name, "/Game/Materials", unreal.Material, unreal.MaterialFactoryNew())


def ex(mat, cls, x, y):
    return MEL.create_material_expression(mat, cls, x, y)


def link(a, ap, b, bp):
    ok = MEL.connect_material_expressions(a, ap, b, bp)
    if not ok:
        unreal.log_error(f"link failed {ap} -> {bp}")
    return ok


def prop(node, pin, material_prop):
    ok = MEL.connect_material_property(node, pin, material_prop)
    if not ok:
        unreal.log_error(f"prop failed {pin} -> {material_prop}")
    return ok


def scalar(mat, name, value, x, y):
    node = ex(mat, unreal.MaterialExpressionScalarParameter, x, y)
    node.set_editor_property("parameter_name", name)
    node.set_editor_property("default_value", float(value))
    return node


def vector_param(mat, name, color, x, y):
    node = ex(mat, unreal.MaterialExpressionVectorParameter, x, y)
    node.set_editor_property("parameter_name", name)
    node.set_editor_property("default_value", unreal.LinearColor(*color))
    return node


def const(mat, value, x, y):
    node = ex(mat, unreal.MaterialExpressionConstant, x, y)
    node.set_editor_property("r", float(value))
    return node


def mul(mat, x, y):
    return ex(mat, unreal.MaterialExpressionMultiply, x, y)


def add(mat, x, y):
    return ex(mat, unreal.MaterialExpressionAdd, x, y)


def lerp(mat, x, y):
    return ex(mat, unreal.MaterialExpressionLinearInterpolate, x, y)


def append(mat, x, y):
    return ex(mat, unreal.MaterialExpressionAppendVector, x, y)


def mask(mat, src, channel, x, y):
    node = ex(mat, unreal.MaterialExpressionComponentMask, x, y)
    node.set_editor_property("r", channel == "r")
    node.set_editor_property("g", channel == "g")
    node.set_editor_property("b", channel == "b")
    node.set_editor_property("a", channel == "a")
    link(src, "", node, "")
    return node


WHITE = None
NORMAL = None


def tex_param(mat, name, fallback, x, y, normal=False):
    node = ex(mat, unreal.MaterialExpressionTextureSampleParameter2D, x, y)
    node.set_editor_property("parameter_name", name)
    if fallback:
        node.set_editor_property("texture", fallback)
    if normal:
        node.set_editor_property("sampler_type", unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL)
    return node


def custom(mat, code, out_type, src, x, y):
    node = ex(mat, unreal.MaterialExpressionCustom, x, y)
    node.set_editor_property("output_type", out_type)
    node.set_editor_property("code", code)
    pin = unreal.CustomInput()
    pin.set_editor_property("input_name", "Input")
    node.set_editor_property("inputs", [pin])
    link(src, "", node, "Input")
    return node


def save(mat, name):
    mat.set_editor_property("used_with_instanced_static_meshes", True)
    mat.set_editor_property("used_with_skeletal_mesh", True)
    MEL.layout_material_expressions(mat)
    ok = MEL.recompile_material(mat)
    EAL.save_asset(f"/Game/Materials/{name}", only_if_is_dirty=False)
    unreal.log_warning(f"saved {name} compile={ok}")


def build_master():
    mat = material("M_Master")
    uv = ex(mat, unreal.MaterialExpressionTextureCoordinate, -1400, -200)
    scale = scalar(mat, "UVScale", 1.0, -1400, -40)
    uv_mul = mul(mat, -1100, -120)
    link(uv, "", uv_mul, "A")
    link(scale, "", uv_mul, "B")
    base = tex_param(mat, "BaseColor", WHITE, -800, -280)
    normal = tex_param(mat, "Normal", NORMAL, -800, 40, True)
    rough = tex_param(mat, "RoughnessMap", WHITE, -800, 320)
    link(uv_mul, "", base, "Coordinates")
    link(uv_mul, "", normal, "Coordinates")
    link(uv_mul, "", rough, "Coordinates")
    tint = vector_param(mat, "Tint", (1, 1, 1, 1), -800, -480)
    color = mul(mat, -360, -300)
    link(base, "", color, "A")
    link(tint, "", color, "B")
    prop(color, "", MP.MP_BASE_COLOR)
    prop(normal, "", MP.MP_NORMAL)
    rough_mul = scalar(mat, "RoughnessMul", 0.65, -500, 480)
    rough_out = mul(mat, -200, 360)
    link(rough, "", rough_out, "A")
    link(rough_mul, "", rough_out, "B")
    prop(rough_out, "", MP.MP_ROUGHNESS)
    prop(scalar(mat, "Metallic", 0.0, -200, 560), "", MP.MP_METALLIC)
    save(mat, "M_Master")


def build_terrain():
    mat = material("M_Terrain")
    mat.set_editor_property("two_sided", True)
    wp = ex(mat, unreal.MaterialExpressionWorldPosition, -1900, 0)
    xy = mask(mat, wp, "rg", -1700, -80)
    # Component mask of two channels needs r and g both true. mask() sets one channel.
    xy.set_editor_property("r", True)
    xy.set_editor_property("g", True)
    z = mask(mat, wp, "b", -1700, 80)
    nrm = ex(mat, unreal.MaterialExpressionVertexNormalWS, -1900, 240)
    slope = mask(mat, nrm, "b", -1700, 240)
    vcol = ex(mat, unreal.MaterialExpressionVertexColor, -1900, 420)
    dirt = mask(mat, vcol, "g", -1700, 420)
    road_w = mask(mat, vcol, "r", -1700, 560)
    packed = append(mat, -1450, 120)
    packed2 = append(mat, -1280, 160)
    link(z, "", packed, "A")
    link(slope, "", packed, "B")
    link(packed, "", packed2, "A")
    link(dirt, "", packed2, "B")
    weights = custom(
        mat,
        "float Z = Input.r;\n"
        "float Slope = Input.g;\n"
        "float Dirt = Input.b;\n"
        "float sand = saturate(1.0 - (Z / 140.0));\n"
        "float snow = saturate((Z - 10500.0) / 3200.0) * saturate((Slope - 0.35) / 0.45);\n"
        "float rock = saturate((0.75 - Slope) / 0.3);\n"
        "float grass = saturate(1.0 - sand);\n"
        "float sumv = max(sand + grass + rock + snow, 0.001);\n"
        "return float4(sand, grass, rock, snow) / sumv;\n",
        FLOAT4,
        packed2,
        -1050,
        80,
    )
    scale = const(mat, 0.0022, -1500, -320)
    uv = mul(mat, -1300, -240)
    link(xy, "", uv, "A")
    link(scale, "", uv, "B")

    def sample(name, y, normal=False):
        node = tex_param(mat, name, NORMAL if normal else WHITE, -860, y, normal)
        link(uv, "", node, "Coordinates")
        return node

    sand = sample("Sand", -520)
    grass = sample("Grass", -280)
    rock = sample("Rock", -40)
    snow = sample("Snow", 200)
    road = sample("Road", 440)
    dirt_tex = sample("Dirt", 680)
    sand_n = sample("SandN", -520, True)
    grass_n = sample("GrassN", -280, True)
    rock_n = sample("RockN", -40, True)
    snow_n = sample("SnowN", 200, True)
    road_n = sample("RoadN", 440, True)
    wr = mask(mat, weights, "r", -280, 40)
    wg = mask(mat, weights, "g", -280, 80)
    wb = mask(mat, weights, "b", -280, 120)
    wa = mask(mat, weights, "a", -280, 160)

    def blend4(a, b, c, d, x):
        ma, mb, mc, md = mul(mat, x, 0), mul(mat, x, 70), mul(mat, x, 140), mul(mat, x, 210)
        link(a, "", ma, "A"); link(wr, "", ma, "B")
        link(b, "", mb, "A"); link(wg, "", mb, "B")
        link(c, "", mc, "A"); link(wb, "", mc, "B")
        link(d, "", md, "A"); link(wa, "", md, "B")
        s1, s2, s3 = add(mat, x + 180, 30), add(mat, x + 180, 150), add(mat, x + 340, 90)
        link(ma, "", s1, "A"); link(mb, "", s1, "B")
        link(mc, "", s2, "A"); link(md, "", s2, "B")
        link(s1, "", s3, "A"); link(s2, "", s3, "B")
        return s3

    ground = lerp(mat, -40, -200)
    link(grass, "", ground, "A")
    link(dirt_tex, "", ground, "B")
    link(dirt, "", ground, "Alpha")
    color = blend4(sand, ground, rock, snow, 80)
    with_road = lerp(mat, 520, -40)
    link(color, "", with_road, "A")
    link(road, "", with_road, "B")
    link(road_w, "", with_road, "Alpha")
    prop(with_road, "", MP.MP_BASE_COLOR)
    normal = blend4(sand_n, grass_n, rock_n, snow_n, 80)
    with_road_n = lerp(mat, 520, 200)
    link(normal, "", with_road_n, "A")
    link(road_n, "", with_road_n, "B")
    link(road_w, "", with_road_n, "Alpha")
    prop(with_road_n, "", MP.MP_NORMAL)
    prop(const(mat, 0.86, 520, 360), "", MP.MP_ROUGHNESS)
    prop(const(mat, 0.0, 520, 420), "", MP.MP_METALLIC)
    save(mat, "M_Terrain")


WAVE = (
    "float2 p = Input.xy;\n"
    "float t = Input.z;\n"
    "float h = 0; float2 horiz = float2(0,0); float dx = 0; float dy = 0;\n"
    "float2 D0 = normalize(float2(0.920, 0.391));\n"
    "float2 D1 = normalize(float2(-0.342, 0.940));\n"
    "float2 D2 = normalize(float2(0.174, -0.985));\n"
    "float2 D3 = normalize(float2(0.707, 0.707));\n"
    "{\n"
    "  float k = 6.2831853 / 5200.0; float phase = k * dot(p, D0) - t * 0.85 * k * 90.0;\n"
    "  float s = sin(phase); float c = cos(phase);\n"
    "  h += 46.0 * s; horiz += D0 * 0.30 * 46.0 * c; dx += 46.0 * c * k * D0.x; dy += 46.0 * c * k * D0.y;\n"
    "}\n"
    "{\n"
    "  float k = 6.2831853 / 2600.0; float phase = k * dot(p, D1) - t * 1.15 * k * 90.0;\n"
    "  float s = sin(phase); float c = cos(phase);\n"
    "  h += 26.0 * s; horiz += D1 * 0.36 * 26.0 * c; dx += 26.0 * c * k * D1.x; dy += 26.0 * c * k * D1.y;\n"
    "}\n"
    "{\n"
    "  float k = 6.2831853 / 1200.0; float phase = k * dot(p, D2) - t * 1.45 * k * 90.0;\n"
    "  float s = sin(phase); float c = cos(phase);\n"
    "  h += 12.0 * s; horiz += D2 * 0.40 * 12.0 * c; dx += 12.0 * c * k * D2.x; dy += 12.0 * c * k * D2.y;\n"
    "}\n"
    "{\n"
    "  float k = 6.2831853 / 520.0; float phase = k * dot(p, D3) - t * 1.85 * k * 90.0;\n"
    "  float s = sin(phase); float c = cos(phase);\n"
    "  h += 5.5 * s; horiz += D3 * 0.25 * 5.5 * c; dx += 5.5 * c * k * D3.x; dy += 5.5 * c * k * D3.y;\n"
    "}\n"
)


def build_water():
    mat = material("M_Water")
    mat.set_editor_property("blend_mode", unreal.BlendMode.BLEND_TRANSLUCENT)
    mat.set_editor_property("two_sided", True)
    wp = ex(mat, unreal.MaterialExpressionWorldPosition, -1100, 0)
    xy = mask(mat, wp, "rg", -900, 0)
    xy.set_editor_property("r", True)
    xy.set_editor_property("g", True)
    time = ex(mat, unreal.MaterialExpressionTime, -900, 180)
    packed = append(mat, -700, 80)
    link(xy, "", packed, "A")
    link(time, "", packed, "B")
    wpo = custom(mat, WAVE + "return float3(horiz, h);\n", FLOAT3, packed, -420, -40)
    nrm = custom(mat, WAVE + "return normalize(float3(-dx, -dy, 1));\n", FLOAT3, packed, -420, 220)
    prop(wpo, "", MP.MP_WORLD_POSITION_OFFSET)
    prop(nrm, "", MP.MP_NORMAL)
    prop(vector_param(mat, "Tint", (0.045, 0.16, 0.17, 1), -80, 420), "", MP.MP_BASE_COLOR)
    prop(const(mat, 0.07, -80, 560), "", MP.MP_ROUGHNESS)
    prop(const(mat, 0.0, -80, 620), "", MP.MP_METALLIC)
    fres = mask(mat, nrm, "b", -80, 680)
    op = lerp(mat, 80, 680)
    link(const(mat, 0.92, -80, 740), "", op, "A")
    link(const(mat, 0.62, -80, 800), "", op, "B")
    link(fres, "", op, "Alpha")
    prop(op, "", MP.MP_OPACITY)
    save(mat, "M_Water")


def build_simple():
    foliage = material("M_Foliage")
    foliage.set_editor_property("blend_mode", unreal.BlendMode.BLEND_MASKED)
    foliage.set_editor_property("two_sided", True)
    foliage.set_editor_property("opacity_mask_clip_value", 0.35)
    leaf = tex_param(foliage, "Leaf", WHITE, -500, 0)
    prop(leaf, "", MP.MP_BASE_COLOR)
    prop(leaf, "A", MP.MP_OPACITY_MASK)
    prop(const(foliage, 0.72, -100, 220), "", MP.MP_ROUGHNESS)
    wp = ex(foliage, unreal.MaterialExpressionWorldPosition, -700, 320)
    time = ex(foliage, unreal.MaterialExpressionTime, -700, 460)
    packed = append(foliage, -480, 380)
    link(wp, "", packed, "A")
    link(time, "", packed, "B")
    wind = custom(
        foliage,
        "float w = sin(Input.w * 1.5 + Input.x * 0.012 + Input.y * 0.015) * Input.z * 0.004;\n"
        "return float3(w, w * 0.35, 0);\n",
        FLOAT3,
        packed,
        -220,
        340,
    )
    prop(wind, "", MP.MP_WORLD_POSITION_OFFSET)
    save(foliage, "M_Foliage")

    glass = material("M_Glass")
    glass.set_editor_property("blend_mode", unreal.BlendMode.BLEND_TRANSLUCENT)
    prop(vector_param(glass, "Tint", (0.55, 0.7, 0.75, 1), -200, 0), "", MP.MP_BASE_COLOR)
    prop(const(glass, 0.02, -200, 160), "", MP.MP_ROUGHNESS)
    prop(const(glass, 0.0, -200, 220), "", MP.MP_METALLIC)
    prop(const(glass, 0.22, -200, 280), "", MP.MP_OPACITY)
    save(glass, "M_Glass")

    emissive = material("M_Emissive")
    emissive.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_UNLIT)
    emissive.set_editor_property("blend_mode", unreal.BlendMode.BLEND_TRANSLUCENT)
    tint = vector_param(emissive, "Tint", (1, 0.6, 0.2, 1), -300, 0)
    bright = mul(emissive, -80, 0)
    link(tint, "", bright, "A")
    link(const(emissive, 8.0, -300, 160), "", bright, "B")
    prop(bright, "", MP.MP_EMISSIVE_COLOR)
    prop(const(emissive, 0.9, -80, 180), "", MP.MP_OPACITY)
    save(emissive, "M_Emissive")

    zone = material("M_Zone")
    zone.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_UNLIT)
    zone.set_editor_property("blend_mode", unreal.BlendMode.BLEND_TRANSLUCENT)
    zone.set_editor_property("two_sided", True)
    tint = vector_param(zone, "Tint", (0.95, 0.32, 0.08, 1), -300, 0)
    glow = mul(zone, -80, 0)
    link(tint, "", glow, "A")
    link(const(zone, 0.65, -300, 140), "", glow, "B")
    prop(glow, "", MP.MP_EMISSIVE_COLOR)
    prop(const(zone, 0.22, -80, 180), "", MP.MP_OPACITY)
    save(zone, "M_Zone")


def build_map():
    if not EAL.does_directory_exist("/Game/Maps"):
        EAL.make_directory("/Game/Maps")
    if not EAL.does_asset_exist("/Game/Maps/Coast"):
        les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
        les.new_level("/Game/Maps/Coast")
        les.save_current_level()
    unreal.log_warning("map ready")


def main():
    global WHITE, NORMAL
    WHITE = EAL.load_asset("/Engine/EngineResources/WhiteSquareTexture")
    NORMAL = EAL.load_asset("/Engine/EngineMaterials/FlatNormal")
    unreal.log_warning(f"textures white={WHITE is not None} normal={NORMAL is not None}")
    for step in (build_master, build_terrain, build_water, build_simple, build_map):
        try:
            step()
        except Exception as exc:
            unreal.log_error(f"{step.__name__} failed: {exc}")
    EAL.save_directory("/Game", recursive=True, only_if_is_dirty=False)
    unreal.log_warning("ASHEN CONTENT READY")
    unreal.SystemLibrary.execute_console_command(None, "QUIT_EDITOR")


if __name__ == "__main__":
    main()

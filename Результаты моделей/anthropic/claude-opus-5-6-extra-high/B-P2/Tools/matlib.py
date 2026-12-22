import unreal
MEL = unreal.MaterialEditingLibrary; EAL = unreal.EditorAssetLibrary; AT = unreal.AssetToolsHelpers.get_asset_tools(); P = unreal.MaterialProperty; ST = unreal.MaterialSamplerType; DIR = '/Game/Art/Materials'
T1, T2, T3, T4 = (unreal.CustomMaterialOutputType.CMOT_FLOAT1, unreal.CustomMaterialOutputType.CMOT_FLOAT2, unreal.CustomMaterialOutputType.CMOT_FLOAT3, unreal.CustomMaterialOutputType.CMOT_FLOAT4)
PROP = {'bc': P.MP_BASE_COLOR, 'n': P.MP_NORMAL, 'r': P.MP_ROUGHNESS, 'm': P.MP_METALLIC, 's': P.MP_SPECULAR, 'ao': P.MP_AMBIENT_OCCLUSION, 'e': P.MP_EMISSIVE_COLOR, 'o': P.MP_OPACITY, 'om': P.MP_OPACITY_MASK, 'wpo': P.MP_WORLD_POSITION_OFFSET, 'ss': P.MP_SUBSURFACE_COLOR, 'refr': P.MP_REFRACTION, 'pdo': P.MP_PIXEL_DEPTH_OFFSET}
def tex(n): return unreal.load_asset(f'/Game/Art/Textures/{n}') if EAL.does_asset_exist(f'/Game/Art/Textures/{n}') else None
class Mat:
    """tiny wrapper to author materials in python, mostly through HLSL custom nodes"""
    def __init__(s, name, **props):
        path = f'{DIR}/{name}'; s.name = name
        if EAL.does_asset_exist(path): s.m = unreal.load_asset(path); MEL.delete_all_material_expressions(s.m)
        else: s.m = AT.create_asset(name, DIR, unreal.Material, unreal.MaterialFactoryNew())
        for k, v in props.items(): s.m.set_editor_property(k, v)
        s.y = 0
    def e(s, cls, x=-900, **kw):
        n = MEL.create_material_expression(s.m, cls, x, s.y); s.y += 130
        for k, v in kw.items(): n.set_editor_property(k, v)
        return n
    def scalar(s, name, v, prim=None):
        n = s.e(unreal.MaterialExpressionScalarParameter, parameter_name=name, default_value=float(v))
        if prim is not None: n.set_editor_property('use_custom_primitive_data', True); n.set_editor_property('primitive_data_index', prim)
        return n
    def vector(s, name, v): return s.e(unreal.MaterialExpressionVectorParameter, parameter_name=name, default_value=unreal.LinearColor(*(list(v) + [1.0])[:4]))
    def const(s, v): return s.e(unreal.MaterialExpressionConstant, r=float(v)) if not isinstance(v, (tuple, list)) else s.e(unreal.MaterialExpressionConstant3Vector, constant=unreal.LinearColor(*(list(v) + [1.0])[:4]))
    def texobj(s, name, default, st=ST.SAMPLERTYPE_MASKS): 
        t = default if not isinstance(default, str) else tex(default); return s.e(unreal.MaterialExpressionTextureObjectParameter, parameter_name=name, texture=t, sampler_type=st)
    def sample(s, name, default, st=ST.SAMPLERTYPE_COLOR, uv=None, shared=True):
        t = default if not isinstance(default, str) else tex(default); n = s.e(unreal.MaterialExpressionTextureSampleParameter2D, x=-600, parameter_name=name, texture=t, sampler_type=st)
        if shared: n.set_editor_property('sampler_source', unreal.SamplerSourceMode.SSM_WRAP_WORLD_GROUP_SETTINGS)
        if uv is not None: s.link(uv, n, 'UVs')
        return n
    def uv(s, i=0, u=1.0, v=1.0): return s.e(unreal.MaterialExpressionTextureCoordinate, coordinate_index=i, u_tiling=u, v_tiling=v)
    def wpos(s, excl=False): return s.e(unreal.MaterialExpressionWorldPosition, world_position_shader_offset=unreal.WorldPositionIncludedOffsets.WPT_EXCLUDE_ALL_SHADER_OFFSETS if excl else unreal.WorldPositionIncludedOffsets.WPT_DEFAULT)
    def mpc(s, name): return s.e(unreal.MaterialExpressionCollectionParameter, collection=unreal.load_asset(f'{DIR}/MPC_Sal'), parameter_name=name)
    def link(s, a, b, inp=''):
        out = ''
        if isinstance(a, tuple): a, out = a
        if MEL.connect_material_expressions(a, out, b, inp): return
        nm = [str(x) for x in MEL.get_material_expression_input_names(b)] if hasattr(MEL, 'get_material_expression_input_names') else []; q = [x for x in nm if x.replace(' ', '').lower().startswith(inp.replace(' ', '').lower())]
        if not (q and MEL.connect_material_expressions(a, out, b, q[0])): print('LINK FAILED', s.name, a.get_name(), out, '->', b.get_name(), inp, nm)
    def custom(s, code, inputs, out=T3, extra=(), x=-300, desc=''):
        n = s.e(unreal.MaterialExpressionCustom, x=x, code=code, output_type=out, description=desc or 'sal'); ci = []
        for k in inputs: c = unreal.CustomInput(); c.set_editor_property('input_name', k); ci.append(c)
        n.set_editor_property('inputs', ci); eo = []
        for nm, t in extra: c = unreal.CustomOutput(); c.set_editor_property('output_name', nm); c.set_editor_property('output_type', t); eo.append(c)
        if eo: n.set_editor_property('additional_outputs', eo)
        for k, v in inputs.items():
            if isinstance(v, (int, float, list)): v = s.const(v if not isinstance(v, list) else tuple(v))
            s.link(v, n, k)
        return n
    def out(_s, **kw):
        s_ = _s
        for k, a in kw.items():
            o = ''
            if isinstance(a, tuple) and not isinstance(a[0], (int, float)): a, o = a
            if isinstance(a, (int, float, tuple)): a = s_.const(a)
            if not MEL.connect_material_property(a, o, PROP[k]): print("OUT FAILED", s_.name, k, o)
    def usage(s, *names):
        for n in names: MEL.set_base_material_usage(s.m, getattr(unreal.MaterialUsage, n)) if hasattr(MEL, 'set_base_material_usage') else MEL.set_material_usage(s.m, getattr(unreal.MaterialUsage, n))
    def done(s): MEL.recompile_material(s.m); EAL.save_loaded_asset(s.m); print('MATERIAL', s.name)
def mpc(scalars, vectors):
    path = f'{DIR}/MPC_Sal'; c = unreal.load_asset(path) if EAL.does_asset_exist(path) else AT.create_asset('MPC_Sal', DIR, unreal.MaterialParameterCollection, unreal.MaterialParameterCollectionFactoryNew())
    have = {str(p.get_editor_property('parameter_name')) for p in c.get_editor_property('scalar_parameters')} | {str(p.get_editor_property('parameter_name')) for p in c.get_editor_property('vector_parameters')}
    if have != set(scalars) | set(vectors):
        a = []
        for k, v in scalars.items(): p = unreal.CollectionScalarParameter(); p.set_editor_property('parameter_name', k); p.set_editor_property('default_value', float(v)); a.append(p)
        b = []
        for k, v in vectors.items(): p = unreal.CollectionVectorParameter(); p.set_editor_property('parameter_name', k); p.set_editor_property('default_value', unreal.LinearColor(*v)); b.append(p)
        c.set_editor_property('scalar_parameters', a); c.set_editor_property('vector_parameters', b); EAL.save_loaded_asset(c)
    return c

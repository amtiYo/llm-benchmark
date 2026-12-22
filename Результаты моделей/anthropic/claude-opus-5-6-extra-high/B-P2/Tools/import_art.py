"""Imports ArtSrc/out/<pack>/manifest.json into /Game/Art. Incremental (by file mtime). args: [pack ...] [--force]"""
import unreal, os, sys, json, traceback
root = os.path.abspath(os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()), '..')); out = os.path.join(root, 'ArtSrc', 'out'); state_f = os.path.join(root, 'Tools', '.import_state.json')
state = json.load(open(state_f)) if os.path.exists(state_f) else {}
args = [a for a in sys.argv[1:] if a]; force = '--force' in args; packs = [a for a in args if not a.startswith('--')] or sorted(d for d in os.listdir(out) if not d.startswith('_'))
at = unreal.AssetToolsHelpers.get_asset_tools(); EAL = unreal.EditorAssetLibrary
for _m in ('StaticMeshEditor', 'SkeletalMeshEditor', 'EditorScriptingUtilities'):
    try: unreal.load_module(_m)
    except Exception as e: print('module', _m, e)
SMS = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem) or unreal.new_object(unreal.StaticMeshEditorSubsystem)
print('SMS', SMS); MEL = unreal.MaterialEditingLibrary
def run(cmd): unreal.SystemLibrary.execute_console_command(None, cmd)
run('Interchange.FeatureFlags.Import.FBX 0')
def stale(key, files):
    m = [os.path.getmtime(f) for f in files if os.path.exists(f)]
    return force or not m or state.get(key) != m, m
def imp(f, dest, name, factory=None, opts=None):
    t = unreal.AssetImportTask(); t.filename = f; t.destination_path = dest; t.destination_name = name; t.automated = True; t.replace_existing = True; t.save = False
    if factory: t.factory = factory
    if opts: t.options = opts
    at.import_asset_tasks([t]); return unreal.load_asset(f'{dest}/{name}')
TC = unreal.TextureCompressionSettings
def texture(d, p):
    f = os.path.join(d, p['file']); n = p['name']; k = 'T/' + n; st, m = stale(k, [f])
    if not os.path.exists(f): print('MISSING', f); return
    if n.startswith('T_ter_') and n[-4:] in ('_BCH', '_NRA') and not n[6:-4] in ('rock', 'scree'): return
    if not st and EAL.does_asset_exist(f'/Game/Art/Textures/{n}'): return
    t = imp(f, '/Game/Art/Textures', n); kind = p.get('kind', 'bc')
    if not t: print('FAILED TEX', n); return
    lin = kind not in ('bc',)
    t.set_editor_property('srgb', not lin)
    t.set_editor_property('compression_settings', {'bc': TC.TC_DEFAULT, 'n': TC.TC_NORMALMAP, 'orm': TC.TC_MASKS, 'mask': TC.TC_MASKS, 'flipbook': TC.TC_BC7, 'packed': TC.TC_BC7, 'hdr': TC.TC_HDR}.get(kind, TC.TC_DEFAULT))
    if kind == 'n': t.set_editor_property('flip_green_channel', False)
    if kind == 'flipbook': t.set_editor_property('lod_group', unreal.TextureGroup.TEXTUREGROUP_EFFECTS)
    if p.get('max'): t.set_editor_property('max_texture_size', int(p['max']))
    state[k] = m; print('tex', n)
def smat(name):
    if not name: return None
    for pth in (f'/Game/Art/Materials/{name}',):
        if EAL.does_asset_exist(pth): return unreal.load_asset(pth)
    return None
PK = ''
def fbx_ui(skel=None, skeletal=False):
    u = unreal.FbxImportUI(); u.import_mesh = True; u.import_textures = False; u.import_materials = False; u.import_animations = False; u.automated_import_should_detect_type = False
    if skeletal:
        u.import_as_skeletal = True; u.mesh_type_to_import = unreal.FBXImportType.FBXIT_SKELETAL_MESH; u.skeleton = skel; u.create_physics_asset = False
        sd = u.skeletal_mesh_import_data; sd.set_editor_property('normal_import_method', unreal.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS); sd.set_editor_property('update_skeleton_reference_pose', False); sd.set_editor_property('use_t0_as_ref_pose', False); sd.set_editor_property('vertex_color_import_option', unreal.VertexColorImportOption.REPLACE)
    else:
        u.import_as_skeletal = False; u.mesh_type_to_import = unreal.FBXImportType.FBXIT_STATIC_MESH
        sd = u.static_mesh_import_data; sd.combine_meshes = True; sd.set_editor_property('convert_scene_unit', True); sd.auto_generate_collision = False; sd.generate_lightmap_u_vs = False; sd.remove_degenerates = False; sd.normal_import_method = unreal.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS; sd.normal_generation_method = unreal.FBXNormalGenerationMethod.MIKK_T_SPACE; sd.vertex_color_import_option = unreal.VertexColorImportOption.REPLACE; sd.set_editor_property('transform_vertex_to_absolute', True)
    return u
def assign(mesh, slots, skel=False):
    arr = mesh.get_editor_property('materials' if skel else 'static_materials'); new = []
    for sm in arr:
        sn = str(sm.get_editor_property('imported_material_slot_name')); mi = slots.get(sn) or slots.get(sn.split('.')[0]) or next((v for k, v in slots.items() if sn.startswith(k)), None) or (list(slots.values())[0] if len(slots) == 1 else None); m = smat(mi)
        if m: sm.set_editor_property('material_interface', m)
        elif sn: print('NOMAT', mesh.get_name(), sn, mi)
        sm.set_editor_property('material_slot_name', sn); new.append(sm)
    mesh.set_editor_property('materials' if skel else 'static_materials', new)
def mesh(d, p, hint):
    f = os.path.join(d, p['file']); n = p['name']; k = 'M/' + n; lf = [os.path.join(d, x) for x in p.get('lod_files', [])]; st, m = stale(k, [f] + lf); sig = json.dumps([p.get('slots'), p.get('lods'), p.get('collision')], sort_keys=True)
    if not os.path.exists(f): print('MISSING', f); return
    if not st and state.get('S/' + n) == sig and EAL.does_asset_exist(f'/Game/Art/Meshes/{n}'): return
    o = imp(f, '/Game/Art/Meshes', n, unreal.FbxFactory(), fbx_ui())
    if not o: print('FAILED MESH', n); return
    if lf:
        for i, x in enumerate(lf): SMS.import_lod(o, i + 1, x)
        sc = p.get('lod_screen') or p.get('screen') or [1.0, 0.32, 0.13, 0.05, 0.02]; SMS.set_lod_screen_sizes(o, sc[:len(lf) + 1]) if hasattr(SMS, 'set_lod_screen_sizes') else None
    else:
        L = p.get('lods') or [1]
        if len(L) > 1:
            op = unreal.StaticMeshReductionOptions() if hasattr(unreal, 'StaticMeshReductionOptions') else unreal.EditorScriptingMeshReductionOptions(); op.set_editor_property('auto_compute_lod_screen_size', False); sc = [1.0, 0.30, 0.12, 0.045, 0.02]
            rs = []
            for i, fr in enumerate(L): r = unreal.StaticMeshReductionSettings(); r.set_editor_property('percent_triangles', fr); r.set_editor_property('screen_size', sc[min(i, 4)]); rs.append(r)
            op.set_editor_property('reduction_settings', rs); SMS.set_lods(o, op)
    assign(o, p.get('slots', {})); c = p.get('collision', 'none'); SMS.remove_collisions(o)
    if c == 'box': SMS.add_simple_collisions(o, unreal.ScriptCollisionShapeType.BOX)
    elif c == 'convex': SMS.set_convex_decomposition_collisions(o, 4, 16, 100000)
    elif c == 'complex': bs = o.get_editor_property('body_setup'); bs.set_editor_property('collision_trace_flag', unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
    state[k] = m; state['S/' + n] = sig; print('mesh', n, 'lods', o.get_num_lods())
def skeletal(d, p):
    f = os.path.join(d, p['file']); n = p['name']; k = 'K/' + n; lf = [os.path.join(d, x) for x in p.get('lod_files', [])]; st, m = stale(k, [f] + lf)
    if not os.path.exists(f): print('MISSING', f); return
    if not st and EAL.does_asset_exist(f'/Game/Art/Skel/{n}'): return
    sk = unreal.load_asset('/Game/Characters/Mannequins/Meshes/SK_Mannequin'); o = imp(f, '/Game/Art/Skel', n, unreal.FbxFactory(), fbx_ui(sk, True))
    if not o: print('FAILED SKEL', n); return
    SKS = unreal.get_editor_subsystem(unreal.SkeletalMeshEditorSubsystem) or unreal.new_object(unreal.SkeletalMeshEditorSubsystem)
    for i, x in enumerate(lf): print('lod', i + 1, SKS.import_lod(o, i + 1, x))
    assign(o, p.get('slots', {}), True); state[k] = m; print('skel', n, 'lods', SKS.get_lod_count(o))
TEXK = {'MASK': 'CamoMask', 'CAMO': 'Camo'}; PARK = {'Color': 'Tint', 'RoughnessScale': 'RoughScale', 'CamoUVScale': 'CamoScale'}; SKIP = ('TwoSided', 'AlphaMask', 'CamoUVChannel', 'TintUsesMaskG', 'Translucency')
PAINT = ('white', 'blue', 'red', 'green', 'yellow', 'orange', 'grey', 'tan', 'od')
def tweak(p):
    p = json.loads(json.dumps(p)); n = p['name']; pr = p.setdefault('params', {}); t = p.get('textures', {}); par = p.get('parent')
    if pr.get('AlphaMask'): p['parent'] = 'propmask'
    if 'DetailBCH' in t: p['parent'] = 'rock'
    p['textures'] = {TEXK.get(k, k): v for k, v in t.items()}; p['params'] = pr = {PARK.get(k, k): v for k, v in pr.items() if k not in SKIP}
    if 'CamoMask' in p['textures'] and 'Camo' in p['textures']: pr['CamoOn'] = 1
    if n in ('MI_bld_stucco', 'MI_bld_stucco_worn', 'MI_bld_metal_paint'): pr['TintSlot'] = 1
    if n.startswith('MI_bld_int') or 'floor' in n: pr['WetScale'] = 0; pr['Grime'] = 0.3
    if n.startswith('MI_prop_') and p['parent'] in ('prop', 'propmask'): pr['TintSlot'] = 1 if n[8:] in PAINT else 0
    if n in ('MI_gbloot', 'MI_supplycrate'): pr['TintSlot'] = 0
    if n == 'MI_grass': pr['Sway'] = 9; pr['HueVar'] = 0.6
    if n == 'MI_litter': pr['Sway'] = 0
    if n == 'MI_veh_glass': pr['Opacity'] = 0.05; pr['Dirt'] = 0.08
    if par == 'vehicle' and any(k in n for k in ('int', 'Int')): pr['Grime'] = 0.15
    return p
def material(p):
    p = tweak(p); n = p['name']; par = p.get('parent', 'prop'); pm = unreal.load_asset(f'/Game/Art/Materials/M_{par}')
    if not pm: print('NOPARENT', n, par); pm = unreal.load_asset('/Game/Art/Materials/M_prop')
    if not pm: return
    sig = json.dumps(p, sort_keys=True); path = f'/Game/Art/Materials/{n}'
    if not force and state.get('I/' + n) == sig and EAL.does_asset_exist(path): return
    mi = unreal.load_asset(path) if EAL.does_asset_exist(path) else at.create_asset(n, '/Game/Art/Materials', unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    MEL.set_material_instance_parent(mi, pm)
    for k, t in p.get('textures', {}).items():
        tx = unreal.load_asset(f'/Game/Art/Textures/{t}')
        if tx: MEL.set_material_instance_texture_parameter_value(mi, k, tx)
        else: print('NOTEX', n, k, t)
    for k, v in p.get('params', {}).items():
        if isinstance(v, (int, float)): MEL.set_material_instance_scalar_parameter_value(mi, k, float(v))
        elif isinstance(v, (list, tuple)) and len(v) >= 3: MEL.set_material_instance_vector_parameter_value(mi, k, unreal.LinearColor(*[float(x) for x in (list(v) + [1.0])[:4]]))
    MEL.update_material_instance(mi); state['I/' + n] = sig; print('mat', n)
def sound(d, p):
    f = os.path.join(d, p['file']); n = p['name']; k = 'A/' + n; st, m = stale(k, [f])
    if not os.path.exists(f): print('MISSING', f); return
    if not st and EAL.does_asset_exist(f'/Game/Art/Sounds/{n}'): return
    s = imp(f, '/Game/Art/Sounds', n)
    if not s: print('FAILED SND', n); return
    s.set_editor_property('looping', bool(p.get('loop'))); state[k] = m
os.makedirs(os.path.join(root, 'Salient', 'Content', 'Data'), exist_ok=True)
for pk in packs:
    d = os.path.join(out, pk); mf = os.path.join(d, 'manifest.json')
    if not os.path.exists(mf): print('no manifest', pk); continue
    M = json.load(open(mf)); PK = pk; print('=== PACK', pk)
    for key, fn in (('textures', lambda p: texture(d, p)), ('materials', material), ('meshes', lambda p: mesh(d, p, pk)), ('skeletal', lambda p: skeletal(d, p)), ('sounds', lambda p: sound(d, p))):
        for i, p in enumerate(M.get(key, [])):
            try: fn(p)
            except Exception: print('ERR', key, p.get('name')); traceback.print_exc()
            if i % 60 == 59: EAL.save_directory('/Game/Art', only_if_is_dirty=True); json.dump(state, open(state_f, 'w')); unreal.SystemLibrary.collect_garbage()
    json.dump(M.get('meta', {}), open(os.path.join(root, 'Salient', 'Content', 'Data', pk + '.json'), 'w'))
    EAL.save_directory('/Game/Art', only_if_is_dirty=True, recursive=True); json.dump(state, open(state_f, 'w')); unreal.SystemLibrary.collect_garbage()
print('IMPORT DONE')

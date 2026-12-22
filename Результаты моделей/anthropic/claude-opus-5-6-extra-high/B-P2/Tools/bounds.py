import unreal
for n in ('SM_ocean','SM_prop_bookshelf','SM_mk4_Body','SM_case_556'):
    m = unreal.load_asset('/Game/Art/Meshes/' + n) if unreal.EditorAssetLibrary.does_asset_exist('/Game/Art/Meshes/' + n) else None
    if not m: print(n, 'none'); continue
    b = m.get_bounds(); print('B', n, b.box_extent, b.origin, 'lods', m.get_num_lods(), [str(s.material_interface.get_name()) if s.material_interface else None for s in m.static_materials][:4])
k = unreal.load_asset('/Game/Art/Skel/SK_soldier'); print('B SM skel', k.get_bounds().box_extent)

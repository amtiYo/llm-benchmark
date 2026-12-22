import unreal, os
out = os.path.abspath(os.path.join(unreal.Paths.project_dir(), '..', 'ArtSrc', 'ref'))
def ex(path, fn, cls):
    o = unreal.load_asset(path)
    print('ASSET', path, o)
    if not o: return
    t = unreal.AssetExportTask(); t.object = o; t.filename = os.path.join(out, fn); t.automated = True; t.prompt = False; t.replace_identical = True
    t.exporter = cls(); op = unreal.FbxExportOption(); op.set_editor_property('ascii', False); op.set_editor_property('level_of_detail', False); op.set_editor_property('collision', False); op.set_editor_property('vertex_color', False)
    try: op.set_editor_property('map_skeletal_motion_to_root', False)
    except Exception as e: print(e)
    t.options = op; print('EXPORT', fn, unreal.Exporter.run_asset_export_task(t), list(t.errors))
S = unreal.SkeletalMeshExporterFBX; A = unreal.AnimSequenceExporterFBX
ex('/MetaHumanCharacter/Body/IdentityTemplate/SKM_Body', 'SKM_Body.fbx', S)
ex('/MetaHumanCharacter/Face/SKM_Face', 'SKM_Face.fbx', S)
ex('/Game/Characters/Mannequins/Meshes/SKM_Manny_Simple', 'SKM_Manny_Simple.fbx', S)
ex('/Game/Characters/Mannequins/Meshes/SKM_Quinn_Simple', 'SKM_Quinn_Simple.fbx', S)
ex('/Game/Characters/Mannequins/Anims/Rifle/MF_Rifle_Idle_ADS', 'MF_Rifle_Idle_ADS.fbx', A)
ex('/Game/Characters/Mannequins/Anims/Pistol/MF_Pistol_Idle_ADS', 'MF_Pistol_Idle_ADS.fbx', A)
ex('/Game/Characters/Mannequins/Anims/Rifle/Jog/MF_Rifle_Jog_Fwd', 'MF_Rifle_Jog_Fwd.fbx', A)
ex('/Game/Weapons/Rifle/Meshes/SM_Rifle', 'SM_Rifle.fbx', unreal.StaticMeshExporterFBX)
for p in ('/Game/Characters/Mannequins/Meshes/SKM_Manny_Simple','/MetaHumanCharacter/Body/IdentityTemplate/SKM_Body'):
    m = unreal.load_asset(p)
    if m:
        print('SKEL', p, m.skeleton.get_path_name() if m.skeleton else None, 'lods', unreal.EditorSkeletalMeshLibrary.get_lod_count(m) if hasattr(unreal,'EditorSkeletalMeshLibrary') else '')

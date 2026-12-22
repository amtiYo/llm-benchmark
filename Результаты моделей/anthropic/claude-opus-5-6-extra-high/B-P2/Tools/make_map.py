import unreal
LS = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); print('map', LS.new_level('/Game/Maps/Island')); LS.save_current_level()

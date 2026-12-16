"""Small graph description. Every block becomes an editable Unreal Custom node."""
from pathlib import Path
import json
def block(file, inputs, outputs):
    return {'file':file+'.usf','in':inputs.split(),'out':outputs.split()}
def mat(flags,*blocks):return dict(flags=flags,blocks=list(blocks))
materials={
'M_Woodline':mat('masked double instances foliage worldnormal dither',block('Woodline','UV0 UV2 T_Woodline T_WoodlineN','ColorOut NormalOut RoughOut SpecOut GlowOut CutOut SubsurfaceOut'),block('TreeFace','UV0 UV1','WPO IndexOut')),
'M_Canopy':mat('masked double instances foliage dither',block('Canopy','UV0 UV2 Tint T_Bark T_Leaves','ColorOut NormalOut RoughOut SpecOut GlowOut CutOut SubsurfaceOut'),block('Wind','UV2 PositionCM S_Tide','WPO')),
'M_Shell':mat('instances',block('Shell','UV0 UV1 UV2 Tint T_Detail T_Bark','ColorOut NormalOut RoughOut MetalOut GlowOut')),
'M_Island':mat('',block('Island','UV0 UV1 UV2 Tint Alpha PositionCM S_Tide T_Meadow T_MeadowN T_Sand T_SandN T_Trail T_TrailN T_Stone T_StoneN T_Region T_Detail DensityMap V_Eye V_Runway S_Reach S_Wet','ColorOut NormalOut RoughOut SpecOut')),
'M_Basalt':mat('instances worldnormal',block('Basalt','PositionCM Tint T_Stone T_StoneN T_Meadow T_Region','ColorOut NormalOut RoughOut SpecOut')),
'M_Distant':mat('unlit double',block('Distant','UV0 Tint PositionCM T_Region S_Tide S_Haze','GlowOut')),
'M_Heavens':mat('sky unlit double',block('Heavens','Eye T_Clouds T_Veil T_CloudsFront S_Tide V_Sun V_Exposure S_Haze S_Pulse S_Below V_Anvil S_Gale','GlowOut')),
'M_Lagoon':mat('double',block('Lagoon','UV0 Eye S_Tide T_Ripple T_Veil T_Clouds V_Sun V_Exposure DensityMap DepthMap MotionMap V_Hub V_Field S_Haze S_Optics V_Gale V_Hull V_Wash','ColorOut NormalOut RoughOut SpecOut GlowOut OpacityOut'),block('Swell','UV0 S_Tide V_Hub V_Field DepthMap MotionMap V_Gale V_Hull V_Wash','WPO')),
'M_Tidal':mat('double ocean',block('Lagoon','UV0 Eye S_Tide T_Ripple T_Veil T_Clouds V_Sun V_Exposure DensityMap DepthMap MotionMap V_Hub V_Field S_Haze S_Optics V_Gale V_Hull V_Wash','ColorOut NormalOut RoughOut SpecOut GlowOut OpacityOut'),block('Swell','UV0 S_Tide V_Hub V_Field DepthMap MotionMap V_Gale V_Hull V_Wash','WPO'),block('Refraction','UV0 V_Hub S_Tide DepthMap T_Region S_Haze','ScatterOut AbsorbOut PhaseOut MultiplyOut')),
'M_Spout':mat('unlit translucent volume nofog',block('Spout','Eye SceneZ T_Vortex V_Eye V_Look V_Sun V_Base V_Rake S_Tide S_Gale S_Pulse S_Fine S_Haze','GlowOut OpacityOut')),
'M_Storm':mat('unlit double translucent',block('Storm','UV0 Tint S_Tide T_Veil S_Pulse S_Close S_Band','GlowOut OpacityOut')),
'M_Glass':mat('unlit double translucent instances',block('Glass','UV0 Eye Tint T_Clouds T_Veil V_Sun V_Exposure S_Haze','GlowOut OpacityOut')),
'M_Arc':mat('unlit double additive instances',block('Arc','UV0 UV1 Tint Alpha','GlowOut OpacityOut')),
'M_Mist':mat('unlit double translucent instances',block('Mist','UV0 UV1 Tint Alpha T_Veil S_Tide','GlowOut OpacityOut')),
'M_Beacon':mat('unlit double instances',block('Beacon','Tint V_Color S_Gain','GlowOut')),
'M_Shade':mat('unlit double translucent instances',block('Shade','UV0 Tint Alpha','GlowOut OpacityOut')),
}
textures={name:('color' if name in ['T_Meadow','T_Sand','T_Stone','T_Trail','T_Leaves','T_Woodline'] else 'exact' if name in ['T_Detail','T_Clouds','T_CloudsFront','T_Ripple','T_Veil'] else 'masks') for d in materials.values() for b in d['blocks'] for name in b['in'] if name.startswith('T_')}
textures.update(T_Vortex='volume',T_CloudsAmber='exact',T_CloudsBright='exact')
Path(__file__).with_name('materials.json').write_text(json.dumps(dict(textures=textures,materials=materials),indent=2))

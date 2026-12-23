using UnrealBuildTool;
using System.Collections.Generic;
public class BreakwaterEditorTarget : TargetRules
{
    public BreakwaterEditorTarget(TargetInfo Target) : base(Target)
    {
        Type = TargetType.Editor;
        DefaultBuildSettings = BuildSettingsVersion.V8;
        bUseAdaptiveUnityBuild = false;
        IncludeOrderVersion = EngineIncludeOrderVersion.Unreal5_9;
        ExtraModuleNames.Add("Breakwater");
        ExtraModuleNames.Add("BasinTools");
    }
}

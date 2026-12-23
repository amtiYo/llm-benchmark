using UnrealBuildTool;
using System.Collections.Generic;
public class BreakwaterTarget : TargetRules
{
    public BreakwaterTarget(TargetInfo Target) : base(Target)
    {
        Type = TargetType.Game;
        DefaultBuildSettings = BuildSettingsVersion.V8;
        bUseAdaptiveUnityBuild = false;
        IncludeOrderVersion = EngineIncludeOrderVersion.Unreal5_9;
        ExtraModuleNames.Add("Breakwater");
    }
}

using UnrealBuildTool;

public class RiptideEditorTarget : TargetRules
{
    public RiptideEditorTarget(TargetInfo Target) : base(Target)
    {
        Type = TargetType.Editor;
        DefaultBuildSettings = BuildSettingsVersion.V8;
        IncludeOrderVersion = EngineIncludeOrderVersion.Unreal5_9;
        ExtraModuleNames.Add("Riptide");
        ExtraModuleNames.Add("RiptideForge");
    }
}

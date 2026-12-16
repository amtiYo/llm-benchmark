using UnrealBuildTool;
public class BreakerEditorTarget : TargetRules
{
 public BreakerEditorTarget(TargetInfo Target):base(Target)
 {
  Type=TargetType.Editor;
  DefaultBuildSettings=BuildSettingsVersion.V8;
  IncludeOrderVersion=EngineIncludeOrderVersion.Unreal5_9;
  ExtraModuleNames.Add("Breaker");
 }
}

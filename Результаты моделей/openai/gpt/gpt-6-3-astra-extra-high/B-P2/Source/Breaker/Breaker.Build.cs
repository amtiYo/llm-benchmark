using UnrealBuildTool;
public class Breaker : ModuleRules
{
 public Breaker(ReadOnlyTargetRules Target) : base(Target)
 {
  PCHUsage=PCHUsageMode.UseExplicitOrSharedPCHs;
  bUseUnity=false;
  PublicDependencyModuleNames.AddRange(new string[] {"Core","CoreUObject","Engine","InputCore","ProceduralMeshComponent","MeshDescription","StaticMeshDescription","RenderCore","RHI","Slate","SlateCore"});
 }
}

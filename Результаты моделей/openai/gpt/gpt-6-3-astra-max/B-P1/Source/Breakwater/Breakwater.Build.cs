using UnrealBuildTool;
public class Breakwater : ModuleRules
{
    public Breakwater(ReadOnlyTargetRules Target) : base(Target) {
        PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;
        bUseUnity = false;
        PublicDependencyModuleNames.AddRange(new[] { "Core", "CoreUObject", "Engine", "InputCore", "ProceduralMeshComponent", "RenderCore", "RHI", "Slate", "SlateCore", "AudioMixer", "MeshDescription", "StaticMeshDescription" });
    }
}

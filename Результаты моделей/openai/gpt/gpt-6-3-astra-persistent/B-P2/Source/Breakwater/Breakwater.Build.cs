using UnrealBuildTool;

public class Breakwater : ModuleRules
{
    public Breakwater(ReadOnlyTargetRules Target) : base(Target)
    {
        bUseUnity = true;
        MinSourceFilesForUnityBuildOverride = 2;
        NumIncludedBytesPerUnityCPPOverride = 320000;
        PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;
        PublicDependencyModuleNames.AddRange(new[] { "Core", "CoreUObject", "Engine", "AudioMixer", "InputCore", "ProceduralMeshComponent", "RenderCore", "RHI", "Slate", "SlateCore", "MeshDescription", "StaticMeshDescription", "ApplicationCore" });
    }
}

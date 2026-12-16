using UnrealBuildTool;

public class Riptide : ModuleRules
{
    public Riptide(ReadOnlyTargetRules Target) : base(Target)
    {
        PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;
        PublicDependencyModuleNames.AddRange(new[] {
            "Core", "CoreUObject", "Engine", "InputCore", "ProceduralMeshComponent",
            "RenderCore", "RHI", "SlateCore", "Slate", "Json", "AudioExtensions"
        });
        if (Target.bBuildEditor)
        {
            PrivateDependencyModuleNames.AddRange(new[] { "UnrealEd" });
        }
    }
}

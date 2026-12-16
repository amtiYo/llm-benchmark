using UnrealBuildTool;

public class RiptideForge : ModuleRules
{
    public RiptideForge(ReadOnlyTargetRules Target) : base(Target)
    {
        PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;
        PublicDependencyModuleNames.AddRange(new[] {
            "Core", "CoreUObject", "Engine", "UnrealEd", "AssetRegistry", "AssetTools",
            "RenderCore", "RHI", "Json", "MeshDescription", "StaticMeshDescription"
        });
    }
}

using UnrealBuildTool;

public class BasinTools : ModuleRules
{
    public BasinTools(ReadOnlyTargetRules Target) : base(Target)
    {
        PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;
        PrivateDependencyModuleNames.AddRange(new[] { "Core", "CoreUObject", "Engine", "UnrealEd", "AssetTools", "AssetRegistry", "StaticMeshDescription", "MeshDescription", "MaterialEditor", "ImageCore", "ImageWrapper", "RenderCore", "RHI", "SlateCore" });
    }
}

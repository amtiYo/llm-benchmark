using UnrealBuildTool;

public class AshenCoast : ModuleRules
{
	public AshenCoast(ReadOnlyTargetRules Target) : base(Target)
	{
		PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;
		PublicDependencyModuleNames.AddRange(new string[]
		{
			"Core",
			"CoreUObject",
			"Engine",
			"InputCore",
			"EnhancedInput",
			"ProceduralMeshComponent",
			"UMG",
			"Slate",
			"SlateCore",
			"RenderCore",
			"RHI",
			"ImageWrapper",
			"ImageCore",
			"PhysicsCore",
			"ApplicationCore",
			"AIModule"
		});
		PrivateDependencyModuleNames.AddRange(new string[]
		{
			"MeshDescription",
			"StaticMeshDescription"
		});
	}
}

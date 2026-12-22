using UnrealBuildTool;
public class Salient : ModuleRules
{
	public Salient(ReadOnlyTargetRules Target) : base(Target)
	{
		PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;
		PublicDependencyModuleNames.AddRange(new string[] {
			"Core", "CoreUObject", "Engine", "InputCore", "RenderCore", "RHI", "PhysicsCore", "Chaos", "ChaosCore", "Json",
			"Slate", "SlateCore", "UMG", "AudioMixer", "ApplicationCore", "AnimationCore", "AnimGraphRuntime"
		});
		if (Target.bBuildEditor)
		{
			PrivateDependencyModuleNames.AddRange(new string[] { "UnrealEd", "AssetTools", "AssetRegistry" });
		}
	}
}

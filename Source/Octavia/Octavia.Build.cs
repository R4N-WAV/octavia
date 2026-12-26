using UnrealBuildTool;
public class Octavia : ModuleRules
{
	public Octavia(ReadOnlyTargetRules Target) : base(Target)
	{
		PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;
		PublicDependencyModuleNames.AddRange(new string[] { "Core", "CoreUObject", "Engine", "InputCore", "EnhancedInput", "Slate", "SlateCore", "Json", "JsonUtilities", "PhysicsCore", "ApplicationCore", "HairStrandsCore", "AssetRegistry", "ProceduralMeshComponent", "RenderCore", "RHI" });
	}
}

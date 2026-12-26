using UnrealBuildTool;
public class OctaviaTarget : TargetRules
{
	public OctaviaTarget(TargetInfo Target) : base(Target)
	{
		Type = TargetType.Game;
		DefaultBuildSettings = BuildSettingsVersion.Latest;
		IncludeOrderVersion = EngineIncludeOrderVersion.Latest;
		ExtraModuleNames.Add("Octavia");
	}
}

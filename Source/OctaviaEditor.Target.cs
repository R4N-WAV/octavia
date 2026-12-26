using UnrealBuildTool;
public class OctaviaEditorTarget : TargetRules
{
	public OctaviaEditorTarget(TargetInfo Target) : base(Target)
	{
		Type = TargetType.Editor;
		DefaultBuildSettings = BuildSettingsVersion.Latest;
		IncludeOrderVersion = EngineIncludeOrderVersion.Latest;
		ExtraModuleNames.Add("Octavia");
	}
}

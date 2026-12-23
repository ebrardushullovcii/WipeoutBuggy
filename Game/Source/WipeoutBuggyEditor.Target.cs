using UnrealBuildTool;

public class WipeoutBuggyEditorTarget : TargetRules
{
	public WipeoutBuggyEditorTarget(TargetInfo Target) : base(Target)
	{
		Type = TargetType.Editor;
		DefaultBuildSettings = BuildSettingsVersion.Latest;
		IncludeOrderVersion = EngineIncludeOrderVersion.Latest;
		ExtraModuleNames.Add("WipeoutBuggy");
	}
}

using UnrealBuildTool;

public class WipeoutBuggyTarget : TargetRules
{
	public WipeoutBuggyTarget(TargetInfo Target) : base(Target)
	{
		Type = TargetType.Game;
		DefaultBuildSettings = BuildSettingsVersion.Latest;
		IncludeOrderVersion = EngineIncludeOrderVersion.Latest;
		ExtraModuleNames.Add("WipeoutBuggy");
	}
}

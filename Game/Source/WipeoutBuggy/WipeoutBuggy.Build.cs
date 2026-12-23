using UnrealBuildTool;

public class WipeoutBuggy : ModuleRules
{
	public WipeoutBuggy(ReadOnlyTargetRules Target) : base(Target)
	{
		PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;
		// The number tables live next to the project. A packaged game gets its own copies.
		foreach (string Table in new[] { "types", "rivals", "items", "points", "rules" })
			RuntimeDependencies.Add("$(ProjectDir)/Data/race_" + Table + ".csv", "$(ProjectDir)/../data/race_" + Table + ".csv", StagedFileType.NonUFS);
		PublicDependencyModuleNames.AddRange(new[] { "Core", "CoreUObject", "Engine", "InputCore", "EnhancedInput", "PhysicsCore", "Chaos" });
		PrivateDependencyModuleNames.AddRange(new[] { "Slate", "SlateCore", "AudioMixer", "Json" });
	}
}

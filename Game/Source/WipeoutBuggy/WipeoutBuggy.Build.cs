using UnrealBuildTool;

public class WipeoutBuggy : ModuleRules
{
	public WipeoutBuggy(ReadOnlyTargetRules Target) : base(Target)
	{
		PCHUsage = PCHUsageMode.NoSharedPCHs; // the shared one brings the whole editor along
		PrivatePCHHeaderFile = "WipeoutBuggyPCH.h";
		PrivateIncludePaths.Add(ModuleDirectory);
		if (Target.bBuildEditor) PrivateDependencyModuleNames.Add("MeshReductionInterface"); // TowerSkinTools
		bUseUnity = false; // small pieces: less memory each, and only what changed is compiled again
		PublicDependencyModuleNames.AddRange(new[] { "Core", "CoreUObject", "Engine", "InputCore", "EnhancedInput", "PhysicsCore", "Chaos" });
		PrivateDependencyModuleNames.AddRange(new[] { "ApplicationCore", "AssetRegistry", "Slate", "SlateCore", "AudioMixer", "Json", "RenderCore", "RHI", "MeshDescription", "StaticMeshDescription" });
	}
}

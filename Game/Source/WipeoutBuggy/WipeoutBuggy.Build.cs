using UnrealBuildTool;

public class WipeoutBuggy : ModuleRules
{
	public WipeoutBuggy(ReadOnlyTargetRules Target) : base(Target)
	{
		PCHUsage = PCHUsageMode.NoSharedPCHs; // the shared one brings the whole editor along
		PrivatePCHHeaderFile = "WipeoutBuggyPCH.h";
		PrivateIncludePaths.Add(ModuleDirectory);
		if (Target.Platform == UnrealTargetPlatform.Win64) PublicSystemLibraries.AddRange(new[] { "dinput8.lib", "dxguid.lib", "hid.lib" });
		if (Target.Platform == UnrealTargetPlatform.IOS) PublicFrameworks.AddRange(new[] { "UIKit", "CoreHaptics", "AVFoundation", "GameController" }); // Phone.cpp, PhoneApp.cpp, PhoneCores.cpp, PhoneDisplay.cpp
		if (Target.bBuildEditor) PrivateDependencyModuleNames.AddRange(new[] { "MeshReductionInterface", "SkeletalMeshDescription", "AnimationCore", "TargetPlatform" }); // TowerSkinTools, LighterTools, PhoneMeshes
		bUseUnity = false; // small pieces: less memory each, and only what changed is compiled again
		PublicDependencyModuleNames.AddRange(new[] { "Core", "CoreUObject", "Engine", "InputCore", "EnhancedInput", "PhysicsCore", "Chaos" });
		PrivateDependencyModuleNames.AddRange(new[] { "ProceduralMeshComponent", "ApplicationCore", "AssetRegistry", "Slate", "SlateCore", "AudioMixer", "Json", "RenderCore", "RHI", "MeshDescription", "StaticMeshDescription" });
	}
}

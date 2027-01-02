using EpicGames.Core;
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

		// The stores, see docs/store-features.md. Without an app number the game is built without Steam, and everything still works.
		int SteamAppId = 0;
		ConfigCache.ReadHierarchy(ConfigHierarchyType.Game, Target.ProjectFile?.Directory, Target.Platform).GetInt32("Stores", "SteamAppId", out SteamAppId);
		bool bSteam = SteamAppId > 0 && Target.Platform == UnrealTargetPlatform.Win64 && !Target.bBuildEditor;
		PrivateDefinitions.Add("WB_STEAM=" + (bSteam ? 1 : 0));
		if (bSteam) AddEngineThirdPartyPrivateStaticDependencies(Target, "Steamworks");
		if (Target.Platform == UnrealTargetPlatform.IOS) PublicFrameworks.Add("GameKit");
	}
}
